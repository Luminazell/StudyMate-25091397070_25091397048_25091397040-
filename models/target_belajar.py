from datetime import date

from database import Database
from models.aktivitas import Aktivitas, format_tanggal


class TargetBelajar(Aktivitas):
    LABEL = "Target Belajar"
    ICON = "TB"
    WARNA = "#0B8A5F"

    def __init__(
        self,
        judul,
        target_jam=0,
        jam_tercapai=0,
        deadline=None,
        deskripsi="",
        user_id=None,
        id=None,
        status="aktif",
    ):
        super().__init__(judul, deskripsi, user_id, id)
        self._status = status
        self.target_jam = target_jam
        self.jam_tercapai = jam_tercapai
        self.deadline = deadline

    @property
    def target_jam(self):
        return self._target_jam

    @target_jam.setter
    def target_jam(self, value):
        try:
            nilai = float(value)
        except (TypeError, ValueError):
            raise ValueError("Target jam harus berupa angka.")
        if nilai <= 0:
            raise ValueError("Target jam harus lebih dari 0.")
        self._target_jam = nilai

    @property
    def jam_tercapai(self):
        return self._jam_tercapai

    @jam_tercapai.setter
    def jam_tercapai(self, value):
        try:
            nilai = float(value or 0)
        except (TypeError, ValueError):
            nilai = 0
        self._jam_tercapai = max(0, nilai)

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
    def progress(self):
        if self._target_jam <= 0:
            return 0
        return min(100, round(self._jam_tercapai / self._target_jam * 100, 1))

    @property
    def ringkasan(self):
        return (
            f"{self._jam_tercapai:g} dari {self._target_jam:g} jam "
            f"- Deadline {format_tanggal(self._deadline)}"
        )

    def tambah_progress(self, jam):
        try:
            tambahan = float(jam)
        except (TypeError, ValueError):
            raise ValueError("Jam belajar harus berupa angka.")
        if tambahan <= 0:
            raise ValueError("Jam belajar harus lebih dari 0.")
        self.jam_tercapai = self._jam_tercapai + tambahan
        if self._jam_tercapai >= self._target_jam:
            self._status = "selesai"
        self.simpan()
        return self

    def simpan(self):
        baru = self._simpan_induk()
        database = Database()
        deadline = self._deadline.isoformat() if self._deadline else None
        if baru:
            database.execute(
                "INSERT INTO target_belajar "
                "(aktivitas_id, target_jam, jam_tercapai, deadline) VALUES (?, ?, ?, ?)",
                (self._id, self._target_jam, self._jam_tercapai, deadline),
            )
        else:
            database.execute(
                "UPDATE target_belajar SET target_jam = ?, jam_tercapai = ?, deadline = ? "
                "WHERE aktivitas_id = ?",
                (self._target_jam, self._jam_tercapai, deadline, self._id),
            )
        return self

    @classmethod
    def _dari_row(cls, row):
        return cls(
            judul=row["judul"],
            target_jam=row["target_jam"],
            jam_tercapai=row["jam_tercapai"],
            deadline=row["deadline"],
            deskripsi=row["deskripsi"],
            user_id=row["user_id"],
            id=row["id"],
            status=row["status"],
        )

    @classmethod
    def cari(cls, aktivitas_id):
        row = Database().fetchone(
            "SELECT a.id, a.user_id, a.judul, a.deskripsi, a.status, "
            "t.target_jam, t.jam_tercapai, t.deadline "
            "FROM aktivitas a JOIN target_belajar t ON t.aktivitas_id = a.id "
            "WHERE a.id = ? AND a.tipe = 'TargetBelajar'",
            (aktivitas_id,),
        )
        return cls._dari_row(row) if row else None

    @classmethod
    def ambil_semua(cls, user_id):
        rows = Database().fetchall(
            "SELECT a.id, a.user_id, a.judul, a.deskripsi, a.status, "
            "t.target_jam, t.jam_tercapai, t.deadline "
            "FROM aktivitas a JOIN target_belajar t ON t.aktivitas_id = a.id "
            "WHERE a.user_id = ? AND a.tipe = 'TargetBelajar'",
            (user_id,),
        )
        hasil = [cls._dari_row(row) for row in rows]
        hasil.sort(key=lambda target: (target.selesai, target.deadline or date.max))
        return hasil


