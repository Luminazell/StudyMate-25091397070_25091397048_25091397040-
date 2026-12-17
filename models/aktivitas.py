from abc import ABC, abstractmethod
from datetime import date

from database import Database


NAMA_BULAN = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)

NAMA_HARI = (
    "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu",
)


def format_tanggal(value):
    if not value:
        return "-"
    if isinstance(value, str):
        try:
            value = date.fromisoformat(value)
        except ValueError:
            return value
    if not isinstance(value, date):
        return str(value)
    return f"{value.day} {NAMA_BULAN[value.month - 1]} {value.year}"


def sisa_hari(value):
    if not value:
        return None
    if isinstance(value, str):
        try:
            value = date.fromisoformat(value)
        except ValueError:
            return None
    return (value - date.today()).days


class Aktivitas(ABC):
    """Kelas abstrak induk untuk seluruh aktivitas akademik."""

    LABEL = "Aktivitas"
    ICON = "A"
    WARNA = "#0F1633"

    def __init__(self, judul, deskripsi="", user_id=None, id=None):
        self._id = id
        self._user_id = user_id
        self._judul = ""
        self._deskripsi = ""
        self._status = "aktif"
        self.judul = judul
        self.deskripsi = deskripsi

    @property
    def id(self):
        return self._id

    @property
    def user_id(self):
        return self._user_id

    @property
    def judul(self):
        return self._judul

    @judul.setter
    def judul(self, value):
        if value is None or not str(value).strip():
            raise ValueError("Judul aktivitas tidak boleh kosong.")
        self._judul = str(value).strip()

    @property
    def deskripsi(self):
        return self._deskripsi

    @deskripsi.setter
    def deskripsi(self, value):
        self._deskripsi = str(value or "").strip()

    @property
    def status(self):
        return self._status

    @property
    def selesai(self):
        return self._status == "selesai"

    @property
    def tipe(self):
        return type(self).__name__

    @property
    def label(self):
        return self.LABEL

    @property
    def icon(self):
        return self.ICON

    @property
    def warna(self):
        return self.WARNA

    def tandai_selesai(self):
        self._status = "selesai"
        self.simpan()

    def tandai_aktif(self):
        self._status = "aktif"
        self.simpan()

    @property
    @abstractmethod
    def ringkasan(self):
        """Ringkasan singkat yang ditampilkan di kartu aktivitas."""

    def simpan(self):
        raise NotImplementedError

    def hapus(self):
        if self._id is not None:
            Database().execute("DELETE FROM aktivitas WHERE id = ?", (self._id,))
            self._id = None

    def _simpan_induk(self):
        database = Database()
        baru = self._id is None
        if baru:
            cursor = database.execute(
                "INSERT INTO aktivitas (user_id, tipe, judul, deskripsi, status) "
                "VALUES (?, ?, ?, ?, ?)",
                (self._user_id, self.tipe, self._judul, self._deskripsi, self._status),
            )
            self._id = cursor.lastrowid
        else:
            database.execute(
                "UPDATE aktivitas SET judul = ?, deskripsi = ?, status = ? WHERE id = ?",
                (self._judul, self._deskripsi, self._status, self._id),
            )
        return baru


def ubah_status(aktivitas_id, user_id, status):
    Database().execute(
        "UPDATE aktivitas SET status = ? WHERE id = ? AND user_id = ?",
        (status, aktivitas_id, user_id),
    )


def ambil_semua_aktivitas(user_id):
    """Menggabungkan semua subclass Aktivitas (polymorphism)."""
    from models.jadwal import Jadwal
    from models.study_session import StudySession
    from models.target_belajar import TargetBelajar
    from models.tugas import Tugas
    from models.ujian import Ujian

    hasil = []
    for kelas in (Tugas, Ujian, Jadwal, TargetBelajar, StudySession):
        hasil.extend(kelas.ambil_semua(user_id))
    hasil.sort(key=lambda aktivitas: aktivitas.id or 0, reverse=True)
    return hasil


