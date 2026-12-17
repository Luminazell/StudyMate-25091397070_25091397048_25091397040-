from datetime import date

from database import Database
from models.aktivitas import Aktivitas, format_tanggal, sisa_hari


class Ujian(Aktivitas):
    LABEL = "Ujian"
    ICON = "U"
    WARNA = "#E1322B"

    def __init__(
        self,
        judul,
        mata_kuliah="",
        tanggal_ujian=None,
        jam="",
        ruang="",
        deskripsi="",
        user_id=None,
        id=None,
        status="aktif",
    ):
        super().__init__(judul, deskripsi, user_id, id)
        self._status = status
        self.mata_kuliah = mata_kuliah
        self.tanggal_ujian = tanggal_ujian
        self.jam = jam
        self.ruang = ruang

    @property
    def mata_kuliah(self):
        return self._mata_kuliah

    @mata_kuliah.setter
    def mata_kuliah(self, value):
        self._mata_kuliah = str(value or "").strip() or "Umum"

    @property
    def tanggal_ujian(self):
        return self._tanggal_ujian

    @tanggal_ujian.setter
    def tanggal_ujian(self, value):
        if isinstance(value, str) and value:
            try:
                value = date.fromisoformat(value)
            except ValueError:
                value = None
        self._tanggal_ujian = value if isinstance(value, date) else None

    @property
    def jam(self):
        return self._jam

    @jam.setter
    def jam(self, value):
        self._jam = str(value or "").strip()

    @property
    def ruang(self):
        return self._ruang

    @ruang.setter
    def ruang(self, value):
        self._ruang = str(value or "").strip()

    @property
    def sisa_hari(self):
        return sisa_hari(self._tanggal_ujian)

    @property
    def ringkasan(self):
        detail = format_tanggal(self._tanggal_ujian)
        if self._jam:
            detail += f", {self._jam}"
        if self._ruang:
            detail += f" - {self._ruang}"
        return f"{self._mata_kuliah} - {detail}"

    def simpan(self):
        baru = self._simpan_induk()
        database = Database()
        tanggal = self._tanggal_ujian.isoformat() if self._tanggal_ujian else None
        if baru:
            database.execute(
                "INSERT INTO ujian (aktivitas_id, mata_kuliah, tanggal_ujian, jam, ruang) "
                "VALUES (?, ?, ?, ?, ?)",
                (self._id, self._mata_kuliah, tanggal, self._jam, self._ruang),
            )
        else:
            database.execute(
                "UPDATE ujian SET mata_kuliah = ?, tanggal_ujian = ?, jam = ?, ruang = ? "
                "WHERE aktivitas_id = ?",
                (self._mata_kuliah, tanggal, self._jam, self._ruang, self._id),
            )
        return self

    @classmethod
    def _dari_row(cls, row):
        return cls(
            judul=row["judul"],
            mata_kuliah=row["mata_kuliah"],
            tanggal_ujian=row["tanggal_ujian"],
            jam=row["jam"],
            ruang=row["ruang"],
            deskripsi=row["deskripsi"],
            user_id=row["user_id"],
            id=row["id"],
            status=row["status"],
        )

    @classmethod
    def ambil_semua(cls, user_id):
        rows = Database().fetchall(
            "SELECT a.id, a.user_id, a.judul, a.deskripsi, a.status, "
            "u.mata_kuliah, u.tanggal_ujian, u.jam, u.ruang "
            "FROM aktivitas a JOIN ujian u ON u.aktivitas_id = a.id "
            "WHERE a.user_id = ? AND a.tipe = 'Ujian'",
            (user_id,),
        )
        hasil = [cls._dari_row(row) for row in rows]
        hasil.sort(
            key=lambda ujian: (ujian.selesai, ujian.tanggal_ujian or date.max, ujian.jam)
        )
        return hasil


