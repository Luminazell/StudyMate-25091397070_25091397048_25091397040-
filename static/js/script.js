document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const menuBtn = document.getElementById("menuBtn");

    function closeSidebar() {
        if (!sidebar) return;
        sidebar.classList.remove("is-open");
        if (overlay) overlay.classList.remove("is-visible");
    }

    if (menuBtn && sidebar) {
        menuBtn.addEventListener("click", function () {
            const isOpen = sidebar.classList.toggle("is-open");
            if (overlay) overlay.classList.toggle("is-visible", isOpen);
        });
    }

    if (overlay) {
        overlay.addEventListener("click", closeSidebar);
    }

    if (sidebar) {
        sidebar.querySelectorAll("a").forEach(function (link) {
            link.addEventListener("click", closeSidebar);
        });
    }

    document.querySelectorAll(".toast").forEach(function (toast) {
        const closeBtn = toast.querySelector(".toast-close");

        function hideToast() {
            toast.classList.add("is-hiding");
            setTimeout(function () {
                toast.remove();
            }, 240);
        }

        if (closeBtn) closeBtn.addEventListener("click", hideToast);
        setTimeout(hideToast, 6000);
    });

    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const pesan = form.getAttribute("data-confirm") || "Yakin ingin melanjutkan?";
            if (!window.confirm(pesan)) {
                event.preventDefault();
            }
        });
    });

    const clock = document.getElementById("clock");
    if (clock) {
        const tanggal = new Intl.DateTimeFormat("id-ID", {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        });
        const jam = new Intl.DateTimeFormat("id-ID", {
            hour: "2-digit",
            minute: "2-digit"
        });

        function perbaruiJam() {
            const sekarang = new Date();
            clock.textContent = tanggal.format(sekarang) + " - " + jam.format(sekarang);
        }

        perbaruiJam();
        setInterval(perbaruiJam, 30000);
    }
    // Pesan validasi berbahasa Indonesia untuk kolom tanggal, jam, dan angka.
    document.querySelectorAll('input[type="date"], input[type="time"], input[type="number"]').forEach(function (el) {
        const jenis = el.type === "date" ? "Tanggal" : el.type === "time" ? "Jam" : "Angka";

        el.addEventListener("invalid", function () {
            el.setCustomValidity("");
            if (el.validity.valueMissing) {
                el.setCustomValidity("Kolom ini wajib diisi.");
            } else if (el.validity.badInput) {
                el.setCustomValidity(jenis + " belum lengkap. Isi semua bagiannya, atau kosongkan dengan menekan Backspace.");
            } else if (el.validity.rangeUnderflow || el.validity.rangeOverflow || el.validity.stepMismatch) {
                el.setCustomValidity("Isi nilai yang sesuai batas (" + (el.min || "") + (el.max ? " - " + el.max : "") + ").");
            }
        });

        ["input", "change"].forEach(function (nama) {
            el.addEventListener(nama, function () {
                el.setCustomValidity("");
            });
        });
    });
});
