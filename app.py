import os
from datetime import date, datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from database import Database
from models.achievement import Achievement
from models.aktivitas import (
    NAMA_BULAN,
    NAMA_HARI,
    ambil_semua_aktivitas,
    format_tanggal,
    ubah_status,
)
from models.jadwal import Jadwal
from models.prioritas import PrioritasOtomatis
from models.streak import StreakBelajar
from models.study_session import StudySession
from models.target_belajar import TargetBelajar
from models.tugas import Tugas
from models.ujian import Ujian
from models.user import User


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "studymate-secret-key-untuk-pengembangan"
)
Database()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan masuk terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def parse_tanggal(value):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def sapaan():
    jam = datetime.now().hour
    if jam < 11:
        return "Selamat pagi"
    if jam < 15:
        return "Selamat siang"
    if jam < 19:
        return "Selamat sore"
    return "Selamat malam"


def alamat_kembali(nilai, cadangan):
    if not nilai or not nilai.startswith("/") or nilai.startswith("//"):
        return cadangan
    return nilai


def ambil_data(user_id):
    tugas = Tugas.ambil_semua(user_id)
    ujian = Ujian.ambil_semua(user_id)
    jadwal = Jadwal.ambil_semua(user_id)
    target = TargetBelajar.ambil_semua(user_id)
    sesi = StudySession.ambil_semua(user_id)

    tugas_aktif = [item for item in tugas if not item.selesai]
    ujian_aktif = [item for item in ujian if not item.selesai]
    target_aktif = [item for item in target if not item.selesai]
    mulai_minggu = date.today() - timedelta(days=6)
    menit_minggu = sum(
        item.durasi_menit
        for item in sesi
        if item.tanggal and mulai_minggu <= item.tanggal <= date.today()
    )

    return {
        "tugas": tugas,
        "ujian": ujian,
        "jadwal": jadwal,
        "target": target,
        "sesi": sesi,
        "tugas_aktif": tugas_aktif,
        "ujian_aktif": ujian_aktif,
        "target_aktif": target_aktif,
        "menit_minggu": menit_minggu,
    }


def evaluasi_pencapaian(user_id):
    baru = Achievement.evaluasi(user_id)
    for item in baru:
        flash(f"Achievement terbuka: {item.nama} - {item.deskripsi}", "achievement")
    return baru


def konteks_progres(user_id, data=None):
    data = data or ambil_data(user_id)
    pencapaian = Achievement.ambil_semua(user_id)
    return {
        "streak": StreakBelajar.dari_sesi(data["sesi"]),
        "prioritas": PrioritasOtomatis.dari_tugas(data["tugas_aktif"]),
        "pencapaian": pencapaian,
        "jumlah_pencapaian": sum(1 for item in pencapaian if item.dicapai),
    }


@app.context_processor
def inject_context():
    data = {"NAMA_HARI": NAMA_HARI, "NAMA_BULAN": NAMA_BULAN, "today": date.today(), "sapaan": sapaan()}
    if "user_id" in session:
        data["current_user"] = User.cari_id(session["user_id"])
    return data


@app.template_filter("tanggal")
def filter_tanggal(value):
    return format_tanggal(value)


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        nama = request.form.get("nama", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        konfirmasi = request.form.get("konfirmasi", "")

        try:
            if password != konfirmasi:
                raise ValueError("Konfirmasi kata sandi tidak cocok.")
            user = User.daftar(nama, email, password)
            session["user_id"] = user.id
            flash(f"Selamat datang, {user.nama}! Akun berhasil dibuat.", "success")
            return redirect(url_for("dashboard"))
        except ValueError as error:
            flash(str(error), "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        user = User.autentikasi(email, password)
        if user is None:
            flash("Email atau kata sandi salah.", "error")
        else:
            session["user_id"] = user.id
            flash(f"Selamat datang kembali, {user.nama}!", "success")
            return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Kamu berhasil keluar. Sampai jumpa!", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = User.cari_id(session["user_id"])
    evaluasi_pencapaian(user.id)
    data = ambil_data(user.id)
    konteks = konteks_progres(user.id, data)
    hari_ini = NAMA_HARI[date.today().weekday()]

    jadwal_hari_ini = [
        item
        for item in data["jadwal"]
        if item.hari == hari_ini and not item.selesai
    ]

    return render_template(
        "dashboard.html",
        user=user,
        hari_ini=hari_ini,
        jadwal_hari_ini=jadwal_hari_ini,
        tugas_mendatang=data["tugas_aktif"][:5],
        ujian_mendatang=data["ujian_aktif"][:5],
        aktivitas_terbaru=ambil_semua_aktivitas(user.id)[:6],
        jumlah_tugas_aktif=len(data["tugas_aktif"]),
        jumlah_ujian_aktif=len(data["ujian_aktif"]),
        jumlah_target_aktif=len(data["target_aktif"]),
        menit_minggu=data["menit_minggu"],
        streak=konteks["streak"],
        rekomendasi=konteks["prioritas"][:3],
        pencapaian=konteks["pencapaian"],
        jumlah_pencapaian=konteks["jumlah_pencapaian"],
    )


@app.route("/jadwal", methods=["GET", "POST"])
@login_required
def jadwal():
    if request.method == "POST":
        try:
            item = Jadwal(
                judul=request.form.get("judul", ""),
                mata_kuliah=request.form.get("mata_kuliah", ""),
                hari=request.form.get("hari", "Senin"),
                jam_mulai=request.form.get("jam_mulai", ""),
                jam_selesai=request.form.get("jam_selesai", ""),
                ruang=request.form.get("ruang", ""),
                deskripsi=request.form.get("deskripsi", ""),
                user_id=session["user_id"],
            )
            if not item.jam_mulai or not item.jam_selesai:
                raise ValueError("Jam mulai dan jam selesai wajib diisi.")
            if item.jam_mulai >= item.jam_selesai:
                raise ValueError("Jam selesai harus lebih besar dari jam mulai.")
            item.simpan()
            flash("Jadwal kuliah berhasil ditambahkan.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("jadwal"))

    data = ambil_data(session["user_id"])
    return render_template(
        "jadwal.html",
        daftar=data["jadwal"],
        hari_ini=NAMA_HARI[date.today().weekday()],
    )


@app.route("/tugas", methods=["GET", "POST"])
@login_required
def tugas():
    if request.method == "POST":
        try:
            item = Tugas(
                judul=request.form.get("judul", ""),
                mata_kuliah=request.form.get("mata_kuliah", ""),
                deadline=parse_tanggal(request.form.get("deadline", "")),
                prioritas=request.form.get("prioritas", "Sedang"),
                deskripsi=request.form.get("deskripsi", ""),
                user_id=session["user_id"],
            )
            item.simpan()
            flash("Tugas berhasil ditambahkan.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("tugas"))

    data = ambil_data(session["user_id"])
    prioritas = PrioritasOtomatis.dari_tugas(data["tugas_aktif"])
    urut = request.args.get("urut", "deadline")
    daftar = (
        PrioritasOtomatis.urutan_tugas(data["tugas"])
        if urut == "prioritas"
        else data["tugas"]
    )
    return render_template(
        "tugas.html",
        daftar=daftar,
        jumlah_aktif=len(data["tugas_aktif"]),
        jumlah_selesai=len(data["tugas"]) - len(data["tugas_aktif"]),
        prioritas=prioritas,
        prioritas_peta={item.tugas.id: item for item in prioritas},
        urut=urut,
    )


@app.route("/ujian", methods=["GET", "POST"])
@login_required
def ujian():
    if request.method == "POST":
        try:
            item = Ujian(
                judul=request.form.get("judul", ""),
                mata_kuliah=request.form.get("mata_kuliah", ""),
                tanggal_ujian=parse_tanggal(request.form.get("tanggal_ujian", "")),
                jam=request.form.get("jam", ""),
                ruang=request.form.get("ruang", ""),
                deskripsi=request.form.get("deskripsi", ""),
                user_id=session["user_id"],
            )
            item.simpan()
            flash("Jadwal ujian berhasil ditambahkan.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("ujian"))

    data = ambil_data(session["user_id"])
    return render_template(
        "ujian.html",
        daftar=data["ujian"],
        jumlah_aktif=len(data["ujian_aktif"]),
        jumlah_selesai=len(data["ujian"]) - len(data["ujian_aktif"]),
    )


@app.route("/target", methods=["GET", "POST"])
@login_required
def target():
    if request.method == "POST":
        try:
            item = TargetBelajar(
                judul=request.form.get("judul", ""),
                target_jam=request.form.get("target_jam", 0),
                deadline=parse_tanggal(request.form.get("deadline", "")),
                deskripsi=request.form.get("deskripsi", ""),
                user_id=session["user_id"],
            )
            item.simpan()
            flash("Target belajar berhasil dibuat.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("target"))

    evaluasi_pencapaian(session["user_id"])
    data = ambil_data(session["user_id"])
    total_jam = sum(item.target_jam for item in data["target"])
    tercapai_jam = sum(
        min(item.jam_tercapai, item.target_jam) for item in data["target"]
    )
    return render_template(
        "target.html",
        daftar=data["target"],
        total_jam=round(total_jam, 1),
        tercapai_jam=round(tercapai_jam, 1),
        target_selesai=sum(1 for item in data["target"] if item.selesai),
        progress_keseluruhan=(
            round(tercapai_jam / total_jam * 100, 1) if total_jam else 0
        ),
    )


@app.route("/target/<int:aktivitas_id>/progres", methods=["POST"])
@login_required
def target_progres(aktivitas_id):
    item = TargetBelajar.cari(aktivitas_id)
    if item is None or item.user_id != session["user_id"]:
        flash("Target belajar tidak ditemukan.", "error")
        return redirect(url_for("target"))

    try:
        item.tambah_progress(request.form.get("jam", 0))
        if item.selesai:
            flash(f"Selamat! Target '{item.judul}' telah tercapai.", "success")
        else:
            flash(f"Progres '{item.judul}' berhasil diperbarui.", "success")
        evaluasi_pencapaian(session["user_id"])
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("target"))


@app.route("/sesi-belajar", methods=["POST"])
@login_required
def sesi_belajar():
    try:
        item = StudySession(
            judul=request.form.get("judul", ""),
            mata_kuliah=request.form.get("mata_kuliah", ""),
            durasi_menit=request.form.get("durasi_menit", 0),
            tanggal=parse_tanggal(request.form.get("tanggal", "")) or date.today(),
            catatan=request.form.get("catatan", ""),
            user_id=session["user_id"],
        )
        item.simpan()
        flash("Sesi belajar berhasil dicatat.", "success")
        evaluasi_pencapaian(session["user_id"])
    except ValueError as error:
        flash(str(error), "error")

    kembali = alamat_kembali(request.form.get("next", ""), url_for("statistik"))
    return redirect(kembali)


@app.route("/timer")
@login_required
def timer():
    user_id = session["user_id"]
    data = ambil_data(user_id)
    return render_template(
        "timer.html",
        streak=StreakBelajar.dari_sesi(data["sesi"]),
        sesi_terakhir=data["sesi"][:5],
        menit_minggu=data["menit_minggu"],
    )


@app.route("/timer/selesai", methods=["POST"])
@login_required
def timer_selesai():
    payload = request.get_json(silent=True) or {}

    try:
        detik = int(payload.get("detik", 0))
    except (TypeError, ValueError):
        detik = 0
    if detik <= 0:
        return jsonify(ok=False, pesan="Durasi timer tidak valid."), 400
    detik = min(detik, 24 * 60 * 60)

    try:
        target_detik = int(payload.get("target_detik", 0))
    except (TypeError, ValueError):
        target_detik = 0
    target_detik = min(max(target_detik, 0), 24 * 60 * 60)

    menit = max(1, round(detik / 60))
    judul = str(payload.get("judul") or "Sesi timer belajar").strip() or "Sesi timer belajar"
    mata_kuliah = str(payload.get("mata_kuliah") or "Umum").strip() or "Umum"
    otomatis = bool(payload.get("otomatis"))
    keterangan = (
        f"Timer otomatis: target {round(target_detik / 60)} menit, "
        f"tercatat {menit} menit"
        + (" (waktu terpenuhi)." if otomatis else " (diakhiri lebih awal).")
    )

    try:
        item = StudySession(
            judul=judul,
            mata_kuliah=mata_kuliah,
            durasi_menit=menit,
            tanggal=date.today(),
            catatan=keterangan,
            user_id=session["user_id"],
        )
        item.simpan()
    except ValueError as error:
        return jsonify(ok=False, pesan=str(error)), 400

    evaluasi_pencapaian(session["user_id"])
    pesan = (
        f"Timer selesai! {menit} menit belajar berhasil dicatat."
        if otomatis
        else f"Timer diakhiri lebih awal. {menit} menit belajar tetap dicatat."
    )
    flash(pesan, "success")
    return jsonify(ok=True, pesan=pesan, url=url_for("statistik"))


@app.route("/statistik")
@login_required
def statistik():
    user_id = session["user_id"]
    evaluasi_pencapaian(user_id)
    data = ambil_data(user_id)
    konteks = konteks_progres(user_id, data)
    tugas = data["tugas"]
    ujian = data["ujian"]
    target = data["target"]
    sesi = data["sesi"]

    total_menit = sum(item.durasi_menit for item in sesi)
    total_target_jam = sum(item.target_jam for item in target)
    total_tercapai_jam = sum(
        min(item.jam_tercapai, item.target_jam) for item in target
    )

    harian = []
    for selisih in range(6, -1, -1):
        tanggal = date.today() - timedelta(days=selisih)
        menit = sum(
            item.durasi_menit for item in sesi if item.tanggal == tanggal
        )
        harian.append(
            {
                "tanggal": tanggal,
                "hari": NAMA_HARI[tanggal.weekday()][:3],
                "label": f"{tanggal.day}/{tanggal.month}",
                "menit": menit,
            }
        )
    menit_maksimal = max([item["menit"] for item in harian] or [0]) or 1
    for item in harian:
        item["persen"] = round(item["menit"] / menit_maksimal * 100)

    ringkasan_tipe = [
        {
            "label": "Tugas",
            "warna": Tugas.WARNA,
            "total": len(tugas),
            "selesai": sum(1 for item in tugas if item.selesai),
        },
        {
            "label": "Ujian",
            "warna": Ujian.WARNA,
            "total": len(ujian),
            "selesai": sum(1 for item in ujian if item.selesai),
        },
        {
            "label": "Target Belajar",
            "warna": TargetBelajar.WARNA,
            "total": len(target),
            "selesai": sum(1 for item in target if item.selesai),
        },
    ]
    for item in ringkasan_tipe:
        item["persen"] = (
            round(item["selesai"] / item["total"] * 100) if item["total"] else 0
        )

    return render_template(
        "statistik.html",
        jumlah_tugas=len(tugas),
        tugas_selesai=sum(1 for item in tugas if item.selesai),
        jumlah_ujian=len(ujian),
        ujian_selesai=sum(1 for item in ujian if item.selesai),
        jumlah_target=len(target),
        target_selesai=sum(1 for item in target if item.selesai),
        total_menit=total_menit,
        total_jam=round(total_menit / 60, 1),
        total_sesi=len(sesi),
        rata_menit=round(total_menit / len(sesi)) if sesi else 0,
        target_progress=(
            round(total_tercapai_jam / total_target_jam * 100, 1)
            if total_target_jam
            else 0
        ),
        harian=harian,
        ringkasan_tipe=ringkasan_tipe,
        sesi_terakhir=sesi[:5],
        streak=konteks["streak"],
        pencapaian=konteks["pencapaian"],
        jumlah_pencapaian=konteks["jumlah_pencapaian"],
    )


@app.route("/achievement")
@login_required
def achievement():
    user_id = session["user_id"]
    evaluasi_pencapaian(user_id)
    pencapaian = Achievement.ambil_semua(user_id)
    streak = StreakBelajar.dari_sesi(StudySession.ambil_semua(user_id))
    return render_template(
        "achievement.html",
        pencapaian=pencapaian,
        streak=streak,
        jumlah_pencapaian=sum(1 for item in pencapaian if item.dicapai),
        total_pencapaian=len(Achievement.DAFTAR),
    )


@app.route("/aktivitas/<int:aktivitas_id>/status", methods=["POST"])
@login_required
def aktivitas_status(aktivitas_id):
    row = Database().fetchone(
        "SELECT status FROM aktivitas WHERE id = ? AND user_id = ?",
        (aktivitas_id, session["user_id"]),
    )
    if row is None:
        flash("Aktivitas tidak ditemukan.", "error")
        return redirect(url_for("dashboard"))

    status_baru = "aktif" if row["status"] == "selesai" else "selesai"
    ubah_status(aktivitas_id, session["user_id"], status_baru)
    evaluasi_pencapaian(session["user_id"])
    flash(
        "Aktivitas ditandai selesai."
        if status_baru == "selesai"
        else "Aktivitas diaktifkan kembali.",
        "success",
    )

    kembali = alamat_kembali(request.form.get("next", ""), url_for("dashboard"))
    return redirect(kembali)


@app.route("/aktivitas/<int:aktivitas_id>/hapus", methods=["POST"])
@login_required
def aktivitas_hapus(aktivitas_id):
    row = Database().fetchone(
        "SELECT id FROM aktivitas WHERE id = ? AND user_id = ?",
        (aktivitas_id, session["user_id"]),
    )
    if row is None:
        flash("Aktivitas tidak ditemukan.", "error")
    else:
        Database().execute("DELETE FROM aktivitas WHERE id = ?", (aktivitas_id,))
        flash("Aktivitas berhasil dihapus.", "success")

    kembali = alamat_kembali(request.form.get("next", ""), url_for("dashboard"))
    return redirect(kembali)


if __name__ == "__main__":
    app.run(debug=True)

