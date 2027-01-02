const glyphs = {
  person: '<circle cx="12" cy="5" r="3"/><path d="M5 22v-6a7 7 0 0 1 14 0v6M9 22v-5m6 5v-5"/>',
  heart: '<path d="M12 21 3 12C-2 5 7 0 12 7c5-7 14-2 9 5Z"/>',
  compare: '<path d="M12 2v20M8 5H3v14h5m8 0h5V5h-5"/>',
  studio: '<path d="M12 2 2 8l10 6 10-6zM2 12l10 6 10-6M2 16l10 6 10-6"/>',
  rotor:
    '<path d="M4 5h14m-7 0v5M2 9l2 5h4m1-4h6a6 6 0 0 1 6 6H10a3 3 0 0 1-1-6Zm3 6v3m5-3v3m-8 0h12"/>',
  drone:
    '<path d="M8 8l8 8m0-8-8 8"/><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="18" cy="18" r="3"/>',
  sub: '<rect x="4" y="10" width="18" height="8" rx="4"/><path d="M2 11v6m0-3h2m5-4V7h5v3m-2-3V4h3m-4 10h1m4 0h1"/>',
  radar:
    '<circle cx="12" cy="12" r="9"/><path d="M12 12 20 4m-3 8a5 5 0 1 1-5-5"/>',
  crane:
    '<path d="M4 21h8M6 21V7l4-4v18M3 7h18v3H3zM18 10v5a2 2 0 1 1-2 2M10 3l11 4"/>',
  rail: '<rect x="5" y="3" width="14" height="15" rx="3"/><path d="M5 11h14m-7-8v8m-4 4h1m6 0h1M8 18l-3 4m11-4 3 4"/>',
  medical:
    '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M9 5V2h6v3m-3 5v6m-3-3h6"/>',
  hangar: '<path d="M2 20V9q10-12 20 0v11H2Zm4 0V10h12v10m-12-6h12"/>',
  panel: '<rect x="2" y="4" width="20" height="16" rx="3"/><path d="M9 4v16"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  pause: '<path d="M9 6v12m6-12v12"/>',
  play: '<path d="m7 5 11 7-11 7Z"/>',
  expand: '<path d="M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5"/>',
  plus: '<path d="M5 12h14m-7-7v14"/>',
  minus: '<path d="M5 12h14"/>',
  chevron: '<path d="m9 6 6 6-6 6"/>',

  search: '<circle cx="11" cy="11" r="7"/><path d="m16 16 4 4"/>',
  github:
    '<path d="M9 19c-4.3 1.3-4.3-2.2-6-2.6M15 22v-3.3c0-1 .1-1.6-.5-2.3 3.2-.4 6.5-1.5 6.5-7.1 0-1.6-.6-2.8-1.5-3.9.2-.4.7-1.9-.2-3.8 0 0-1.2-.4-4 1.5a14.6 14.6 0 0 0-7.2 0c-2.8-1.9-4-1.5-4-1.5-.9 1.9-.4 3.4-.2 3.8A5.7 5.7 0 0 0 2.4 9.3c0 5.6 3.3 6.7 6.5 7.1-.6.7-.7 1.5-.7 2.3V22"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>',
  moon: '<path d="M20.9 13.3A9 9 0 0 1 10.7 3.1a9 9 0 1 0 10.2 10.2Z"/>',
  monitor:
    '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M12 17v4M8 21h8"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  layers:
    '<path d="m12 3 10 5-10 5L2 8l10-5Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
  home: '<path d="m3 10 9-7 9 7v10H3zM9 20v-6h6v6"/>',
  terminal:
    '<rect x="2.5" y="4" width="19" height="16" rx="3"/><path d="m6 9 4 3-4 3m7 0h5"/>',
  code: '<path d="m7 6-5 6 5 6m10-12 5 6-5 6M14 4l-4 16"/>',
  history: '<path d="M3 11a9 9 0 1 1 2.6 6.5M3 4v7h7m2-4v5l3 2"/>',
  download: '<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
  box: '<path d="m12 3 9 5v8l-9 5-9-5V8l9-5Zm-9 5 9 5 9-5M12 13v8"/>',
  arrow: '<path d="M4 12h15m-6-6 6 6-6 6"/>',
  book: '<path d="M12 5c-3-2-6-2-10-1v15c4-1 7-1 10 1 3-2 6-2 10-1V4c-4-1-7-1-10 1v15"/>',
  eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
  check: '<path d="m5 12 4 4 10-10"/>',
  sort: '<path d="M7 4v16m-4-4 4 4 4-4M14 5h7m-7 5h5m-5 5h3"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  list: '<path d="M4 6h2m4 0h10M4 12h2m4 0h10M4 18h2m4 0h10"/>',
  copy: '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
  plane: '<path d="M12 3v18m-7-5 7-5 7 5M3 10l9-6 9 6m-13 9 4-2 4 2"/>',
  ship: '<path d="M4 14h16l-3 6H7l-3-6Zm3 0V8h10v6m-5-6V3m-6 19h12"/>',
  shield:
    '<path d="m12 3 8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6l8-3Z"/><path d="M8 12h8"/>',
  car: '<path d="M3 13l2.5-6h13L21 13v6h-3v-2H6v2H3Zm0 0h18M7 14h2m6 0h2M6 10h12"/>',
  truck:
    '<path d="M2 5h12v12H2zM14 10h4l4 4v3h-8"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="19" r="2"/>',
  building:
    '<path d="M5 21V3h14v18M2 21h20M9 7h1m4 0h1m-6 4h1m4 0h1m-6 4h1m4 0h1M11 21v-3h2v3"/>',
  rocket:
    '<path d="M12 2c5 4 6 8 4 13H8c-2-5-1-9 4-13Zm-4 9-4 5 4-1m8-4 4 5-4-1m-6 3-1 3m5-3 1 3"/><circle cx="12" cy="9" r="1.5"/>',
};
export const icon = (name) =>
  `<svg viewBox="0 0 24 24" aria-hidden="true">${glyphs[name] || glyphs.box}</svg>`;
