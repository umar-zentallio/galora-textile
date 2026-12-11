/* ==========================================================================
   Galora Textile — small helpers
   header · mobile menu · hero slider · product filter · quick view
   scroll reveal · active menu link · countdown
   ========================================================================== */
document.addEventListener("DOMContentLoaded", function () {

  /* ---------- Header: stronger glass after scrolling ---------- */
  var header = document.querySelector(".header");
  function onScroll() { header.classList.toggle("is-stuck", window.scrollY > 20); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile menu ---------- */
  var menuBtn = document.querySelector(".menu-btn");
  var drawer = document.querySelector(".drawer");
  function setMenu(open) {
    document.body.classList.toggle("menu-open", open);
    menuBtn.setAttribute("aria-expanded", open);
    drawer.setAttribute("aria-hidden", !open);
  }
  menuBtn.addEventListener("click", function () { setMenu(true); });
  drawer.addEventListener("click", function (e) {
    if (e.target.closest(".drawer__close") || e.target.closest("a")) setMenu(false);
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });

  /* ---------- Hero slider ---------- */
  var DELAY = 6000; // ms per slide
  var slides = document.querySelectorAll(".slide");
  var bars = document.querySelectorAll(".hero__progress button");
  var count = document.querySelector(".hero__count b");
  var current = 0, timer;
  document.querySelector(".hero").style.setProperty("--delay", DELAY + "ms");

  function showSlide(n) {
    current = (n + slides.length) % slides.length;
    slides.forEach(function (s, i) { s.classList.toggle("is-active", i === current); });
    bars.forEach(function (b, i) {
      b.classList.remove("is-active");
      b.classList.toggle("is-done", i < current);
    });
    void bars[current].offsetWidth;            // restart the fill animation
    bars[current].classList.add("is-active");
    count.textContent = String(current + 1).padStart(2, "0");
    clearTimeout(timer);
    timer = setTimeout(function () { showSlide(current + 1); }, DELAY);
  }

  document.querySelectorAll(".hero__arrow").forEach(function (btn) {
    btn.addEventListener("click", function () { showSlide(current + Number(btn.dataset.dir)); });
  });
  bars.forEach(function (b, i) { b.addEventListener("click", function () { showSlide(i); }); });

  var frame = document.querySelector(".hero__frame");
  var startX = null;
  frame.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
  frame.addEventListener("touchend", function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) showSlide(current + (dx < 0 ? 1 : -1));
    startX = null;
  }, { passive: true });

  showSlide(0);

  /* ---------- Product filter (+ automatic counts on the buttons) ---------- */
  var filterBtns = document.querySelectorAll(".filters button");
  var products = document.querySelectorAll(".product");

  filterBtns.forEach(function (b) {
    var n = b.dataset.cat === "all" ? products.length
          : document.querySelectorAll('.product[data-cat="' + b.dataset.cat + '"]').length;
    b.insertAdjacentHTML("beforeend", "<sup>" + n + "</sup>");
    b.addEventListener("click", function () { filterProducts(b.dataset.cat); });
  });

  function filterProducts(cat) {
    filterBtns.forEach(function (b) { b.classList.toggle("is-active", b.dataset.cat === cat); });
    products.forEach(function (p) {
      var show = cat === "all" || p.dataset.cat === cat;
      p.hidden = !show;
      if (show) { p.style.animation = "none"; p.offsetHeight; p.style.animation = ""; } // replay fade-in
    });
  }
  // collection tiles & footer links open products already filtered
  document.querySelectorAll("[data-filter]").forEach(function (el) {
    el.addEventListener("click", function () { filterProducts(el.dataset.filter); });
  });

  /* ---------- Quick View popup ---------- */
  var qv = document.querySelector(".qv");
  function openQuickView(product) {
    var img = product.querySelector(".product__img img");
    qv.querySelector(".qv__img img").src = img.src;
    qv.querySelector(".qv__img img").alt = img.alt;
    qv.querySelector(".qv__name").textContent = product.querySelector("h3").textContent;
    qv.querySelector(".qv__cat").textContent = product.querySelector(".product__cat").textContent;
    qv.querySelector(".qv__price").innerHTML = product.querySelector(".product__price").innerHTML;
    qv.querySelector(".qv__shades").innerHTML = product.querySelector(".shades").outerHTML;
    qv.querySelector(".qv__more").innerHTML = product.querySelector(".product__more").innerHTML;
    qv.querySelector(".qv__wa").href = product.querySelector(".product__wa").href;
    qv.showModal();
    document.body.classList.add("qv-open");
  }
  products.forEach(function (p) {
    var trigger = function (e) {
      if (e.target.closest(".product__wa")) return;   // WhatsApp button works normally
      openQuickView(p);
    };
    p.querySelector(".product__img").addEventListener("click", trigger);
    p.querySelector("h3").addEventListener("click", trigger);
    p.querySelector(".product__img").addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openQuickView(p); }
    });
  });
  qv.addEventListener("click", function (e) {
    if (e.target === qv || e.target.closest(".qv__close")) qv.close();   // backdrop or X
  });
  qv.addEventListener("close", function () { document.body.classList.remove("qv-open"); });

  /* ---------- Scroll reveal ---------- */
  var revealer = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting) { en.target.classList.add("in"); revealer.unobserve(en.target); }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll(".reveal").forEach(function (el) { revealer.observe(el); });

  /* ---------- Highlight the menu link of the section on screen ---------- */
  var navLinks = document.querySelectorAll(".nav a");
  var spy = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      navLinks.forEach(function (a) { a.classList.toggle("is-active", a.getAttribute("href") === "#" + en.target.id); });
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  document.querySelectorAll("section[id], footer[id]").forEach(function (s) { spy.observe(s); });

  /* ---------- Countdown (date is in data-date on .countdown) ---------- */
  var cd = document.querySelector(".countdown");
  if (cd) {
    var target = new Date(cd.dataset.date + "T00:00:00").getTime();
    var pad = function (n) { return String(n).padStart(2, "0"); };
    var set = function (u, v) { cd.querySelector('[data-unit="' + u + '"]').textContent = pad(v); };
    var tick = function () {
      var left = Math.max(0, target - Date.now()) / 1000;
      set("d", Math.floor(left / 86400));
      set("h", Math.floor(left % 86400 / 3600));
      set("m", Math.floor(left % 3600 / 60));
      set("s", Math.floor(left % 60));
    };
    tick();
    setInterval(tick, 1000);
  }

  /* ---------- Footer year ---------- */
  document.querySelectorAll(".js-year").forEach(function (el) { el.textContent = new Date().getFullYear(); });
});
