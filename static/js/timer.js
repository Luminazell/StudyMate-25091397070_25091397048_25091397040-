document.addEventListener("DOMContentLoaded", function () {
    const body = document.body;
    const userId = body.dataset.timerUser || "";
    const kunci = "studymate-timer-" + userId;
    const timerUrl = body.dataset.timerUrl || "/timer";
    const simpanUrl = body.dataset.timerSimpanUrl || "/timer/selesai";
    const redirectUrl = body.dataset.timerRedirectUrl || "/statistik";

    if (!userId) {
        try {
            for (let i = localStorage.length - 1; i >= 0; i -= 1) {
                const nama = localStorage.key(i);
                if (nama && nama.startsWith("studymate-timer-")) {
                    localStorage.removeItem(nama);
                }
            }
        } catch (error) {
            return;
        }
        return;
    }

    const panel = document.getElementById("timerPanel");
    let el = {};
    let widget = null;
    let terpasang = false;
    let sedangMenyimpan = false;

    function keadaanAwal() {
        return {
            status: "siap",
            targetDetik: 0,
            berjalanDetik: 0,
            mulaiPada: null,
            sedangTransisi: false,
            judul: "",
            mataKuliah: ""
        };
    }

    function muat() {
        try {
            const nilai = JSON.parse(localStorage.getItem(kunci));
            if (!nilai || typeof nilai !== "object") return null;
            return Object.assign(keadaanAwal(), nilai);
        } catch (error) {
            return null;
        }
    }

    let state = muat() || keadaanAwal();

    function simpan() {
        try {
            localStorage.setItem(kunci, JSON.stringify(state));
        } catch (error) {
            return;
        }
    }

    function detikBerjalan() {
        let total = Number(state.berjalanDetik) || 0;
        if (state.status === "jalan" && state.mulaiPada) {
            total += Math.floor((Date.now() - Number(state.mulaiPada)) / 1000);
        }
        return Math.max(0, total);
    }

    function format(detik) {
        const nilai = Math.max(0, Math.floor(detik));
        const jam = Math.floor(nilai / 3600);
        const menit = Math.floor((nilai % 3600) / 60);
        const detikAkhir = nilai % 60;
        return [jam, menit, detikAkhir].map(function (bagian) {
            return String(bagian).padStart(2, "0");
        }).join(":");
    }

    function teksStatus() {
        const daftar = {
            siap: "Siap",
            jalan: "Berjalan",
            jeda: "Dijeda",
            selesai: "Selesai"
        };
        return daftar[state.status] || "Siap";
    }

    function kelasStatus() {
        if (state.status === "jalan") return "chip chip-success";
        if (state.status === "jeda") return "chip chip-warning";
        if (state.status === "selesai") return "chip chip-info";
        return "chip chip-neutral";
    }

    function reaktivasi() {
        if (state.status === "jalan" && (state.sedangTransisi || !state.mulaiPada)) {
            state.mulaiPada = Date.now();
            state.sedangTransisi = false;
            simpan();
        }
    }

    function ambilElemen() {
        if (!panel || Object.keys(el).length) return;
        el = {
            form: document.getElementById("timerForm"),
            jam: document.getElementById("timerJam"),
            menit: document.getElementById("timerMenit"),
            judul: document.getElementById("timerJudul"),
            mataKuliah: document.getElementById("timerMataKuliah"),
            display: document.getElementById("timerDisplay"),
            sisa: document.getElementById("timerSisa"),
            progress: document.getElementById("timerProgress"),
            target: document.getElementById("timerTargetInfo"),
            status: document.getElementById("timerStatus"),
            start: document.getElementById("timerStart"),
            pause: document.getElementById("timerPause"),
            resume: document.getElementById("timerResume"),
            selesai: document.getElementById("timerSelesai"),
            reset: document.getElementById("timerReset")
        };
    }

    function buatWidget() {
        if (widget) return widget;
        widget = document.createElement("div");
        widget.className = "timer-float";
        widget.id = "timerFloat";
        widget.innerHTML =
            '<span class="timer-float-mark">S</span>' +
            '<div class="timer-float-body">' +
            '<strong id="timerFloatWaktu">00:00:00</strong>' +
            '<span id="timerFloatInfo">Timer belajar</span>' +
            "</div>" +
            '<div class="timer-float-actions">' +
            '<button type="button" class="timer-float-btn" data-timer-action="jeda" aria-label="Jeda">II</button>' +
            '<button type="button" class="timer-float-btn" data-timer-action="lanjut" aria-label="Lanjutkan">&gt;</button>' +
            '<button type="button" class="timer-float-btn" data-timer-action="selesai" aria-label="Selesai">&#10003;</button>' +
            '<a class="timer-float-btn" data-timer-buka aria-label="Buka halaman timer">&#8599;</a>' +
            "</div>";
        const tautan = widget.querySelector("[data-timer-buka]");
        if (tautan) tautan.href = timerUrl;
        document.body.appendChild(widget);
        return widget;
    }

    function aturTombol() {
        if (!panel) return;
        const siap = state.status === "siap";
        const jalan = state.status === "jalan";
        const jeda = state.status === "jeda";

        el.start.hidden = !siap;
        el.pause.hidden = !jalan;
        el.resume.hidden = !jeda;
        el.selesai.hidden = !(jalan || jeda);
        el.reset.hidden = state.status === "selesai" || sedangMenyimpan;

        [el.jam, el.menit, el.judul, el.mataKuliah].forEach(function (input) {
            input.disabled = !siap || sedangMenyimpan;
        });
        [el.start, el.pause, el.resume, el.selesai, el.reset].forEach(function (tombol) {
            tombol.disabled = sedangMenyimpan;
        });
    }

    function renderPanel(berjalan, sisa, target) {
        if (!panel) return;

        el.display.textContent = target ? format(sisa) : "00:00:00";
        el.sisa.textContent = target
            ? "Berjalan " + format(berjalan) + " dari target " + format(target)
            : "Atur durasi lalu tekan Mulai.";
        el.progress.style.width = (target ? Math.min(100, berjalan / target * 100) : 0) + "%";
        el.target.textContent = target ? "Target: " + format(target) : "Target: belum diatur";
        el.status.textContent = teksStatus();
        el.status.className = kelasStatus();
        aturTombol();
    }

    function renderWidget(sisa) {
        const aktif = (state.status === "jalan" || state.status === "jeda") && !sedangMenyimpan;
        if (!aktif) {
            if (widget) widget.hidden = true;
            return;
        }

        const w = buatWidget();
        w.hidden = false;
        const waktu = w.querySelector("#timerFloatWaktu");
        const info = w.querySelector("#timerFloatInfo");
        const tombolJeda = w.querySelector('[data-timer-action="jeda"]');
        const tombolLanjut = w.querySelector('[data-timer-action="lanjut"]');
        const tombolSelesai = w.querySelector('[data-timer-action="selesai"]');

        if (waktu) waktu.textContent = format(sisa);
        if (info) {
            info.textContent = (state.status === "jeda" ? "Dijeda" : "Berjalan")
                + " · " + (state.mataKuliah || state.judul || "Timer belajar");
        }
        if (tombolJeda) tombolJeda.hidden = state.status !== "jalan";
        if (tombolLanjut) tombolLanjut.hidden = state.status !== "jeda";
        if (tombolSelesai) tombolSelesai.hidden = !(state.status === "jalan" || state.status === "jeda");
    }

    function render() {
        const target = Number(state.targetDetik) || 0;
        const berjalan = detikBerjalan();
        const sisa = Math.max(0, target - berjalan);

        renderPanel(berjalan, sisa, target);
        renderWidget(sisa);

        if (state.status === "jalan" && target > 0 && berjalan >= target) {
            selesaikan(true);
        }
    }

    function mulai() {
        if (!panel || state.status !== "siap" || sedangMenyimpan) return;

        const jam = parseInt(el.jam.value, 10) || 0;
        const menit = parseInt(el.menit.value, 10) || 0;
        const target = jam * 3600 + menit * 60;

        if (target <= 0) {
            window.alert("Durasi harus lebih dari 0 menit.");
            return;
        }

        state.targetDetik = target;
        state.judul = el.judul.value.trim() || "Sesi timer belajar";
        state.mataKuliah = el.mataKuliah.value.trim() || "Umum";
        state.berjalanDetik = 0;
        state.status = "jalan";
        state.mulaiPada = Date.now();
        state.sedangTransisi = false;
        simpan();
        render();
    }

    function jeda() {
        if (state.status !== "jalan" || sedangMenyimpan) return;
        state.berjalanDetik = detikBerjalan();
        state.status = "jeda";
        state.mulaiPada = null;
        state.sedangTransisi = false;
        simpan();
        render();
    }

    function lanjut() {
        if (state.status !== "jeda" || sedangMenyimpan) return;
        state.status = "jalan";
        state.mulaiPada = Date.now();
        state.sedangTransisi = false;
        simpan();
        render();
    }

    function aturUlang() {
        if (sedangMenyimpan) return;
        try {
            localStorage.removeItem(kunci);
        } catch (error) {
            state = keadaanAwal();
            render();
            return;
        }
        state = keadaanAwal();
        render();
    }

    async function selesaikan(otomatis) {
        if (sedangMenyimpan) return;

        const detik = detikBerjalan();
        if (detik <= 0) {
            window.alert("Timer belum berjalan. Tekan Mulai terlebih dahulu.");
            return;
        }

        sedangMenyimpan = true;
        state.berjalanDetik = detik;
        state.status = "selesai";
        state.mulaiPada = null;
        state.sedangTransisi = false;
        simpan();
        render();

        try {
            const response = await fetch(simpanUrl, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    detik: detik,
                    target_detik: state.targetDetik,
                    judul: state.judul,
                    mata_kuliah: state.mataKuliah,
                    otomatis: otomatis
                })
            });
            const hasil = await response.json();
            if (!response.ok || !hasil.ok) {
                throw new Error(hasil.pesan || "Sesi timer gagal disimpan.");
            }
            try {
                localStorage.removeItem(kunci);
            } catch (error) {
                window.location.href = redirectUrl;
                return;
            }
            window.location.href = redirectUrl;
        } catch (error) {
            sedangMenyimpan = false;
            state.status = "jeda";
            state.mulaiPada = null;
            simpan();
            render();
            window.alert(error.message || "Sesi timer gagal disimpan.");
        }
    }

    function pasang() {
        if (terpasang) return;
        terpasang = true;
        ambilElemen();

        if (panel) {
            el.form.addEventListener("submit", function (event) {
                event.preventDefault();
            });
            el.start.addEventListener("click", mulai);
            el.pause.addEventListener("click", jeda);
            el.resume.addEventListener("click", lanjut);
            el.selesai.addEventListener("click", function () {
                selesaikan(false);
            });
            el.reset.addEventListener("click", aturUlang);
        }

        document.addEventListener("click", function (event) {
            const tombol = event.target.closest("[data-timer-action]");
            if (!tombol) return;
            const aksi = tombol.dataset.timerAction;
            if (aksi === "jeda") jeda();
            if (aksi === "lanjut") lanjut();
            if (aksi === "selesai") selesaikan(false);
        });

        window.addEventListener("pagehide", function () {
            if (state.status === "jalan" && !sedangMenyimpan) {
                state.berjalanDetik = detikBerjalan();
                state.mulaiPada = null;
                state.sedangTransisi = true;
                simpan();
            }
        });

        window.addEventListener("pageshow", function (event) {
            if (!event.persisted) return;
            reaktivasi();
            render();
        });
    }

    ambilElemen();
    reaktivasi();
    if (state.judul && el.judul) el.judul.value = state.judul;
    if (state.mataKuliah && el.mataKuliah) el.mataKuliah.value = state.mataKuliah;
    if (state.targetDetik && el.jam && el.menit) {
        el.jam.value = Math.floor(state.targetDetik / 3600);
        el.menit.value = Math.floor((state.targetDetik % 3600) / 60);
    }

    pasang();
    render();
    setInterval(render, 1000);
});
