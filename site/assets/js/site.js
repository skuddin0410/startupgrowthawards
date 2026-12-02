/* Startup Growth Awards — small enhancements. The site works without this file.

   1. Mobile menu.
   2. Figures count up the first time they are seen.
   3. Motion: sections ease in as they scroll into view, the winners page marks the award you are
      reading, and a thin line under the header shows how far down the page you are.
   Everything in 2 and 3 is skipped for visitors who ask their device for reduced motion. */
(function () {
  "use strict";

  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var canObserve = "IntersectionObserver" in window;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* ---- 1. mobile menu ---- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  function closeMenu() {
    nav.classList.remove("open");
    toggle.setAttribute("aria-expanded", "false");
    toggle.textContent = "Menu";
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Close" : "Menu";
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("open")) {
        closeMenu();
        toggle.focus();
      }
    });
  }

  if (calm || !canObserve) { return; }

  /* ---- 2. figures count up ---- */
  var counted = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) { return; }
      counted.unobserve(entry.target);
      var el = entry.target;
      var match = /^(\d+)(.*)$/.exec(el.getAttribute("data-count"));
      if (!match) { return; }
      var target = parseInt(match[1], 10), suffix = match[2], start = null;
      function frame(now) {
        if (start === null) { start = now; }
        var t = Math.min(1, (now - start) / 1400);
        var eased = 1 - Math.pow(1 - t, 3);
        el.textContent = Math.round(target * eased) + suffix;
        if (t < 1) { requestAnimationFrame(frame); }
      }
      requestAnimationFrame(frame);
    });
  }, { threshold: 0.6 });
  each(document.querySelectorAll("[data-count]"), function (el) { counted.observe(el); });

  /* ---- 3a. sections ease in as they are scrolled to ----
     Blocks listed here start hidden only if they are below the screen when the page opens, so nothing
     visible ever flickers. Blocks that arrive together are staggered. The helper classes are removed
     once the block has settled, so they never interfere with hover effects. */
  var BLOCKS = [
    ".cta", ".tier", ".category", ".group", ".winner-photo", ".winner-body", ".panel", ".contact-details",
    ".section .prose", ".section .photo", ".section-head", ".index-head", ".index-list li", ".figure",
    ".outcomes li", ".card", ".stats li", ".member", ".steps li", ".callout", ".section h2", ".footer-grid > *"
  ].join(",");
  var fold = window.innerHeight * 0.92;
  var blocks = [];
  each(document.querySelectorAll(BLOCKS), function (el) {
    if (el.parentElement && el.parentElement.closest(".reveal")) { return; }   // its container already eases in
    if (el.getBoundingClientRect().top < fold) { return; }                      // already on screen
    el.classList.add("reveal");
    blocks.push(el);
  });
  var revealed = new IntersectionObserver(function (entries) {
    var arriving = entries.filter(function (entry) { return entry.isIntersecting; });
    arriving.forEach(function (entry, i) {
      var el = entry.target, delay = Math.min(i, 5) * 70;
      revealed.unobserve(el);
      el.style.setProperty("--delay", delay + "ms");
      el.classList.add("is-visible");
      window.setTimeout(function () {
        el.classList.remove("reveal", "is-visible");
        el.style.removeProperty("--delay");
      }, 1400 + delay);
    });
  }, { rootMargin: "0px 0px -8% 0px" });
  blocks.forEach(function (el) { revealed.observe(el); });

  /* ---- 3b. winners page: mark the award being read ---- */
  var jump = document.querySelector(".jump ul");
  if (jump) {
    var links = {};
    each(jump.querySelectorAll("a"), function (a) { links[a.getAttribute("href").slice(1)] = a; });
    var reading = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var link = links[entry.target.id];
        if (!entry.isIntersecting || !link) { return; }
        each(jump.querySelectorAll(".is-current"), function (a) { a.classList.remove("is-current"); });
        link.classList.add("is-current");
        jump.scrollTo({ left: link.offsetLeft - jump.clientWidth / 2 + link.offsetWidth / 2, behavior: "smooth" });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    each(document.querySelectorAll(".winner"), function (el) { reading.observe(el); });
  }

  /* ---- 3c. reading progress under the header ---- */
  var header = document.querySelector(".site-header");
  if (header) {
    var bar = document.createElement("span");
    bar.className = "progress";
    bar.setAttribute("aria-hidden", "true");
    header.appendChild(bar);
    var queued = false;
    var update = function () {
      queued = false;
      var room = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = "scaleX(" + (room > 0 ? Math.min(1, window.scrollY / room) : 0) + ")";
    };
    if (window.__sgaProgress) { window.removeEventListener("scroll", window.__sgaProgress); }
    window.__sgaProgress = function () { if (!queued) { queued = true; requestAnimationFrame(update); } };
    window.addEventListener("scroll", window.__sgaProgress, { passive: true });
    update();
  }
})();
