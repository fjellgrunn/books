(() => {
  const root = document.documentElement;
  const meter = document.querySelector(".meter");
  const contents = document.getElementById("contents");
  const sections = Array.from(document.querySelectorAll("article section"));
  const links = Array.from(contents.querySelectorAll("li a"));
  const region = document.getElementById("notice");
  let active = -1;
  let queued = false;
  let reset;
  function measure() {
    queued = false;
    const total = Math.max(root.scrollHeight - innerHeight, 1);
    meter.style.transform =
      "scaleX(" + Math.min(1, Math.max(scrollY / total, 0)) + ")";
    const position = Math.max(70, innerHeight * 0.28);
    let selected = -1;
    for (let i = 0; i < sections.length; i++) {
      if (sections[i].getBoundingClientRect().top <= position) selected = i;
    }
    if (scrollY >= total - 2) selected = sections.length - 1;
    if (selected === active) return;
    links[active]?.removeAttribute("aria-current");
    active = selected;
    const target = links[active];
    if (!target) return;
    target.setAttribute("aria-current", "location");
    if (
      getComputedStyle(contents).position === "sticky" &&
      !contents.contains(document.activeElement)
    ) {
      const list = contents.getBoundingClientRect();
      const item = target.getBoundingClientRect();
      if (item.top < list.top || item.bottom > list.bottom)
        contents.scrollTop += item.top - list.top - list.height / 2;
    }
  }
  function queue() {
    if (!queued) requestAnimationFrame(measure);
    queued = true;
  }
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  window.addEventListener("load", queue);
  document.fonts.ready.then(queue);
  queue();
  document.querySelectorAll("figure.listing, [data-prompt]").forEach((figure) => {
    const prompt = figure.hasAttribute("data-prompt");
    const code = figure.querySelector(prompt ? "p" : "code");
    const heading = figure.closest("section").querySelector("h2").textContent;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = prompt ? "Copy prompt" : "Copy";
    btn.setAttribute("aria-label", (prompt ? "Copy prompt from " : "Copy code from ") + heading);
    figure.querySelector(prompt ? "strong" : "figcaption").append(btn);
    btn.addEventListener("click", async () => {
      clearTimeout(reset);
      try {
        await navigator.clipboard.writeText(code.textContent);
        region.textContent = "Copied to clipboard";
      } catch {
        const selection = window.getSelection();
        selection.removeAllRanges();
        const range = document.createRange();
        range.selectNodeContents(code);
        selection.addRange(range);
        region.textContent =
          (prompt ? "Prompt" : "Code") + " selected. Use the Copy command on your device.";
      }
      reset = window.setTimeout(() => {
        region.textContent = "";
      }, 3600);
    });
  });
})();
