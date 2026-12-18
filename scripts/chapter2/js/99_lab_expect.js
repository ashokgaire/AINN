/* What to expect in the labs: the icons of the four closing slides, and the map with its highlight buttons.
   The texts and the minutes come from lab_expect.py. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;

  const robot = (x, y, r, colour, turn = 0) => `<g transform="translate(${x} ${y}) rotate(${turn})">${U.robotSprite(r, colour)}</g>`;
  const floor = `<rect x="2" y="2" width="92" height="68" rx="10" fill="#f2ecdf"/><path d="M33 2V70M64 2V70M2 36H94" stroke="#e2d9c4" stroke-width="1.5"/>`;
  const box = (x, y, s = 20) => `<rect x="${x}" y="${y + 4}" width="${s}" height="${s - 4}" rx="3" fill="#56657f"/><rect x="${x}" y="${y}" width="${s}" height="${s - 7}" rx="3" fill="#8b9ab0"/>`;
  const flag = (x, y) => `<path d="M${x} ${y}V${y - 22}" stroke="#33415f" stroke-width="2.5" stroke-linecap="round"/><path d="M${x} ${y - 22}l15 5-15 6z" fill="#1d8a5b"/>`;

  const ICONS = {
    lab1: c => `${floor}<path d="M34 36L64 17V55Z" fill="${c}" opacity=".25"/>${box(66, 25, 22)}${robot(27, 36, 11, c)}`,
    lab2: c => `${floor}<path d="M48 16V58M34 60H62" stroke="#33415f" stroke-width="3.5" stroke-linecap="round"/><path d="M20 28L76 18" stroke="#33415f" stroke-width="3" stroke-linecap="round"/>
      <path d="M10 43h20a10 9 0 0 1-20 0zM66 33h20a10 9 0 0 1-20 0z" fill="${c}"/><path d="M20 28l-9 15M20 28l9 15M76 18l-9 15M76 18l9 15" stroke="#7f8ea6" stroke-width="1.5"/><circle cx="20" cy="38" r="5.5" fill="#f4c542" stroke="#b27a17"/><path d="M70 32q6-9 12 0z" fill="#4b9fc9"/>`,
    lab3: c => `${floor}${["#e4572e", "#0f9d76", "#2f7fd6", "#8e5bd8", "#d19412"].map((colour, i) => `<path d="M22 ${12 + i * 12}H${[46, 62, 80, 74, 56][i]}" stroke="${colour}" stroke-width="2.5" stroke-dasharray="3 3"/>${robot([46, 62, 80, 74, 56][i], 12 + i * 12, 4.6, colour)}`).join("")}<path d="M16 8V64" stroke="${c}" stroke-width="3" stroke-linecap="round"/>`,
    lab4: c => `${floor}<path d="M14 10V60H86" fill="none" stroke="#33415f" stroke-width="2.5" stroke-linecap="round"/><path d="M18 55L26 57L33 48L40 50L48 33L57 29L66 21" fill="none" stroke="${c}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>${robot(74, 18, 8, c, -20)}`,
    lab5: c => `${floor}${robot(36, 40, 14, c)}<g transform="translate(66 30) rotate(40)"><path d="M-4 -2V28a4 4 0 0 0 8 0V-2a10 10 0 0 0 4-16v10h-5l-3-3-3 3h-5v-10a10 10 0 0 0 4 16z" fill="#33415f"/></g>`,
    vacuum: c => `${floor}<g fill="#7d5c39"><circle cx="70" cy="18" r="2.4"/><circle cx="78" cy="24" r="1.8"/><circle cx="72" cy="28" r="2"/><circle cx="80" cy="52" r="2.4"/><circle cx="72" cy="56" r="1.8"/></g><path d="M16 54H44V36" fill="none" stroke="${c}" stroke-width="3" stroke-dasharray="4 4"/><circle cx="44" cy="30" r="16" fill="#27365a"/><circle cx="44" cy="30" r="12.5" fill="${c}"/><circle cx="44" cy="30" r="4" fill="#eaf7ff"/>`,
    waiters: c => `${floor}<path d="M7 18h22v16H17l-6 6v-6H7z" fill="#e4572e"/><path d="M12 24h12M12 28h8" stroke="#fff" stroke-width="2"/><path d="M37 18h22v16H47l-6 6v-6h-4z" fill="${c}"/><path d="M42 24h12M42 28h12" stroke="#fff" stroke-width="2"/>${robot(77, 27, 9, "#d19412")}
      <path d="M20 56h56" stroke="#33415f" stroke-width="3" stroke-linecap="round"/><path d="M28 54a20 13 0 0 1 40 0z" fill="#8b9ab0"/><circle cx="48" cy="40" r="2.4" fill="#33415f"/>`,
    rooms: c => `<rect x="4" y="10" width="88" height="54" rx="6" fill="#f2ecdf" stroke="#56657f" stroke-width="4"/><path d="M48 10V28M48 48V64" stroke="#56657f" stroke-width="4"/><text x="14" y="28" font-size="13" font-weight="800" fill="${c}">A</text><text x="76" y="28" font-size="13" font-weight="800" fill="${c}">B</text>${robot(28, 42, 9, c)}<g fill="#7d5c39"><circle cx="70" cy="46" r="2.4"/><circle cx="77" cy="51" r="2"/><circle cx="66" cy="53" r="1.8"/></g>`,
    files: c => [[12, 16, "#c5d0dc"], [24, 11, "#dfe6ee"], [36, 6, "#fff"]].map(([x, y, fill]) => `<path d="M${x} ${y}h28l10 10v38a3 3 0 0 1-3 3h-35a3 3 0 0 1-3-3V${y + 3}z" fill="${fill}" stroke="${c}" stroke-width="2"/>`).join("") + `<path d="M42 24h20M42 32h24M42 40h15" stroke="${c}" stroke-width="2.5" stroke-linecap="round"/><circle cx="76" cy="54" r="12" fill="#11845f"/><path d="M70 54l4.5 4.5 7.500-8.500" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`,
    graph: c => `${floor}<path d="M18 54L36 22L62 30L78 54M18 54L50 58L78 54M36 22L50 58" fill="none" stroke="#8b9ab0" stroke-width="2.5"/><path d="M18 54L36 22L62 30L78 54" fill="none" stroke="${c}" stroke-width="4" stroke-linejoin="round"/>${[[18, 54], [36, 22], [62, 30], [50, 58]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="5.500" fill="#fff" stroke="${c}" stroke-width="3"/>`).join("")}${flag(78, 54)}`,
  };

  const goTo = target => {
    const lab = /^lab(\d)$/.exec(target);
    if (lab) Ch2._labCard = {open: Number(lab[1]) - 1, quiz: false};
    const start = {advanced: "What to expect • Advanced", home: "What to expect • Take-home"}[target] || "Laboratory • The five labs";
    const index = slides.findIndex(s => s.title.startsWith(start));
    if (index >= 0) showSlide(index);
  };

  Ch2["lab-expect"] = function (root) {
    root.querySelectorAll("[data-icon]").forEach(svg => { svg.innerHTML = ICONS[svg.dataset.icon](svg.dataset.colour); });
    root.addEventListener("click", e => {
      const stop = e.target.closest("[data-go]");
      const show = e.target.closest("[data-show]");
      if (stop) goTo(stop.dataset.go);
      if (!show) return;
      root.querySelectorAll("[data-show]").forEach(b => { b.classList.toggle("selected", b === show); b.setAttribute("aria-pressed", b === show); });
      root.querySelectorAll("[data-tier]").forEach(part => part.classList.toggle("lx-dim", Boolean(show.dataset.show) && part.dataset.tier !== show.dataset.show));
    });
    root.addEventListener("keydown", e => {
      const stop = e.target.closest("[data-go]");
      if (!stop || (e.key !== "Enter" && e.key !== " ")) return;
      e.preventDefault();
      goTo(stop.dataset.go);
    });
  };
})();
