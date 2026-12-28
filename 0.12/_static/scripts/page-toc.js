/* On this page: the heading being read is marked as the reader scrolls. */
(function () {
  "use strict";

  const links = Array.from(document.querySelectorAll(".daisy-secondary .daisy-toc-link"));
  const copies = Array.from(document.querySelectorAll(".daisy-toc-mobile .daisy-toc-link"));

  /* Following a heading in the disclosure closes it. */
  copies.forEach((link) => {
    link.addEventListener("click", () => {
      link.closest("details").open = false;
    });
  });

  if (!links.length) return;

  const headings = [];
  links.forEach((link) => {
    const id = decodeURIComponent((link.getAttribute("href") || "").replace(/^#/, ""));
    const heading = id && document.getElementById(id);
    if (heading) headings.push({ heading, href: link.getAttribute("href") });
  });
  if (!headings.length) return;

  const marked = links.concat(copies);
  const root = document.documentElement;
  /* A heading counts as being read once it reaches the line a jump to it stops at.
     That line is the page's scroll padding plus the heading's own scroll margin,
     read from the styles in use, so a site that changes either stays in step. */
  const SLACK = 12;
  const landing = (heading) =>
    (parseFloat(getComputedStyle(root).scrollPaddingTop) || 0) +
    (parseFloat(getComputedStyle(heading).scrollMarginTop) || 0);
  headings.forEach((entry) => {
    entry.line = landing(entry.heading) + SLACK;
  });

  const show = (current) => {
    marked.forEach((link) => link.removeAttribute("aria-current"));
    document.querySelectorAll(".daisy-toc-on-path").forEach((item) => item.classList.remove("daisy-toc-on-path"));
    if (!current) return;
    marked
      .filter((link) => link.getAttribute("href") === current.href)
      .forEach((link) => {
        link.setAttribute("aria-current", "location");
        for (let item = link.closest("li"); item; item = item.parentElement && item.parentElement.closest("li")) {
          item.classList.add("daisy-toc-on-path");
        }
      });
  };

  /* A followed link marks its own heading, even one too near the foot of the page to
     reach the line, until the reader scrolls on their own. */
  let chosen = null;
  let chosenAt = 0;

  const mark = () => {
    if (chosen) {
      if (Math.abs(window.scrollY - chosenAt) < 2 || performance.now() < chosen.until) {
        chosenAt = window.scrollY;
        show(chosen.entry);
        return;
      }
      chosen = null;
    }
    let current = null;
    headings.forEach((entry) => {
      if (entry.heading.getBoundingClientRect().top < entry.line) current = entry;
    });
    /* At the foot of the page the last heading is the one being read, even if it never reached the top. */
    if (window.innerHeight + window.scrollY >= root.scrollHeight - 4) {
      current = headings[headings.length - 1];
    }
    show(current);
  };

  marked.forEach((link) => {
    link.addEventListener("click", () => {
      const entry = headings.find((h) => h.href === link.getAttribute("href"));
      if (!entry) return;
      /* The jump itself scrolls; give it a moment before the reader's own scrolling takes over. */
      chosen = { entry, until: performance.now() + 600 };
      chosenAt = window.scrollY;
      show(entry);
    });
  });

  window.addEventListener("scroll", () => window.requestAnimationFrame(mark), { passive: true });
  /* The page settles its height once styles and fonts load, which can bring its foot into view. */
  window.addEventListener("load", mark);
  window.addEventListener("resize", mark);
  mark();
})();
