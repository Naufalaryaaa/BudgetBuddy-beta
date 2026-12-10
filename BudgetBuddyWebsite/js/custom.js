/* BudgetBuddy Website — Lightweight Vanilla Interactions */
(function () {
  "use strict";

  var header = document.querySelector(".site-header");
  if (header) {
    window.addEventListener(
      "scroll",
      function () {
        header.classList.toggle("scrolled", window.scrollY > 10);
      },
      { passive: true }
    );
  }

  var toggleBtn = document.querySelector("[data-nav-toggle]");
  var navMenu = document.querySelector("[data-nav-menu]");
  if (toggleBtn && navMenu) {
    toggleBtn.addEventListener("click", function () {
      var isOpen = navMenu.classList.toggle("open");
      toggleBtn.setAttribute("aria-expanded", String(isOpen));
    });
  }

  var eyeBtn = document.querySelector("[data-toggle-balance]");
  if (eyeBtn) {
    var hidden = false;
    eyeBtn.addEventListener("click", function () {
      hidden = !hidden;
      eyeBtn.textContent = hidden ? "Tampilkan" : "Sembunyikan";
      document.querySelectorAll("[data-mask-value]").forEach(function (el) {
        if (!el.getAttribute("data-real-value")) {
          el.setAttribute("data-real-value", el.textContent);
        }
        el.textContent = hidden
          ? el.getAttribute("data-mask-value")
          : el.getAttribute("data-real-value");
      });
    });
  }

  document.querySelectorAll("[data-subscribe-form]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var input = form.querySelector("input[type='email']");
      var msg = form.querySelector("[data-subscribe-msg]");
      if (!input || !msg) return;
      var email = input.value.trim();
      if (!email || email.indexOf("@") === -1) {
        msg.textContent = "Masukkan alamat email yang valid.";
        msg.style.color = "#E11D48";
        return;
      }
      msg.textContent = "Terima kasih! Info pembaruan akan dikirim ke " + email + ".";
      msg.style.color = "#059669";
      input.value = "";
    });
  });

  // Interactive Catat Cepat pill switch in Hero Preview
  var quickPills = document.querySelectorAll("[data-hero-pill]");
  var quickHint = document.querySelector("[data-hero-pill-hint]");
  var pillHints = {
    Pengeluaran: "Catat belanja harian & otomatis masuk 4 kartu",
    Pendapatan: "Catat gaji atau bonus langsung ke saldo",
    Tagihan: "Jadwalkan jatuh tempo & tandai Lunas 1-klik",
  };
  quickPills.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var mode = btn.getAttribute("data-hero-pill");
      quickPills.forEach(function (b) {
        b.classList.toggle("active", b === btn);
      });
      if (quickHint && pillHints[mode]) {
        quickHint.textContent = pillHints[mode];
      }
    });
  });
})();
