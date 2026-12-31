// Buttons that open or close a dialog, and the copy control on a record card.
//
// Written as attributes read here, never as inline `onclick` handlers, so a page can send a
// Content-Security-Policy that allows no inline script.
//
//   data-dialog-open="<id>"   opens the dialog with that id as a modal.
//   data-dialog-close         closes the dialog the button sits in.
//   data-card-copy="<text>"   copies the text. A record card is one link, so the click
//                             goes no further and the link is not followed.
(function () {
  "use strict";

  document.addEventListener(
    "click",
    function (event) {
      var copy = event.target.closest("[data-card-copy]");
      if (!copy) return;
      event.preventDefault();
      event.stopPropagation();
      if (navigator.clipboard) {
        navigator.clipboard.writeText(copy.dataset.cardCopy).catch(function () {});
      }
    },
    true
  );

  document.addEventListener("click", function (event) {
    var open = event.target.closest("[data-dialog-open]");
    if (open) {
      var dialog = document.getElementById(open.dataset.dialogOpen);
      if (dialog && !dialog.open) dialog.showModal();
      return;
    }
    var close = event.target.closest("[data-dialog-close]");
    if (close) {
      var parent = close.closest("dialog");
      if (parent) parent.close();
    }
  });
})();
