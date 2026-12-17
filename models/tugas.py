from datetime import date

from database import Database
from models.aktivitas import Aktivitas, format_tanggal, sisa_hari


class Tugas(Aktivitas):
    LABEL = "Tugas"
    ICON = "T"
    WARNA = "#D4630A"
    PRIORITAS_VALID = ("Rendah", "Sedang", "Tinggi")

    def __init__(
        self,
        judul,
        mata_kuliah="",
        deadline=None,
        prioritas="Sedang",
        deskripsi="",
        user_id=None,
        id=None,
        status="aktif",
    ):
        super().__init__(judul, deskripsi, user_id, id)
        self._status = status
        self.mata_kuliah = mata_kuliah
        self.deadline = deadline
        self.prioritas = prioritas

    @property
    def mata_kuliah(self):
        return self._mata_kuliah

    @mata_kuliah.setter
    def mata_kuliah(self, value):
        self._mata_kuliah = str(value or "").strip() or "Umum"

    @property
    def deadline(self):
        return self._deadline

    @deadline.setter
    def deadline(self, value):
        if isinstance(value, str) and value:
            try:
                value = date.fromisoformat(value)
            except ValueError:
                value = None
        self._deadline = value if isinstance(value, date) else None

    @property
    def prioritas(self):
        return self._prioritas

    @prioritas.setter
    def prioritas(self, value):
        nilai = str(value or "Sedang").capitalize()
        if nilai not in self.PRIORITAS_VALID:
            nilai = "Sedang"
        self._prioritas = nilai

    @property
    def sisa_hari(self):
        return sisa_hari(self._deadline)

    @property
    def terlambat(self):
        return (
            self._deadline is not None
            and not self.selesai
            and self._deadline < date.today()
        )

    @property
    def warna(self):
        return {
            "Tinggi": "#E1322B",
            "Sedang": "#D4630A",
            "Rendah": "#0B8A5F",
        }[self._prioritas]

    @property
    def ringkasan(self):
        return (
            f"{self._mata_kuliah} - Deadline {format_tanggal(self._deadline)} "
            f"- Prioritas {self._prioritas}"
        )

    def simpan(self):
        baru = self._simpan_induk()
        database = Database()
        deadline = self._deadline.isoformat() if self._deadline else None
        if baru:
            database.execute(
                "INSERT INTO tugas (aktivitas_id, mata_kuliah, deadline, prioritas) "
                "VALUES (?, ?, ?, ?)",
                (self._id, self._mata_kuliah, deadline, self._prioritas),
            )
        else:
            database.execute(
                "UPDATE tugas SET mata_kuliah = ?, deadline = ?, prioritas = ? "
                "WHERE aktivitas_id = ?",
                (self._mata_kuliah, deadline, self._prioritas, self._id),
            )
        return self

    @classmethod
    def _dari_row(cls, row):
        return cls(
            judul=row["judul"],
            mata_kuliah=row["mata_kuliah"],
            deadline=row["deadline"],
            prioritas=row["prioritas"],
            deskripsi=row["deskripsi"],
            user_id=row["user_id"],
            id=row["id"],
            status=row["status"],
        )

    @classmethod
    def ambil_semua(cls, user_id):
        rows = Database().fetchall(
            "SELECT a.id, a.user_id, a.judul, a.deskripsi, a.status, "
            "t.mata_kuliah, t.deadline, t.prioritas "
            "FROM aktivitas a JOIN tugas t ON t.aktivitas_id = a.id "
            "WHERE a.user_id = ? AND a.tipe = 'Tugas'",
            (user_id,),
        )
        hasil = [cls._dari_row(row) for row in rows]
        hasil.sort(key=lambda tugas: (tugas.selesai, tugas.deadline or date.max))
        return hasil


