/* The card game's pages (web/templates/card_game*.html): the print page's size switch and
   its print buttons. Everything works without this file except choosing the large size
   and printing the backs or a single sheet. */
(function () {
  "use strict";
  var body = document.body;
  if (!body.classList.contains("cg")) return;

  // Controls that need JavaScript are in the page hidden; show them.
  Array.prototype.forEach.call(document.querySelectorAll(".cg .js-only[hidden]"), function (el) { el.hidden = false; });

  // The size switch: pocket cards (nine to a page) or large ones (four to a page). The page
  // holds both layouts; CSS shows the one named in <body data-size>.
  var form = document.querySelector(".cg-print-form");
  var sheets = document.querySelector(".cg-sheets");
  var count = document.querySelector("[data-cg-count]");
  var sizes = {};
  try { sizes = JSON.parse((sheets && sheets.dataset.sizes) || "{}"); } catch (e) { sizes = {}; }

  function setSize(size) {
    body.dataset.size = size;
    var n = sizes[size];
    if (count && n) count.textContent = n + " sheets to cut out, then the picture credits.";
    // Remembering the choice is a convenience only; storage can be missing or refuse.
    try { window.localStorage.setItem("cg-size", size); } catch (e) { /* fine */ }
  }

  if (form) {
    var saved = null;
    try { saved = window.localStorage.getItem("cg-size"); } catch (e) { saved = null; }
    if (saved === "poker" || saved === "large") form.elements.size.value = saved;
    setSize(form.elements.size.value);
    form.addEventListener("change", function (e) {
      if (e.target.name === "size") setSize(e.target.value);
    });
  }

  // Print buttons: data-cg-print says what to print; card-game-print.css hides the rest.
  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-cg-print]");
    if (!btn) return;
    var what = btn.dataset.cgPrint;
    if (what === "test" || what === "backs" || what === "extras") body.dataset.printing = what;
    var done = function () {
      delete body.dataset.printing;
      window.removeEventListener("afterprint", done);
    };
    window.addEventListener("afterprint", done);
    window.print();
  });
})();
