from database import Database
from models.aktivitas import NAMA_HARI, Aktivitas


class Jadwal(Aktivitas):
    LABEL = "Jadwal Kuliah"
    ICON = "J"
    WARNA = "#2347E0"
    HARI_VALID = NAMA_HARI

    def __init__(
        self,
        judul,
        mata_kuliah="",
        hari="Senin",
        jam_mulai="",
        jam_selesai="",
        ruang="",
        deskripsi="",
        user_id=None,
        id=None,
        status="aktif",
    ):
        super().__init__(judul, deskripsi, user_id, id)
        self._status = status
        self.mata_kuliah = mata_kuliah
        self.hari = hari
        self.jam_mulai = jam_mulai
        self.jam_selesai = jam_selesai
        self.ruang = ruang

    @property
    def mata_kuliah(self):
        return self._mata_kuliah

    @mata_kuliah.setter
    def mata_kuliah(self, value):
        self._mata_kuliah = str(value or "").strip() or "Umum"

    @property
    def hari(self):
        return self._hari

    @hari.setter
    def hari(self, value):
        nilai = str(value or "Senin").strip().capitalize()
        if nilai not in self.HARI_VALID:
            nilai = "Senin"
        self._hari = nilai

    @property
    def jam_mulai(self):
        return self._jam_mulai

    @jam_mulai.setter
    def jam_mulai(self, value):
        self._jam_mulai = str(value or "").strip()

    @property
    def jam_selesai(self):
        return self._jam_selesai

    @jam_selesai.setter
    def jam_selesai(self, value):
        self._jam_selesai = str(value or "").strip()

    @property
    def ruang(self):
        return self._ruang

    @ruang.setter
    def ruang(self, value):
        self._ruang = str(value or "").strip()

    @property
    def urutan_hari(self):
        try:
            return self.HARI_VALID.index(self._hari)
        except ValueError:
            return 99

    @property
    def ringkasan(self):
        jam = self._jam_mulai or "-"
        if self._jam_selesai:
            jam += f" - {self._jam_selesai}"
        detail = f"{self._hari}, {jam}"
        if self._ruang:
            detail += f" - {self._ruang}"
        return f"{self._mata_kuliah} - {detail}"

    def simpan(self):
        baru = self._simpan_induk()
        database = Database()
        if baru:
            database.execute(
                "INSERT INTO jadwal "
                "(aktivitas_id, mata_kuliah, hari, jam_mulai, jam_selesai, ruang) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    self._id,
                    self._mata_kuliah,
                    self._hari,
                    self._jam_mulai,
                    self._jam_selesai,
                    self._ruang,
                ),
            )
        else:
            database.execute(
                "UPDATE jadwal SET mata_kuliah = ?, hari = ?, jam_mulai = ?, "
                "jam_selesai = ?, ruang = ? WHERE aktivitas_id = ?",
                (
                    self._mata_kuliah,
                    self._hari,
                    self._jam_mulai,
                    self._jam_selesai,
                    self._ruang,
                    self._id,
                ),
            )
        return self

    @classmethod
    def _dari_row(cls, row):
        return cls(
            judul=row["judul"],
            mata_kuliah=row["mata_kuliah"],
            hari=row["hari"],
            jam_mulai=row["jam_mulai"],
            jam_selesai=row["jam_selesai"],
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
            "j.mata_kuliah, j.hari, j.jam_mulai, j.jam_selesai, j.ruang "
            "FROM aktivitas a JOIN jadwal j ON j.aktivitas_id = a.id "
            "WHERE a.user_id = ? AND a.tipe = 'Jadwal'",
            (user_id,),
        )
        hasil = [cls._dari_row(row) for row in rows]
        hasil.sort(key=lambda jadwal: (jadwal.urutan_hari, jadwal.jam_mulai))
        return hasil


