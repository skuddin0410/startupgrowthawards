/* Startup Growth Awards — small enhancements. The site works without this file. */
(function () {
  "use strict";

  // Mobile menu: the button shows and hides the navigation.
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

  // Home page figures count up once, the first time they scroll into view.
  var figures = document.querySelectorAll("[data-count]");
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (figures.length && "IntersectionObserver" in window && !calm) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) { return; }
        seen.unobserve(entry.target);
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
    figures.forEach(function (el) { seen.observe(el); });
  }
})();
