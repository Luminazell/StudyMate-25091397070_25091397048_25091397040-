from datetime import date


class PrioritasOtomatis:
    """Urutan pengerjaan tugas yang dihitung dari deadline dan prioritas."""

    BOBOT = {"Tinggi": 6, "Sedang": 3, "Rendah": 0}
    TINGKAT = (
        (200, "Mendesak", "#E1322B"),
        (160, "Tinggi", "#D4630A"),
        (120, "Sedang", "#2347E0"),
        (0, "Rendah", "#0B8A5F"),
    )

    def __init__(self, tugas, skor, level, warna, alasan, info_deadline, peringkat=0):
        self._tugas = tugas
        self._skor = skor
        self._level = level
        self._warna = warna
        self._alasan = alasan
        self._info_deadline = info_deadline
        self._peringkat = peringkat

    @property
    def tugas(self):
        return self._tugas

    @property
    def skor(self):
        return self._skor

    @property
    def level(self):
        return self._level

    @property
    def warna(self):
        return self._warna

    @property
    def alasan(self):
        return self._alasan

    @property
    def info_deadline(self):
        return self._info_deadline

    @property
    def peringkat(self):
        return self._peringkat

    @peringkat.setter
    def peringkat(self, value):
        self._peringkat = value

    @classmethod
    def _urgensi(cls, tugas):
        sisa = tugas.sisa_hari
        if sisa is None:
            return 10, "Tanpa deadline"
        if sisa < 0:
            return 200 + abs(sisa), f"terlambat {abs(sisa)} hari"
        if sisa == 0:
            return 180, "deadline hari ini"
        if sisa == 1:
            return 160, "deadline besok"
        if sisa <= 3:
            return 140 - (sisa - 2) * 20, f"{sisa} hari lagi"
        if sisa <= 7:
            return 100 - (sisa - 4) * 10, f"{sisa} hari lagi"
        return max(20, 60 - (sisa - 8) * 2), f"{sisa} hari lagi"

    @classmethod
    def dari_tugas(cls, daftar_tugas):
        hasil = []
        for tugas in daftar_tugas:
            if tugas.selesai:
                continue
            urgensi, info = cls._urgensi(tugas)
            skor = urgensi + cls.BOBOT.get(tugas.prioritas, 15)
            level, warna = next(
                (level, warna)
                for batas, level, warna in cls.TINGKAT
                if skor >= batas
            )
            if info == "Tanpa deadline":
                alasan = f"{info}, prioritas {tugas.prioritas.lower()}."
            elif info.startswith(("deadline", "terlambat")):
                alasan = f"{info.capitalize()}, prioritas {tugas.prioritas.lower()}."
            else:
                alasan = f"Deadline {info}, prioritas {tugas.prioritas.lower()}."
            hasil.append(cls(tugas, skor, level, warna, alasan, info))

        hasil.sort(
            key=lambda item: (
                -item.skor,
                item.tugas.deadline or date.max,
                item.tugas.id or 0,
            )
        )
        for peringkat, item in enumerate(hasil, start=1):
            item.peringkat = peringkat
        return hasil

    @classmethod
    def urutan_tugas(cls, daftar_tugas):
        prioritas = cls.dari_tugas(daftar_tugas)
        peringkat = {item.tugas.id: item.peringkat for item in prioritas}
        return sorted(
            daftar_tugas,
            key=lambda tugas: peringkat.get(tugas.id, 999) if not tugas.selesai else 999,
        )
