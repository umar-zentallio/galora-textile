/* ==========================================================================
   Galora Textile — product pages (/p/<name>)
   header · mobile menu · photo gallery · scroll reveal · footer year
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

  /* ---------- Photo gallery: thumbnails, arrow keys, swipe ---------- */
  var frame = document.querySelector(".pp__img");
  var photo = frame && frame.querySelector("img");
  var thumbs = document.querySelectorAll(".pp__thumbs button");
  var at = 0;

  function showPhoto(n) {
    if (!thumbs.length) return;
    at = (n + thumbs.length) % thumbs.length;
    var t = thumbs[at];
    if (photo.getAttribute("src") !== t.dataset.src) {
      frame.classList.add("is-loading");
      photo.srcset = t.dataset.srcset;
      photo.src = t.dataset.src;
    }
    thumbs.forEach(function (b, i) {
      b.classList.toggle("is-active", i === at);
      b.setAttribute("aria-pressed", i === at);
    });
  }
  if (photo) {
    photo.addEventListener("load", function () { frame.classList.remove("is-loading"); });
    photo.addEventListener("error", function () { frame.classList.remove("is-loading"); });
  }
  thumbs.forEach(function (b, i) { b.addEventListener("click", function () { showPhoto(i); }); });
  document.addEventListener("keydown", function (e) {
    if (document.body.classList.contains("menu-open")) return;
    if (e.key === "ArrowRight") showPhoto(at + 1);
    if (e.key === "ArrowLeft") showPhoto(at - 1);
  });
  if (frame) {
    var startX = null;
    frame.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
    frame.addEventListener("touchend", function (e) {
      if (startX === null) return;
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 40) showPhoto(at + (dx < 0 ? 1 : -1));
      startX = null;
    }, { passive: true });
  }

  /* ---------- Scroll reveal ---------- */
  var revealer = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting) { en.target.classList.add("in"); revealer.unobserve(en.target); }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll(".reveal").forEach(function (el) { revealer.observe(el); });

  /* ---------- Footer year ---------- */
  document.querySelectorAll(".js-year").forEach(function (el) { el.textContent = new Date().getFullYear(); });
});
