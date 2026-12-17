from datetime import date

from database import Database
from models.aktivitas import Aktivitas, format_tanggal


class StudySession(Aktivitas):
    LABEL = "Sesi Belajar"
    ICON = "S"
    WARNA = "#0F1633"

    def __init__(
        self,
        judul,
        mata_kuliah="",
        durasi_menit=0,
        tanggal=None,
        catatan="",
        deskripsi="",
        user_id=None,
        id=None,
        status="selesai",
    ):
        super().__init__(judul, deskripsi, user_id, id)
        self._status = status
        self.mata_kuliah = mata_kuliah
        self.durasi_menit = durasi_menit
        self.tanggal = tanggal
        self.catatan = catatan

    @property
    def mata_kuliah(self):
        return self._mata_kuliah

    @mata_kuliah.setter
    def mata_kuliah(self, value):
        self._mata_kuliah = str(value or "").strip() or "Umum"

    @property
    def durasi_menit(self):
        return self._durasi_menit

    @durasi_menit.setter
    def durasi_menit(self, value):
        try:
            nilai = int(value)
        except (TypeError, ValueError):
            raise ValueError("Durasi belajar harus berupa angka menit.")
        if nilai <= 0:
            raise ValueError("Durasi belajar harus lebih dari 0 menit.")
        self._durasi_menit = nilai

    @property
    def tanggal(self):
        return self._tanggal

    @tanggal.setter
    def tanggal(self, value):
        if isinstance(value, str) and value:
            try:
                value = date.fromisoformat(value)
            except ValueError:
                value = None
        self._tanggal = value if isinstance(value, date) else date.today()

    @property
    def catatan(self):
        return self._catatan

    @catatan.setter
    def catatan(self, value):
        self._catatan = str(value or "").strip()

    @property
    def durasi_jam(self):
        return round(self._durasi_menit / 60, 2)

    @property
    def ringkasan(self):
        return (
            f"{self._mata_kuliah} - {self._durasi_menit} menit "
            f"- {format_tanggal(self._tanggal)}"
        )

    def simpan(self):
        baru = self._simpan_induk()
        database = Database()
        tanggal = self._tanggal.isoformat() if self._tanggal else None
        if baru:
            database.execute(
                "INSERT INTO sesi_belajar "
                "(aktivitas_id, mata_kuliah, durasi_menit, tanggal, catatan) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    self._id,
                    self._mata_kuliah,
                    self._durasi_menit,
                    tanggal,
                    self._catatan,
                ),
            )
        else:
            database.execute(
                "UPDATE sesi_belajar SET mata_kuliah = ?, durasi_menit = ?, "
                "tanggal = ?, catatan = ? WHERE aktivitas_id = ?",
                (
                    self._mata_kuliah,
                    self._durasi_menit,
                    tanggal,
                    self._catatan,
                    self._id,
                ),
            )
        return self

    @classmethod
    def _dari_row(cls, row):
        return cls(
            judul=row["judul"],
            mata_kuliah=row["mata_kuliah"],
            durasi_menit=row["durasi_menit"],
            tanggal=row["tanggal"],
            catatan=row["catatan"],
            deskripsi=row["deskripsi"],
            user_id=row["user_id"],
            id=row["id"],
            status=row["status"],
        )

    @classmethod
    def ambil_semua(cls, user_id):
        rows = Database().fetchall(
            "SELECT a.id, a.user_id, a.judul, a.deskripsi, a.status, "
            "s.mata_kuliah, s.durasi_menit, s.tanggal, s.catatan "
            "FROM aktivitas a JOIN sesi_belajar s ON s.aktivitas_id = a.id "
            "WHERE a.user_id = ? AND a.tipe = 'StudySession'",
            (user_id,),
        )
        hasil = [cls._dari_row(row) for row in rows]
        hasil.sort(key=lambda sesi: (sesi.tanggal, sesi.id or 0), reverse=True)
        return hasil


