/* The Quiet Screen's colours in each app (version 3), by night and at the blue hour (day): what each app hands
   QuietScreen.create as its look, and which night it shows (its world). Ingenium gives none and so has the module's own (DEF),
   the starlit night in violet and gold. Phaistos sets its own in its stylesheet (no purple anywhere, her rule), with the same
   names (--qsc-sky-hi and the others, and --qsc-world). Every look is a dark one: a quiet screen is dim (her words: "its also a
   bit too bright for a quite screen"); the words on it are light.
   The order of each list: bg, ink, keyInk, keyFace, keyFace2, keyEdge, keyShade, glow, skyHi, skyLo, haze, hill, water, light,
   lightRim, mist, star, auroraA, auroraB, city, wisp. */
var QSC_ORDER = ["bg", "ink", "keyInk", "keyFace", "keyFace2", "keyEdge", "keyShade", "glow", "skyHi", "skyLo", "haze", "hill", "water",
  "light", "lightRim", "mist", "star", "auroraA", "auroraB", "city", "wisp"];
function qscLook(a) { var o = {}; for (var i = 0; i < QSC_ORDER.length; i++) o[QSC_ORDER[i]] = a[i]; return o; }
var QSC_LOOKS = {
  /* Carpe Diem: the elven night in its navy and gold; at the blue hour, Vesta's blue over a warm horizon */
  carpe: {
    night: qscLook(["#081119", "#efe9dc", "#f2ecdf", "#1d2a36", "#141e28", "rgba(1,4,8,.76)", "rgba(1,4,8,.48)", "rgba(226,178,96,.20)", "#040a14", "#112438",
      "#1d4058", "#030911", "#02070d", "#fff0cf", "#dfa64e", "#183247", "#eef5ff", "#2f7f8f", "#3f6fb0", "#ffd27f", "#f3e7c4"]),
    day: qscLook(["#0f1d2c", "#f3eee2", "#f5f0e4", "#2b3d4f", "#1f2f3e", "rgba(2,6,12,.66)", "rgba(2,6,12,.40)", "rgba(230,182,100,.20)", "#0f2138", "#4a7394",
      "#d8b583", "#0f2032", "#0a1824", "#fff3da", "#e4ad58", "#3d6079", "#ffffff", "#3d8f9c", "#5a86c0", "#ffd88f", "#f8edcf"]) },
  /* The Forge: the elven night in deep teal and ember gold */
  forge: {
    night: qscLook(["#061016", "#ede6d6", "#efe8d8", "#16262f", "#0f1c23", "rgba(1,4,6,.78)", "rgba(1,4,6,.50)", "rgba(226,160,80,.20)", "#030b10", "#0d222b",
      "#1b3a40", "#020a0e", "#02070a", "#ffe9c2", "#e0954a", "#163038", "#f2ecdc", "#2f8a86", "#c88a46", "#ffc57a", "#ffe2b0"]),
    day: qscLook(["#0c1b22", "#f1ebdc", "#f3eddf", "#27393f", "#1b2b31", "rgba(2,6,8,.66)", "rgba(2,6,8,.40)", "rgba(230,168,90,.20)", "#0d222c", "#47707a",
      "#d9a873", "#0d1f26", "#08161c", "#fff0d2", "#e4a050", "#3a5d64", "#ffffff", "#3c9a94", "#d49a56", "#ffcf8a", "#ffe9c4"]) },
  /* Phaistos: the elven night in navy and pale gold (no purple anywhere); the same colours are in its stylesheet */
  phaistos: {
    night: qscLook(["#081321", "#eef3fa", "#f0f4fa", "#1b2e49", "#13233a", "rgba(2,6,14,.76)", "rgba(2,6,14,.48)", "rgba(226,205,147,.20)", "#050c18", "#132a46",
      "#284767", "#040a14", "#030812", "#fff6dc", "#d9bd7c", "#1c3552", "#eef3fa", "#6fa8c9", "#3f7aa8", "#f1dca0", "#f3e8c8"]),
    day: qscLook(["#10213a", "#f2f5fa", "#f4f7fb", "#2c4363", "#213552", "rgba(3,8,18,.66)", "rgba(3,8,18,.40)", "rgba(230,210,150,.20)", "#11264a", "#57799e",
      "#e3cf98", "#11233d", "#0b182c", "#fff8e4", "#dcc282", "#44628a", "#ffffff", "#7cb4d2", "#4f86b2", "#f4e2aa", "#f6edd4"]) },
  /* Clavis: the starlit night in each of its four grounds; the lantern is her Champagne gold */
  clavisWisteria: qscLook(["#1a1430", "#f6f0f5", "#f7f1f6", "#3b2f4f", "#2b2240", "rgba(10,6,16,.66)", "rgba(10,6,16,.40)", "rgba(224,197,138,.20)", "#1d1546", "#7a64a0",
    "#d9a8bf", "#281f4a", "#140f2b", "#fff5e0", "#e0c58a", "#5f528e", "#ffffff", "#a586d8", "#7ec0cf", "#ffe1a6", "#f3e8ff"]),
  clavisTan: qscLook(["#16181c", "#f3eee4", "#f5f0e6", "#353a40", "#272b30", "rgba(6,6,8,.66)", "rgba(6,6,8,.40)", "rgba(217,180,105,.20)", "#161c2a", "#5d6a78",
    "#d6b07c", "#1a1f28", "#10141b", "#fff4dc", "#d9b469", "#4a5562", "#ffffff", "#8aa0b8", "#c9a46a", "#ffd895", "#f6ead0"]),
  clavisAubergine: qscLook(["#0e0a10", "#f1ebf2", "#f3edf4", "#2a1f2e", "#1d1520", "rgba(4,2,5,.78)", "rgba(4,2,5,.50)", "rgba(226,205,160,.18)", "#0a060d", "#2a1a2f",
    "#4a2f45", "#0c070e", "#06040a", "#fff2da", "#e2cda0", "#33223a", "#f6eef8", "#c79fd6", "#e2cda0", "#ffe0a8", "#f0dcf5"]),
  clavisBlack: qscLook(["#08080a", "#ece4cf", "#eee6d2", "#1e1d21", "#141417", "rgba(0,0,0,.80)", "rgba(0,0,0,.52)", "rgba(227,189,105,.18)", "#040405", "#17161b",
    "#3a3226", "#070708", "#040405", "#fff1d0", "#e3bd69", "#26231f", "#f3ead6", "#e3bd69", "#8aa0a8", "#ffd88a", "#f5e8c8"])
};
/* which night each app shows */
var QSC_WORLDS = { ingenium: "starlit", carpe: "elven", forge: "elven", phaistos: "elven",
  clavisWisteria: "starlit", clavisTan: "starlit", clavisAubergine: "starlit", clavisBlack: "starlit" };
