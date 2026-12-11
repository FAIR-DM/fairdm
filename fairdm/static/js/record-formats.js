// The record's Metadata viewer: opened from the header's Metadata menu, the fact sheet's
// "For machines" links and the address's #metadata-<format> fragment. It fetches the format
// from the address that serves it, so what it shows is what a program gets. Prototype.
(function () {
  "use strict";

  var cache = {};

  function onReady(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  function escapeHtml(text) {
    return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  // Light highlighting: keys, strings, numbers and literals in JSON; tags, attributes and
  // values in XML; field names in BibTeX and RIS.
  function highlight(text, language) {
    var safe = escapeHtml(text);
    if (language === "json") {
      return safe.replace(
        /("(?:\\.|[^"\\])*")(\s*:)?|\b(true|false|null)\b|(-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b)/g,
        function (match, string, colon, literal, number) {
          if (string) {
            return colon
              ? '<span class="rf-k">' + string + "</span>" + colon
              : '<span class="rf-s">' + string + "</span>";
          }
          if (literal) return '<span class="rf-l">' + literal + "</span>";
          return '<span class="rf-n">' + number + "</span>";
        }
      );
    }
    if (language === "xml") {
      return safe.replace(/(&lt;\/?)([\w:.-]+)((?:\s+[\w:.-]+="[^"]*")*)(\s*\/?&gt;)/g, function (m, open, tag, attrs, close) {
        attrs = attrs.replace(/([\w:.-]+)=("[^"]*")/g, '<span class="rf-a">$1</span>=<span class="rf-s">$2</span>');
        return '<span class="rf-t">' + open + tag + "</span>" + attrs + '<span class="rf-t">' + close + "</span>";
      });
    }
    return safe
      .replace(/^(\s*)([a-z]+)(\s*=)/gim, '$1<span class="rf-k">$2</span>$3')
      .replace(/^([A-Z][A-Z0-9])(  - )/gm, '<span class="rf-k">$1</span>$2')
      .replace(/^(@\w+)/gm, '<span class="rf-t">$1</span>');
  }

  onReady(function () {
    var dialog = document.querySelector("[data-rf-dialog]");
    var source = document.getElementById("rf-formats");
    if (!dialog || !source) return;
    var formats = JSON.parse(source.textContent);
    var byKey = {};
    formats.forEach(function (f) { byKey[f.key] = f; });

    var tabs = Array.prototype.slice.call(dialog.querySelectorAll("[data-rf-tab]"));
    var view = dialog.querySelector(".rf-view");
    var code = dialog.querySelector("[data-rf-code]");
    var current = null;

    function setState(state) { view.dataset.rfState = state; }

    function load(format) {
      if (cache[format.key] !== undefined) return Promise.resolve(cache[format.key]);
      return fetch(format.url, {
        credentials: "same-origin",
        headers: { Accept: format.media_type + ", */*;q=0.1" },
      }).then(function (response) {
        if (!response.ok) {
          var error = new Error(String(response.status));
          error.status = response.status;
          throw error;
        }
        return response.text();
      }).then(function (text) {
        if (format.language === "json") {
          try { text = JSON.stringify(JSON.parse(text), null, 2); } catch (e) { /* show as served */ }
        }
        cache[format.key] = text;
        return text;
      });
    }

    function show(key, opts) {
      var format = byKey[key] || formats[0];
      current = format;
      tabs.forEach(function (tab) {
        var on = tab.dataset.rfTab === format.key;
        tab.setAttribute("aria-selected", on ? "true" : "false");
        tab.tabIndex = on ? 0 : -1;
        if (on && opts && opts.focus) tab.focus();
        if (on) tab.scrollIntoView({ block: "nearest", inline: "nearest" });
      });
      dialog.querySelector("[data-rf-summary]").textContent = format.summary;
      var spec = dialog.querySelector("[data-rf-spec]");
      spec.hidden = !format.spec_url;
      if (format.spec_url) spec.href = format.spec_url;
      dialog.querySelector("[data-rf-address]").textContent = format.absolute_url;
      dialog.querySelector("[data-rf-type]").textContent = format.media_type;
      var raw = dialog.querySelector("[data-rf-raw]");
      raw.href = format.url;
      var download = dialog.querySelector("[data-rf-download]");
      download.href = format.download_url || format.url;
      download.setAttribute("download", format.filename);
      try { localStorage.setItem("fairdm.recordFormat", format.key); } catch (e) { /* private mode */ }
      if (!opts || !opts.keepHash) history.replaceState(null, "", "#metadata-" + format.key);

      setState("loading");
      code.textContent = "";
      load(format).then(function (text) {
        if (current !== format) return;
        code.className = "rf-lang-" + format.language;
        code.innerHTML = highlight(text, format.language);
        dialog.querySelector(".rf-code").scrollTop = 0;
        setState("ready");
      }, function (error) {
        if (current !== format) return;
        var message = dialog.querySelector("[data-rf-error]");
        message.textContent = error.status === 429
          ? message.dataset.busy || "Too many requests just now. Try again in a minute."
          : (error.status === 404 || error.status === 403)
            ? "This format is not available to you."
            : "This format could not be loaded.";
        setState("error");
      });
    }

    function open(key) {
      if (!dialog.open) dialog.showModal();
      show(key);
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { show(tab.dataset.rfTab); });
      tab.addEventListener("keydown", function (event) {
        var next = null;
        if (event.key === "ArrowRight") next = tabs[(i + 1) % tabs.length];
        if (event.key === "ArrowLeft") next = tabs[(i - 1 + tabs.length) % tabs.length];
        if (event.key === "Home") next = tabs[0];
        if (event.key === "End") next = tabs[tabs.length - 1];
        if (next) { event.preventDefault(); show(next.dataset.rfTab, { focus: true }); }
      });
    });

    // Every opener is a link to the format's address: a plain click opens the viewer, a click
    // with a modifier (new tab, save) goes to the address as a link does.
    document.addEventListener("click", function (event) {
      var opener = event.target.closest("[data-rf-open]");
      if (!opener) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      var dropdown = opener.closest(".dropdown");
      if (dropdown) {
        var panel = dropdown.querySelector("[popover]");
        if (panel && panel.hidePopover) { try { panel.hidePopover(); } catch (e) { /* closed */ } }
        if (document.activeElement) document.activeElement.blur();
        var details = opener.closest("details");
        if (details) details.open = false;
      }
      open(opener.dataset.rfOpen);
    });

    // On a phone the Metadata button opens the viewer straight away: its switch already lists
    // every format with what each is for, and a menu that tall would sit under the bottom bar.
    var narrow = window.matchMedia("(max-width: 639px)");
    document.querySelectorAll(".rf-dropdown > button").forEach(function (trigger) {
      function intercept(event) {
        if (!narrow.matches) return;
        event.preventDefault();
        event.stopPropagation();
        if (event.type !== "click") return;
        trigger.blur();
        var key = null;
        try { key = localStorage.getItem("fairdm.recordFormat"); } catch (e) { key = null; }
        open(byKey[key] ? key : formats[0].key);
      }
      trigger.addEventListener("mousedown", intercept, true);
      trigger.addEventListener("pointerdown", intercept, true);
      trigger.addEventListener("click", intercept, true);
      trigger.setAttribute("aria-haspopup", "menu");
    });

    dialog.querySelector("[data-rf-retry]").addEventListener("click", function () {
      if (current) { delete cache[current.key]; show(current.key); }
    });

    dialog.querySelector("[data-rf-copy]").addEventListener("click", function () {
      var button = this;
      var text = cache[current && current.key] || "";
      navigator.clipboard.writeText(text).then(function () {
        var status = button.parentElement.querySelector(".ov-copied");
        if (status) { status.hidden = false; setTimeout(function () { status.hidden = true; }, 1600); }
      });
    });

    dialog.addEventListener("close", function () {
      if (location.hash.indexOf("#metadata-") === 0) {
        history.replaceState(null, "", location.pathname + location.search);
      }
    });

    function fromHash() {
      var match = /^#metadata(?:-([\w-]+))?$/.exec(location.hash);
      if (!match) return;
      var key = match[1];
      if (!key) { try { key = localStorage.getItem("fairdm.recordFormat"); } catch (e) { key = null; } }
      if (!dialog.open) dialog.showModal();
      show(byKey[key] ? key : formats[0].key, { keepHash: !!match[1] });
    }
    window.addEventListener("hashchange", fromHash);
    fromHash();
  });
})();
