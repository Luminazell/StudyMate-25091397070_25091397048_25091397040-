import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
DB_PATH = INSTANCE_DIR / "studymate.db"


class Database:
    """Singleton pengelola koneksi SQLite StudyMate."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
        self._path = str(DB_PATH)
        self._initialized = True
        self.init_db()

    @property
    def path(self):
        return self._path

    def get_connection(self):
        connection = sqlite3.connect(self._path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def init_db(self):
        schema = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS aktivitas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            tipe TEXT NOT NULL,
            judul TEXT NOT NULL,
            deskripsi TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'aktif',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS tugas (
            aktivitas_id INTEGER PRIMARY KEY,
            mata_kuliah TEXT NOT NULL DEFAULT '',
            deadline TEXT,
            prioritas TEXT NOT NULL DEFAULT 'Sedang',
            FOREIGN KEY (aktivitas_id) REFERENCES aktivitas (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS ujian (
            aktivitas_id INTEGER PRIMARY KEY,
            mata_kuliah TEXT NOT NULL DEFAULT '',
            tanggal_ujian TEXT,
            jam TEXT NOT NULL DEFAULT '',
            ruang TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (aktivitas_id) REFERENCES aktivitas (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS jadwal (
            aktivitas_id INTEGER PRIMARY KEY,
            mata_kuliah TEXT NOT NULL DEFAULT '',
            hari TEXT NOT NULL DEFAULT '',
            jam_mulai TEXT NOT NULL DEFAULT '',
            jam_selesai TEXT NOT NULL DEFAULT '',
            ruang TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (aktivitas_id) REFERENCES aktivitas (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS target_belajar (
            aktivitas_id INTEGER PRIMARY KEY,
            target_jam REAL NOT NULL DEFAULT 0,
            jam_tercapai REAL NOT NULL DEFAULT 0,
            deadline TEXT,
            FOREIGN KEY (aktivitas_id) REFERENCES aktivitas (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS sesi_belajar (
            aktivitas_id INTEGER PRIMARY KEY,
            mata_kuliah TEXT NOT NULL DEFAULT '',
            durasi_menit INTEGER NOT NULL DEFAULT 0,
            tanggal TEXT,
            catatan TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (aktivitas_id) REFERENCES aktivitas (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS achievement (
            user_id INTEGER NOT NULL,
            kode TEXT NOT NULL,
            diperoleh_pada TEXT NOT NULL,
            PRIMARY KEY (user_id, kode),
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );
        """
        with self.get_connection() as connection:
            connection.executescript(schema)

    def execute(self, sql, params=()):
        with self.get_connection() as connection:
            cursor = connection.execute(sql, params)
            connection.commit()
            return cursor

    def fetchone(self, sql, params=()):
        connection = self.get_connection()
        try:
            return connection.execute(sql, params).fetchone()
        finally:
            connection.close()

    def fetchall(self, sql, params=()):
        connection = self.get_connection()
        try:
            return connection.execute(sql, params).fetchall()
        finally:
            connection.close()
