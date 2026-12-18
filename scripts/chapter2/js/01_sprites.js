/* Painted pieces for the simulation worlds: floors, walls, puddles, robots and restaurant stations.
   The simulations only set cell classes (wall, dirt, hazard, hidden, unknown). Each grid cell carries
   all of its pieces, and the stylesheet shows the one that matches the class. So the world is painted
   here once and no simulation logic depends on it. */
(function () {
  "use strict";
  const U = window.Ch2Sims.util;
  const noise = n => {
    const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
    return v - Math.floor(v);
  };
  const f = v => Math.round(v * 10) / 10;

  U.floorSprite = (x, y, s) => `<rect x="${x * s}" y="${y * s}" width="${s}" height="${s}" fill="${(x + y) % 2 ? "#ebe4d4" : "#f2ecdf"}"/>`;

  const piece = {
    wall: s => `
      <rect x="4" y="5" width="${s - 2}" height="${s - 3}" rx="4" fill="#1c2b4b" opacity=".16"/>
      <rect class="p-front" x="1" y="${s - 20}" width="${s - 2}" height="19" rx="4" fill="#56657f"/>
      <rect class="p-top" x="1" y="-5" width="${s - 2}" height="${s - 9}" rx="4" fill="#8b9ab0"/>
      <path class="p-joint" d="M${f(s * 0.34)} ${s - 13}v11M${f(s * 0.68)} ${s - 13}v11" stroke="#44526b" stroke-width="1.5"/>
      <path class="p-joint" d="M5 -1.5H${s - 6}" stroke="#b4c0d0" stroke-width="2" stroke-linecap="round"/>`,
    glass: s => `
      <rect x="4" y="1" width="${s - 8}" height="${s - 5}" rx="3" fill="#a9def0" opacity=".5"/>
      <path d="M${f(s * 0.24)} ${f(s * 0.62)}L${f(s * 0.56)} ${f(s * 0.16)}M${f(s * 0.42)} ${f(s * 0.74)}L${f(s * 0.76)} ${f(s * 0.26)}" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
      <rect x="4" y="1" width="${s - 8}" height="${s - 5}" rx="3" fill="none" stroke="#c0412b" stroke-width="2" stroke-dasharray="5 4"/>`,
    dirt: (s, seed) => Array.from({length: 16}, (_, i) => {
      const a = noise(seed + i * 3) * 6.28;
      const d = Math.sqrt(noise(seed + i * 7 + 1)) * s * 0.32;
      return `<circle class="p-speck" cx="${f(s / 2 + Math.cos(a) * d)}" cy="${f(s / 2 + Math.sin(a) * d * 0.8)}" r="${f(1.6 + noise(seed + i * 11) * 2.4)}" fill="${["#5b4129", "#7d5c39", "#96724a"][i % 3]}"/>`;
    }).join(""),
    water: s => `
      <ellipse cx="${f(s * 0.46)}" cy="${f(s * 0.52)}" rx="${f(s * 0.38)}" ry="${f(s * 0.27)}" fill="#4b9fc9"/>
      <ellipse cx="${f(s * 0.64)}" cy="${f(s * 0.62)}" rx="${f(s * 0.27)}" ry="${f(s * 0.2)}" fill="#4b9fc9"/>
      <ellipse cx="${f(s * 0.36)}" cy="${f(s * 0.43)}" rx="${f(s * 0.15)}" ry="${f(s * 0.06)}" fill="#c6e8f6"/>
      <ellipse cx="${f(s * 0.66)}" cy="${f(s * 0.6)}" rx="${f(s * 0.09)}" ry="${f(s * 0.035)}" fill="#c6e8f6"/>`,
    unknown: s => `<path d="M0 ${s / 2}L${s / 2} 0M0 ${s}L${s} 0M${s / 2} ${s}L${s} ${s / 2}" stroke="#c3cedd" stroke-width="1.3"/>`,
  };
  U.cellPieces = (x, y, s) => Object.entries(piece).map(([name, draw]) => `<g class="p-${name}">${draw(s, x * 31 + y * 17)}</g>`).join("");

  /* Marks that sit on the floor, centred on (0, 0). */
  const mark = {
    goal: `
      <ellipse cx="1" cy="14" rx="10" ry="3.5" fill="#1c2b4b" opacity=".2"/>
      <path d="M-7 14V-15" stroke="#33415f" stroke-width="3" stroke-linecap="round"/>
      <path d="M-6 -15L15 -9L-6 1Z" fill="#1d8a5b"/>
      <path d="M0 -12.5l1.4 2.8 3 .4-2.2 2.1.6 3L0 -5.6l-2.8 1.4.6-3-2.2-2.1 3-.4z" fill="#ffe08a"/>`,
    start: `
      <rect x="-14" y="-12" width="28" height="24" rx="6" fill="none" stroke="#7f8ea6" stroke-width="2" stroke-dasharray="5 4"/>
      <path d="M-7 3V-2L0 -8L7 -2V3Z" fill="#7f8ea6"/>`,
    coin: `
      <ellipse cx="0" cy="6.5" rx="9" ry="4" fill="#1c2b4b" opacity=".18"/>
      <circle cy="1" r="8.5" fill="#b27a17"/><circle cy="-1" r="8.5" fill="#f4c542"/>
      <circle cy="-1" r="5.6" fill="none" stroke="#d39a1f" stroke-width="1.6"/>`,
  };
  U.mark = (layer, name, cx, cy, cls = "") => {
    const g = U.svg("g", {class: `c2-mark ${cls}`, transform: `translate(${cx} ${cy})`}, layer);
    g.innerHTML = mark[name];
    return g;
  };

  /* A small wheeled robot seen from above. It faces right; the letter names it. */
  U.robotSprite = (r, color) => `
    <circle r="${r + 4}" class="c2-token-halo" fill="${color}"/>
    <rect x="${f(-r * 0.72)}" y="${f(-r * 1.18)}" width="${f(r * 1.44)}" height="${f(r * 0.5)}" rx="${f(r * 0.22)}" fill="#27365a"/>
    <rect x="${f(-r * 0.72)}" y="${f(r * 0.68)}" width="${f(r * 1.44)}" height="${f(r * 0.5)}" rx="${f(r * 0.22)}" fill="#27365a"/>
    <path d="M${f(-r)} ${f(-r * 0.6)}Q${f(-r)} ${f(-r * 0.95)} ${f(-r * 0.6)} ${f(-r * 0.95)}H${f(r * 0.5)}Q${f(r * 1.25)} ${f(-r * 0.8)} ${f(r * 1.25)} 0Q${f(r * 1.25)} ${f(r * 0.8)} ${f(r * 0.5)} ${f(r * 0.95)}H${f(-r * 0.6)}Q${f(-r)} ${f(r * 0.95)} ${f(-r)} ${f(r * 0.6)}Z" fill="${color}" class="c2-token-core"/>
    <path d="M${f(r * 0.72)} ${f(-r * 0.56)}Q${f(r * 1.06)} 0 ${f(r * 0.72)} ${f(r * 0.56)}" fill="none" stroke="#eaf7ff" stroke-width="${f(r * 0.26)}" stroke-linecap="round"/>`;

  /* Restaurant stations for Simulation 6, each about 60 by 48 and centred on (0, 0). */
  U.stations = {
    order: `<path d="M-30 6h60v15a3 3 0 0 1-3 3h-54a3 3 0 0 1-3-3z" fill="#a8784c"/><path d="M-32 2h64v6h-64z" fill="#c99867"/>
      <path d="M-18 -20h24a3 3 0 0 1 3 3v15a3 3 0 0 1-3 3h-24a3 3 0 0 1-3-3v-15a3 3 0 0 1 3-3z" fill="#27365a"/><path d="M-17 -16h22v13h-22z" fill="#bfe3ff"/><path d="M-13 -12h12M-13 -8h8" stroke="#566be0" stroke-width="2"/>
      <path d="M15 -14h12v18l-3-2-3 2-3-2-3 2z" fill="#fff"/><path d="M18 -9h6M18 -5h6" stroke="#8a97ab" stroke-width="1.5"/>`,
    kitchen: `<path d="M-30 0h60v21a3 3 0 0 1-3 3h-54a3 3 0 0 1-3-3z" fill="#76859c"/><path d="M-32 -4h64v6h-64z" fill="#a9b5c6"/>
      <path d="M-18 7h36v12h-36z" fill="#33415f"/><path d="M-12 16q3-8 6 0q3-8 6 0q3-8 6 0q3-8 6 0z" fill="#f08a24"/>
      <path d="M-22 -12h28q0 8-8 8h-12q-8 0-8-8z" fill="#27365a"/><path d="M6 -11h15" stroke="#27365a" stroke-width="3.5" stroke-linecap="round"/><path d="M-15 -13q3-5 0-9M-6 -13q3-5 0-9" stroke="#9aa8bc" stroke-width="2" fill="none" stroke-linecap="round"/>`,
    delivery: `<circle cx="-17" cy="17" r="8" fill="#27365a"/><circle cx="-17" cy="17" r="3.4" fill="#cfd8e4"/><circle cx="20" cy="17" r="8" fill="#27365a"/><circle cx="20" cy="17" r="3.4" fill="#cfd8e4"/>
      <path d="M-26 8q2-8 11-8h12l4 9h7l4-21h7l-1 5h-2l4 15h-8l-3 6h-24z" fill="#2f7fd6"/><path d="M13 -13h-6" stroke="#27365a" stroke-width="3" stroke-linecap="round"/>
      <path d="M-30 -21h22v19h-22z" fill="#e9b23a"/><path d="M-30 -14h22" stroke="#b7841b" stroke-width="2"/><path d="M-6 -3h9" stroke="#27365a" stroke-width="4" stroke-linecap="round"/>`,
    support: `<path d="M-30 9h60v12a3 3 0 0 1-3 3h-54a3 3 0 0 1-3-3z" fill="#a8784c"/><path d="M-32 5h64v6h-64z" fill="#c99867"/>
      <path d="M-22 -15h14a3 3 0 0 1 3 3v17h-20v-17a3 3 0 0 1 3-3z" fill="#27365a"/><path d="M-22 -11h14v12h-14z" fill="#d9c9f5"/>
      <path d="M4 -23h20a5 5 0 0 1 5 5v9a5 5 0 0 1-5 5h-13l-7 6v-7a5 5 0 0 1-5-4v-9a5 5 0 0 1 5-5z" fill="#8e5bd8"/><circle cx="7" cy="-13" r="2" fill="#fff"/><circle cx="14" cy="-13" r="2" fill="#fff"/><circle cx="21" cy="-13" r="2" fill="#fff"/>`,
    inventory: `<path d="M-30 -24v48M30 -24v48" stroke="#8a6239" stroke-width="4"/><path d="M-30 -5h60M-30 20h60" stroke="#b3895a" stroke-width="4"/>
      <path d="M-25 -20h13v13h-13z" fill="#c99867"/><path d="M-18.5 -20v13" stroke="#a8784c" stroke-width="2"/><path d="M-7 -18h9v11h-9z" fill="#0f9d76"/><path d="M-8 -20h11v3h-11z" fill="#0a7457"/><path d="M8 -18h9v11h-9z" fill="#e4572e"/><path d="M7 -20h11v3h-11z" fill="#b23d1b"/>
      <path d="M-24 18q-3-14 5-16h4q8 2 5 16z" fill="#e8dcc0"/><path d="M-5 18q-3-14 5-16h4q8 2 5 16z" fill="#d8c69d"/><path d="M15 6h10v12h-10z" fill="#c99867"/>`,
    coordinator: `<path d="M-36 -24h72v44h-72z" fill="#8a6239"/><path d="M-32 -20h64v36h-64z" fill="#f1e6cf"/>
      <path d="M-32 -15h64" stroke="#76859c" stroke-width="3"/><path d="M-27 -15h13v19h-13z" fill="#fff"/><path d="M-9 -15h13v23h-13z" fill="#fff"/><path d="M9 -15h13v16h-13z" fill="#fff"/>
      <path d="M-24 -9h7M-24 -5h7M-6 -9h7M-6 -5h7M-6 -1h7M12 -9h7M12 -5h5" stroke="#8a97ab" stroke-width="1.6"/><path d="M-27 -15h13v3h-13z" fill="#566be0"/><path d="M-9 -15h13v3h-13z" fill="#e4572e"/><path d="M9 -15h13v3h-13z" fill="#108d91"/>`,
    human: `<path d="M-19 14q0-19 19-19t19 19z" fill="#a96a12"/><path d="M-6 -5l6 8 6-8z" fill="#fff"/><path d="M0 0l3 5-3 8-3-8z" fill="#27365a"/>
      <circle cy="-14" r="10" fill="#c98f63"/><path d="M-10 -14q-1-12 10-12t10 12q-4-7-10-7t-10 7z" fill="#2b2320"/><path d="M-30 13h60v5h-60z" fill="#c99867"/><path d="M-27 18h54v5h-54z" fill="#a8784c"/>
      <path d="M22 4h8v9h-8zM24 -3h4v7h-4z" fill="#cb3347"/>`,
  };
  U.ticket = `<rect x="-8" y="-9.5" width="16" height="19" rx="2" fill="#fff"/><path d="M-4.5 -1.5h9M-4.5 2.5h9M-4.5 6h5" stroke="#8a97ab" stroke-width="1.5"/>`;

  /* ---------- the restaurant cast of the learning slides ---------- */
  U.bowlSprite = (x = 0, y = 0, k = 1) => `<g transform="translate(${x} ${y}) scale(${k})">${[[-9, -9], [9, -9], [0, -13]].map(([a, b]) => `<ellipse cx="${a}" cy="${b}" rx="8.5" ry="6.5" fill="#fdf3df" stroke="#d9c094" stroke-width="1.2"/>`).join("")}<path d="M-20 -7C-18 9 18 9 20 -7Z" fill="#c93a2b"/></g>`;
  /* The waiter robot of the restaurant extension lab. It stands on (0, 0) and is about 52 high, 80 with its tray. */
  U.waiterSprite = ({eye = "#58d5c9", tray = true} = {}) => `
    <ellipse cy="3" rx="25" ry="8" fill="#1c2b4b" opacity=".2"/><ellipse rx="19" ry="7.5" fill="#27365a"/>
    <path d="M-18 -3C-23 -34 -19 -52 0 -52C19 -52 23 -34 18 -3C10 4 -10 4 -18 -3Z" fill="#f1f5fb" stroke="#8b9bb4" stroke-width="1.4"/>
    <rect x="-14.5" y="-45" width="29" height="19" rx="8" fill="#131c30"/><g class="w-eyes" fill="${eye}"><rect x="-8" y="-41" width="5.5" height="9" rx="2.6"/><rect x="3" y="-41" width="5.5" height="9" rx="2.6"/></g>
    <path d="M0 -21L-8 -25V-17ZM0 -21L8 -25V-17Z" fill="#c93a2b"/>
    ${tray ? `<path d="M18 -27Q31 -33 27 -57" stroke="#8b9bb4" stroke-width="4.5" fill="none" stroke-linecap="round"/><ellipse cx="18" cy="-58" rx="26" ry="6" fill="#7f8fa8"/><ellipse cx="18" cy="-60" rx="26" ry="6" fill="#dfe6f0"/>${U.bowlSprite(18, -62, 0.78)}` : ""}`;
  /* A guest, seen from the front, standing on (0, 0), about 60 high. shirt overrides the colour. */
  U.guestSprite = (n, {shirt = null, chef = false} = {}) => {
    const cloth = shirt || ["#2f7f86", "#8a5aa8", "#b5533c", "#3d6fb4", "#5d8a3c", "#b3862b", "#7a5c48", "#a4476a"][n % 8];
    const hair = ["#2a1d18", "#3b2a20", "#1d1a22", "#6b4a33"][n % 4];
    const skin = ["#d9a077", "#c98b62", "#e0ad86"][n % 3];
    return `${n % 2 ? `<path d="M-14 -50C-20 -38 -20 -24 -17 -18L17 -18C20 -24 20 -38 14 -50Z" fill="${hair}"/>` : ""}
      <path class="g-shirt" d="M-23 0C-23 -30 23 -30 23 0Z" fill="${cloth}"/><path d="M-8 -22Q0 -13 8 -22L6 -34H-6Z" fill="${skin}"/><circle cy="-44" r="14.5" fill="${skin}"/>
      <path d="M-15 -45A15 15 0 0 1 15 -45Q6 -53 -15 -45Z" fill="${hair}"/><circle cx="-5" cy="-43" r="1.8" fill="#2a1d18"/><circle cx="5" cy="-43" r="1.8" fill="#2a1d18"/><path d="M-5 -37q5 4 10 0" stroke="#2a1d18" stroke-width="1.7" fill="none" stroke-linecap="round"/>
      ${chef ? `<path d="M-14 -53V-64A9 9 0 0 1 -6 -78A9 9 0 0 1 7 -78A9 9 0 0 1 14 -64V-53Q0 -57 -14 -53Z" fill="#fff" stroke="#c3cedd" stroke-width="1.3"/>` : ""}`;
  };
  /* Two dishes. k is the size; tone 0 is pale and 1 is brown. */
  const fried = tone => `rgb(${[[251, 240, 220], [176, 104, 46]].reduce((a, b) => a.map((v, i) => Math.round(v + (b[i] - v) * tone))).join(",")})`;
  U.momoSprite = (k = 1, tone = 0.1) => `<g transform="scale(${k})"><ellipse cy="9" rx="15" ry="3.5" fill="#1c2b4b" opacity=".16"/><path d="M-15 5C-16 -5 -8 -9 0 -13C8 -9 16 -5 15 5C11 11 -11 11 -15 5Z" fill="${fried(tone)}" stroke="${fried(Math.min(1, tone + 0.35))}" stroke-width="1.4"/><path d="M0 -13C-3 -8 -7 -4 -9 1M0 -13C-1 -8 -2 -3 -2 1M0 -13C2 -8 4 -3 5 1M0 -13C4 -9 9 -5 11 0" fill="none" stroke="${fried(Math.min(1, tone + 0.35))}" stroke-width="1.5" stroke-linecap="round"/></g>`;
  U.selRotiSprite = (k = 1, tone = 0.8) => `<g transform="scale(${k})"><ellipse cy="11" rx="15" ry="3.5" fill="#1c2b4b" opacity=".16"/><ellipse cy="0" rx="11.5" ry="9" fill="none" stroke="${fried(Math.min(1, tone + 0.2))}" stroke-width="8"/><ellipse cy="-0.6" rx="11.5" ry="9" fill="none" stroke="${fried(tone)}" stroke-width="5.6"/><path d="M-11 -4Q-7 -9 0 -9.4" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.8" stroke-linecap="round"/></g>`;
})();
