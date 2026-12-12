// The record's Metadata viewer: opened from the header's Metadata button and the address's
// #metadata-<format> fragment (#cite opens it on the citation). It fetches the format
// from the address that serves it, so what it shows is what a program gets.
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

    var failed = dialog.querySelector("template[data-rf-failed]");

    function setState(state) {
      view.dataset.rfState = state;
      if (state !== "error") {
        var stale = view.querySelector(".rf-view__error");
        if (stale) stale.remove();
      }
    }

    // The failed-load note is cloned from the template when a load fails, so the page holds
    // no alert until then.
    function showFailure(status) {
      var note = failed.content.cloneNode(true);
      var text = failed.dataset.failed;
      if (status === 429) text = failed.dataset.busy;
      else if (status === 404 || status === 403) text = failed.dataset.unavailable;
      note.querySelector("[data-rf-error]").textContent = text;
      note.querySelector("[data-rf-retry]").addEventListener("click", function () {
        if (current) { delete cache[current.key]; show(current.key); }
      });
      view.insertBefore(note, view.querySelector(".rf-code"));
      setState("error");
    }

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
        tab.classList.toggle("tab-active", on);
        tab.tabIndex = on ? 0 : -1;
        if (on && opts && opts.focus) tab.focus();
        if (on) tab.scrollIntoView({ block: "nearest", inline: "nearest" });
      });
      dialog.querySelector("[data-rf-summary]").textContent = format.summary;
      var note = dialog.querySelector("[data-rf-note]");
      if (note) note.hidden = format.family !== "citation";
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
        dialog.querySelector(".rf-code").dataset.rfLang = format.language;
        code.innerHTML = highlight(text, format.language);
        dialog.querySelector(".rf-code").scrollTop = 0;
        setState("ready");
      }, function (error) {
        if (current !== format) return;
        showFailure(error.status);
      });
    }

    function lastUsed() {
      try { return localStorage.getItem("fairdm.recordFormat"); } catch (e) { return null; }
    }

    function open(key) {
      if (!byKey[key]) key = byKey[lastUsed()] ? lastUsed() : formats[0].key;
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

    // The opener is a link to a format's address: a plain click opens the viewer, a click with
    // a modifier (new tab, save) goes to the address as a link does.
    document.addEventListener("click", function (event) {
      var opener = event.target.closest("[data-rf-open]");
      if (!opener) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      open(opener.dataset.rfOpen);
    });

    dialog.querySelector("[data-rf-copy]").addEventListener("click", function () {
      var text = current && cache[current.key];
      if (text === undefined) return;
      navigator.clipboard.writeText(text).then(function () {
        var status = dialog.querySelector(".ov-copied");
        if (status) { status.hidden = false; setTimeout(function () { status.hidden = true; }, 1600); }
      }, function () {
        showFailure();
      });
    });

    dialog.addEventListener("close", function () {
      if (location.hash.indexOf("#metadata") === 0 || location.hash === "#cite") {
        history.replaceState(null, "", location.pathname + location.search);
      }
    });

    function fromHash() {
      if (location.hash === "#cite" && byKey.text) {
        if (!dialog.open) dialog.showModal();
        show("text");
        return;
      }
      var match = /^#metadata(?:-([\w-]+))?$/.exec(location.hash);
      if (!match || (match[1] && !byKey[match[1]])) return;
      if (!dialog.open) dialog.showModal();
      var key = match[1] || (byKey[lastUsed()] ? lastUsed() : formats[0].key);
      show(key, { keepHash: !!match[1] });
    }
    window.addEventListener("hashchange", fromHash);
    fromHash();
  });
})();
