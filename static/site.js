// sitegen (D45): the look and theme switchers (remembered in this browser) and KaTeX.
(function () {
  var root = document.documentElement;
  // an old TiddlyWiki address (#Page%20Title) on the home page goes to that page's new address
  if (window.SG_PAGES && location.hash.length > 1) {
    var t = decodeURIComponent(location.hash.slice(1));
    if (window.SG_PAGES[t]) { location.replace(window.SG_PAGES[t]); return; }
  }
  // tabs (<<tabs>>): one panel at a time; without JavaScript every panel shows, each with its title
  document.querySelectorAll(".sg-tabs").forEach(function (box) {
    box.classList.add("js");
    var btns = box.querySelectorAll(".sg-tabbar button"), panels = box.querySelectorAll(".sg-tabpanel");
    panels.forEach(function (pn) { pn.hidden = pn.getAttribute("data-on") !== "1"; });
    btns.forEach(function (b, i) {
      b.addEventListener("click", function () {
        btns.forEach(function (x, j) { x.setAttribute("aria-selected", i === j ? "true" : "false"); panels[j].hidden = i !== j; });
      });
    });
  });
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  var look = document.getElementById("sg-look");
  if (look) {
    look.value = root.dataset.look;
    look.addEventListener("change", function () { root.dataset.look = look.value; save("sg-look", look.value); });
  }
  var theme = document.getElementById("sg-theme");
  var order = ["auto", "light", "dark"], names = { auto: "◐", light: "☀", dark: "☾" };
  function showTheme() { if (theme) { theme.textContent = names[root.dataset.theme] || "◐"; theme.title = "Theme: " + root.dataset.theme; } }
  if (theme) {
    showTheme();
    theme.addEventListener("click", function () {
      var next = order[(order.indexOf(root.dataset.theme) + 1) % order.length];
      root.dataset.theme = next; save("sg-theme", next); showTheme();
    });
  }
  // close the phone drawer when a link in it is followed
  var tog = document.getElementById("sg-nav-toggle");
  document.querySelectorAll(".sg-nav a").forEach(function (a) { a.addEventListener("click", function () { if (tog) tog.checked = false; }); });
  // keep the current page in view in the sidebar
  var cur = document.querySelector(".sg-nav a.current"), side = document.querySelector(".sg-nav");
  if (cur && side && side.scrollHeight > side.clientHeight) {      // scroll the sidebar only, never the page
    var top = cur.getBoundingClientRect().top - side.getBoundingClientRect().top + side.scrollTop;
    side.scrollTop = Math.max(0, top - side.clientHeight / 2);
  }

  if (window.renderMathInElement) {
    document.querySelectorAll(".sg-article, .sg-toc").forEach(function (el) {
      renderMathInElement(el, {
        delimiters: [{ left: "\\[", right: "\\]", display: true }, { left: "\\(", right: "\\)", display: false }],
        macros: window.SG_MATH_MACROS || {}, throwOnError: false, ignoredClasses: ["sg-unsupported"]
      });
    });
  }
})();
