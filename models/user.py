from werkzeug.security import check_password_hash, generate_password_hash

from database import Database


class User:
    """Model pengguna dengan enkapsulasi kata sandi."""

    def __init__(self, nama, email, password_hash, id=None, created_at=None):
        self._id = id
        self._nama = nama
        self._email = email
        self.__password = password_hash
        self._created_at = created_at

    @property
    def id(self):
        return self._id

    @property
    def nama(self):
        return self._nama

    @property
    def email(self):
        return self._email

    @property
    def created_at(self):
        return self._created_at

    @property
    def inisial(self):
        bagian = [bagian for bagian in self._nama.split() if bagian]
        if not bagian:
            return "U"
        if len(bagian) == 1:
            return bagian[0][:2].upper()
        return (bagian[0][0] + bagian[-1][0]).upper()

    def set_password(self, password):
        self.__password = generate_password_hash(password)

    def cek_password(self, password):
        return check_password_hash(self.__password, password)

    def simpan(self):
        database = Database()
        if self._id is None:
            cursor = database.execute(
                "INSERT INTO users (nama, email, password) VALUES (?, ?, ?)",
                (self._nama, self._email, self.__password),
            )
            self._id = cursor.lastrowid
        else:
            database.execute(
                "UPDATE users SET nama = ?, email = ?, password = ? WHERE id = ?",
                (self._nama, self._email, self.__password, self._id),
            )
        return self

    @classmethod
    def _dari_row(cls, row):
        if row is None:
            return None
        return cls(
            nama=row["nama"],
            email=row["email"],
            password_hash=row["password"],
            id=row["id"],
            created_at=row["created_at"],
        )

    @classmethod
    def cari_email(cls, email):
        row = Database().fetchone(
            "SELECT * FROM users WHERE email = ?", (str(email).lower().strip(),)
        )
        return cls._dari_row(row)

    @classmethod
    def cari_id(cls, user_id):
        row = Database().fetchone("SELECT * FROM users WHERE id = ?", (user_id,))
        return cls._dari_row(row)

    @classmethod
    def daftar(cls, nama, email, password):
        nama = str(nama or "").strip()
        email = str(email or "").lower().strip()

        if not nama:
            raise ValueError("Nama lengkap wajib diisi.")
        if not email or "@" not in email:
            raise ValueError("Alamat email tidak valid.")
        if len(str(password or "")) < 6:
            raise ValueError("Kata sandi minimal 6 karakter.")
        if cls.cari_email(email) is not None:
            raise ValueError("Email sudah terdaftar. Silakan masuk.")

        user = cls(nama=nama, email=email, password_hash="")
        user.set_password(password)
        return user.simpan()

    @classmethod
    def autentikasi(cls, email, password):
        user = cls.cari_email(email)
        if user is None or not user.cek_password(password):
            return None
        return user
