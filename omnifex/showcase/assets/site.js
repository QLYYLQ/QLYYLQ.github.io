/* ==========================================================================
   OMNIFEX SHOWCASE · site.js
   No dependencies, no CDN. Each feature fails independently.
   - scroll spy for nav + toc
   - one-shot reveal (150-300ms, no bounce)
   - count-up on stat values
   - band ground switch (demo utility)
   - heading anchor copy
   ========================================================================== */

(function () {
  "use strict";

  /* Lets the inline bootstrap drop .js if this file never executes. */
  window.__omnifexReady = true;

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function rafThrottle(fn) {
    var queued = false;
    return function () {
      if (queued) return;
      queued = true;
      window.requestAnimationFrame(function () {
        queued = false;
        fn();
      });
    };
  }

  /* ---------------------------------------------------------------- reveal */
  (function () {
    var items = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
    if (!items.length) return;

    function show(el) { el.classList.add("is-in"); }

    if (reduceMotion || !("IntersectionObserver" in window)) {
      items.forEach(show);
      return;
    }

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          show(entry.target);
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });

    items.forEach(function (el) { io.observe(el); });

    /* Safety: never leave copy invisible if the observer misses. */
    window.setTimeout(function () {
      items.forEach(function (el) {
        if (el.getBoundingClientRect().top < window.innerHeight) show(el);
      });
    }, 2500);
  })();

  /* -------------------------------------------------------------- count-up */
  (function () {
    var nodes = Array.prototype.slice.call(document.querySelectorAll("[data-count]"));
    if (!nodes.length) return;

    function format(value, decimals) {
      return new Intl.NumberFormat("en-US", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
      }).format(value);
    }

    function run(el) {
      var target = parseFloat(el.getAttribute("data-count"));
      if (isNaN(target)) return;
      var decimals = parseInt(el.getAttribute("data-decimals") || "0", 10);
      var suffix = el.getAttribute("data-suffix") || "";
      if (reduceMotion) {
        el.textContent = format(target, decimals) + suffix;
        return;
      }
      var start = null;
      var duration = 760;
      function step(now) {
        if (start === null) start = now;
        var t = Math.min(1, (now - start) / duration);
        var eased = 1 - Math.pow(1 - t, 3);
        el.textContent = format(target * eased, decimals) + suffix;
        if (t < 1) {
          window.requestAnimationFrame(step);
        } else {
          el.textContent = format(target, decimals) + suffix;
        }
      }
      el.textContent = format(0, decimals) + suffix;
      window.requestAnimationFrame(step);
    }

    if (!("IntersectionObserver" in window)) {
      nodes.forEach(run);
      return;
    }

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          run(entry.target);
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.35 });

    nodes.forEach(function (el) { io.observe(el); });
  })();

  /* ------------------------------------------------------------- scroll spy */
  (function () {
    var sections = Array.prototype.slice.call(document.querySelectorAll("[data-section], main section[id]"));
    if (!sections.length) return;

    var links = Array.prototype.slice.call(document.querySelectorAll("[data-nav-link], [data-toc-link]"));

    function currentId() {
      var line = window.innerHeight * 0.34;
      var current = sections[0].id;
      sections.forEach(function (section) {
        if (section.getBoundingClientRect().top <= line) current = section.id;
      });
      return current;
    }

    function update() {
      var id = currentId();
      links.forEach(function (link) {
        var target = (link.getAttribute("href") || "").replace(/^.*#/, "");
        if (target && target === id) {
          link.setAttribute("aria-current", "true");
        } else {
          link.removeAttribute("aria-current");
        }
      });
    }

    window.addEventListener("scroll", rafThrottle(update), { passive: true });
    window.addEventListener("resize", rafThrottle(update));
    update();
  })();

  /* ------------------------------------------------------------ band switch */
  (function () {
    var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-band-toggle]"));
    if (!buttons.length) return;

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var band = btn.closest(".band");
        if (!band) return;
        var isInk = band.classList.toggle("band--ink");
        btn.setAttribute("aria-pressed", isInk ? "true" : "false");
        var state = band.querySelector("[data-band-state]");
        if (state) state.textContent = isInk ? "深色图版" : "纸色图版";
      });
    });
  })();

  /* ------------------------------------------------------------ anchor copy */
  (function () {
    var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-anchor]"));
    if (!buttons.length) return;

    function fallbackCopy(text) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
      document.body.removeChild(area);
      return ok;
    }

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function (event) {
        event.preventDefault();
        var id = btn.getAttribute("data-anchor");
        if (!id) return;
        var url = window.location.origin + window.location.pathname + window.location.search + "#" + id;
        if (window.history && window.history.replaceState) {
          window.history.replaceState(null, "", "#" + id);
        }

        var note = btn.parentNode.querySelector(".copy-note") ||
                   btn.closest(".section-head").querySelector(".copy-note");

        function done(ok) {
          if (!note) return;
          note.textContent = ok ? "链接已复制" : "复制失败";
          note.classList.add("is-on");
          window.setTimeout(function () {
            note.classList.remove("is-on");
          }, 1600);
        }

        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(url).then(function () { done(true); }, function () {
            done(fallbackCopy(url));
          });
        } else {
          done(fallbackCopy(url));
        }
      });
    });
  })();
})();
