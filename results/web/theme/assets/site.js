(() => {
  const root = document.documentElement;
  document.querySelector(".theme-toggle").addEventListener("click", () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    if (next === "dark") root.dataset.theme = "dark"; else delete root.dataset.theme;
    try { localStorage.setItem("aoc-theme", next); } catch (e) {}
  });

  const table = document.querySelector("table.data");
  if (!table) return;
  const body = table.tBodies[0], rows = [...body.rows];
  const input = document.querySelector(".filter"), count = document.querySelector(".count");
  for (const r of rows) r.dataset.q = [...r.cells].map(c => c.textContent).join(" ").toLowerCase();

  const apply = () => {
    const terms = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const r of rows) {
      r.hidden = !terms.every(t => r.dataset.q.includes(t));
      shown += !r.hidden;
    }
    count.textContent = `${shown} of ${rows.length} rows`;
  };
  input.addEventListener("input", apply);
  apply();

  table.tHead.addEventListener("click", e => {
    const th = e.target.closest("th");
    if (!th) return;
    const i = th.cellIndex, num = th.classList.contains("num");
    const dir = th.getAttribute("aria-sort") === "ascending" ? -1 : 1;
    for (const h of th.parentNode.cells) h.removeAttribute("aria-sort");
    th.setAttribute("aria-sort", dir === 1 ? "ascending" : "descending");
    const key = r => num ? parseFloat(r.cells[i].textContent) : r.cells[i].textContent;
    rows.sort((a, b) => {
      const x = key(a), y = key(b);
      if (x !== x) return y !== y ? 0 : 1;
      if (y !== y) return -1;
      return (x < y ? -1 : x > y ? 1 : 0) * dir;
    });
    body.append(...rows);
  });
})();
