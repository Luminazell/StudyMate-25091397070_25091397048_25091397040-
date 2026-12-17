from datetime import date

from database import Database


class Achievement:
    """Kumpulan lencana yang terbuka otomatis saat syaratnya terpenuhi."""

    DAFTAR = (
        {
            "kode": "sesi_pertama",
            "nama": "Langkah Pertama",
            "deskripsi": "Catat sesi belajarmu yang pertama.",
            "ikon": "S1",
            "warna": "#0F1633",
            "metrik": "sesi",
            "target": 1,
            "satuan": "sesi",
        },
        {
            "kode": "target_pertama",
            "nama": "Target Tercapai",
            "deskripsi": "Selesaikan satu target belajar.",
            "ikon": "T1",
            "warna": "#0B8A5F",
            "metrik": "target_selesai",
            "target": 1,
            "satuan": "target",
        },
        {
            "kode": "streak_3",
            "nama": "Konsisten 3 Hari",
            "deskripsi": "Belajar tiga hari berturut-turut.",
            "ikon": "3H",
            "warna": "#D4630A",
            "metrik": "streak",
            "target": 3,
            "satuan": "hari",
        },
        {
            "kode": "jam_10",
            "nama": "Sepuluh Jam",
            "deskripsi": "Kumpulkan 10 jam sesi belajar tercatat.",
            "ikon": "10J",
            "warna": "#2347E0",
            "metrik": "total_jam",
            "target": 10,
            "satuan": "jam",
        },
        {
            "kode": "tugas_5",
            "nama": "Tugas Beres",
            "deskripsi": "Selesaikan lima tugas kuliah.",
            "ikon": "T5",
            "warna": "#E1322B",
            "metrik": "tugas_selesai",
            "target": 5,
            "satuan": "tugas",
        },
        {
            "kode": "streak_7",
            "nama": "Semangat 7 Hari",
            "deskripsi": "Belajar tujuh hari berturut-turut.",
            "ikon": "7H",
            "warna": "#B7791F",
            "metrik": "streak",
            "target": 7,
            "satuan": "hari",
        },
        {
            "kode": "target_5",
            "nama": "Master Target",
            "deskripsi": "Selesaikan lima target belajar.",
            "ikon": "T5+",
            "warna": "#0C7FD1",
            "metrik": "target_selesai",
            "target": 5,
            "satuan": "target",
        },
        {
            "kode": "streak_30",
            "nama": "Disiplin 30 Hari",
            "deskripsi": "Belajar tiga puluh hari berturut-turut.",
            "ikon": "30H",
            "warna": "#0A5C42",
            "metrik": "streak",
            "target": 30,
            "satuan": "hari",
        },
    )

    def __init__(
        self,
        kode,
        nama,
        deskripsi,
        ikon,
        warna,
        metrik,
        target,
        satuan,
        nilai=0,
        dicapai=False,
        tanggal_dicapai=None,
    ):
        self._kode = kode
        self._nama = nama
        self._deskripsi = deskripsi
        self._ikon = ikon
        self._warna = warna
        self._metrik = metrik
        self._target = target
        self._satuan = satuan
        self._nilai = nilai
        self._dicapai = dicapai
        self._tanggal_dicapai = tanggal_dicapai

    @property
    def kode(self):
        return self._kode

    @property
    def nama(self):
        return self._nama

    @property
    def deskripsi(self):
        return self._deskripsi

    @property
    def ikon(self):
        return self._ikon

    @property
    def warna(self):
        return self._warna

    @property
    def target(self):
        return self._target

    @property
    def satuan(self):
        return self._satuan

    @property
    def nilai(self):
        return self._nilai

    @property
    def dicapai(self):
        return self._dicapai

    @property
    def tanggal_dicapai(self):
        return self._tanggal_dicapai

    @property
    def progres(self):
        return min(100, round(self._nilai / self._target * 100))

    @property
    def label_nilai(self):
        nilai = round(self._nilai, 1)
        return f"{nilai:g} / {self._target:g} {self._satuan}"

    @classmethod
    def _dari_definisi(cls, definisi, nilai, tanggal_dicapai=None):
        return cls(
            nilai=nilai,
            dicapai=tanggal_dicapai is not None,
            tanggal_dicapai=tanggal_dicapai,
            **definisi,
        )

    @classmethod
    def _metrik_pengguna(cls, user_id):
        from models.streak import StreakBelajar
        from models.study_session import StudySession
        from models.target_belajar import TargetBelajar
        from models.tugas import Tugas

        sesi = StudySession.ambil_semua(user_id)
        target = TargetBelajar.ambil_semua(user_id)
        tugas = Tugas.ambil_semua(user_id)
        streak = StreakBelajar.dari_sesi(sesi)

        return {
            "sesi": len(sesi),
            "target_selesai": sum(1 for item in target if item.selesai),
            "streak": streak.saat_ini,
            "total_jam": round(sum(item.durasi_menit for item in sesi) / 60, 1),
            "tugas_selesai": sum(1 for item in tugas if item.selesai),
        }

    @classmethod
    def ambil_semua(cls, user_id):
        metrik = cls._metrik_pengguna(user_id)
        rows = Database().fetchall(
            "SELECT kode, diperoleh_pada FROM achievement WHERE user_id = ?",
            (user_id,),
        )
        dicapai = {row["kode"]: row["diperoleh_pada"] for row in rows}
        hasil = []
        for indeks, definisi in enumerate(cls.DAFTAR):
            item = cls._dari_definisi(
                definisi,
                metrik[definisi["metrik"]],
                dicapai.get(definisi["kode"]),
            )
            hasil.append((indeks, item))
        hasil.sort(key=lambda pasangan: (not pasangan[1].dicapai, pasangan[0]))
        return [item for _, item in hasil]

    @classmethod
    def evaluasi(cls, user_id):
        metrik = cls._metrik_pengguna(user_id)
        rows = Database().fetchall(
            "SELECT kode FROM achievement WHERE user_id = ?", (user_id,)
        )
        sudah = {row["kode"] for row in rows}
        hari_ini = date.today().isoformat()
        baru = []

        for definisi in cls.DAFTAR:
            kode = definisi["kode"]
            if kode in sudah or metrik[definisi["metrik"]] < definisi["target"]:
                continue
            Database().execute(
                "INSERT OR IGNORE INTO achievement (user_id, kode, diperoleh_pada) "
                "VALUES (?, ?, ?)",
                (user_id, kode, hari_ini),
            )
            baru.append(cls._dari_definisi(definisi, metrik[definisi["metrik"]], hari_ini))

        return baru
