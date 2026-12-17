from datetime import date, timedelta


class StreakBelajar:
    """Rentang hari belajar berturut-turut yang dihitung dari sesi belajar."""

    def __init__(self, saat_ini, terpanjang, total_hari, aktif_hari_ini):
        self._saat_ini = saat_ini
        self._terpanjang = terpanjang
        self._total_hari = total_hari
        self._aktif_hari_ini = aktif_hari_ini

    @property
    def saat_ini(self):
        return self._saat_ini

    @property
    def terpanjang(self):
        return self._terpanjang

    @property
    def total_hari(self):
        return self._total_hari

    @property
    def aktif_hari_ini(self):
        return self._aktif_hari_ini

    @property
    def label(self):
        if self._saat_ini == 0:
            return "Belum dimulai"
        if self._aktif_hari_ini:
            return f"{self._saat_ini} hari berturut-turut"
        return f"{self._saat_ini} hari (belum belajar hari ini)"

    @classmethod
    def dari_sesi(cls, sesi, hari_ini=None):
        hari_ini = hari_ini or date.today()
        tanggal = {
            item.tanggal for item in sesi if getattr(item, "tanggal", None)
        }
        if not tanggal:
            return cls(0, 0, 0, False)

        urutan = sorted(tanggal)
        terpanjang = 0
        jejak = 0
        sebelumnya = None
        for hari in urutan:
            if sebelumnya is not None and hari - sebelumnya == timedelta(days=1):
                jejak += 1
            else:
                jejak = 1
            terpanjang = max(terpanjang, jejak)
            sebelumnya = hari

        aktif_hari_ini = hari_ini in tanggal
        awal = hari_ini if aktif_hari_ini else hari_ini - timedelta(days=1)
        saat_ini = 0
        hari = awal
        while hari in tanggal:
            saat_ini += 1
            hari -= timedelta(days=1)

        return cls(saat_ini, terpanjang, len(tanggal), aktif_hari_ini)
