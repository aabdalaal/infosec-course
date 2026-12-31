/* ============================================================================
 * مشاهد الشبكة المتدرّجة (Scenes) — مُصيِّرٌ ومشغّلٌ يعملان داخل التطبيق
 * المشهد بياناتٌ خالصة في SCENES: مواضع، أجهزة، شخصيات، لوحات، طابور، وخطوات.
 * يُدرَج المشهد في درس الوحدة عبر DIAGRAMS بالنوع 'scene'، ويُركَّب بعد إدراج الدرس.
 * كلّ مشهدٍ يحمل بادئةً خاصّة لمعرّفاته، فتتجاور المشاهد في الصفحة دون تعارض.
 * يعمل بلا إنترنت: لا خطوط خارجية، وتُقاس عروض التسميات بخطوط الجهاز نفسها.
 * ==========================================================================*/
var SCENES = window.SCENES || {};
var SC = (function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var FA = "Tajawal,Cairo,'Segoe UI',Tahoma,sans-serif", FE = "Outfit,'Segoe UI',Tahoma,sans-serif",
      FM = "'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace";
  var FLOW = { blue: '#2563EB', green: '#059669', red: '#DC2626', amber: '#D97706', slate: '#64748B', violet: '#7C3AED', gold: '#B45309', teal: '#0F766E' };
  function fc(c) { return FLOW[c] || (c && c.charAt(0) === '#' ? c : FLOW.blue); }
  var CHAR = {
    alice:   { base: '#2563EB', skin: '#B9825F', hair: '#1B1720', body: ['#3A4D9A', '#18234F'], letter: 'A' },
    bob:     { base: '#059669', skin: '#6E4128', hair: '#17120F', body: ['#6E8152', '#3B4729'], letter: 'B' },
    eve:     { base: '#5B21B6', skin: '#CF9C77', hair: '#121016', body: ['#34343D', '#121215'], letter: 'E' },
    mallory: { base: '#9F1D1D', skin: '#C48A62', hair: '#141217', body: ['#34343D', '#131317'], letter: 'M' }
  };
  /* ألوان المواقع في الطابور بحسب من يشغلها */
  var QCOL = { M: { t: '#FCA5A5', l: '#EF4444', r: '#B91C1C', s: '#991B1B' }, A: { t: '#93C5FD', l: '#3B82F6', r: '#1D4ED8', s: '#1E40AF' } };
  var X = 'sc-';   /* بادئة المعرّفات للمشهد الجاري رسمه */
  var TINT = {};   /* tint: لون قرص كلّ شخصية من لون مضيفها في المشهد (مفتاحٌ اختياريّ) */
  function base(k) { return TINT[k] || CHAR[k].base; }

  function f1(n) { return Math.round(n * 10) / 10; }
  function r4(n) { return Math.round(n * 10000) / 10000; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function shade(hex, f) {
    var n = parseInt(hex.slice(1), 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255, t = f < 0 ? 0 : 255, p = Math.abs(f);
    r = Math.round((t - r) * p + r); g = Math.round((t - g) * p + g); b = Math.round((t - b) * p + b);
    return '#' + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
  }
  function lerp(p, q, t) { return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; }
  function pts(a) { return a.map(function (p) { return f1(p[0]) + ',' + f1(p[1]); }).join(' '); }
  function reduced() { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } }
  function U(id) { return 'url(#' + X + id + ')'; }
  /* عرض نصٍّ بخطوط الجهاز الفعلية، لتتّسع اللوحات لتسمياتها أيّاً كان الخطّ البديل */
  var cv = null;
  function tw(txt, px, wt, fam) {
    try { cv = cv || document.createElement('canvas').getContext('2d'); cv.font = wt + ' ' + px + 'px ' + fam; return cv.measureText(txt).width; }
    catch (e) { return String(txt).length * px * .62; }
  }

  /* صندوقٌ متساوي القياس: a على محور (1,½)، وb على محور (−1,½)، وh ارتفاع */
  function isoBox(cx, cy, a, b, h, c) {
    var back = [cx - a / 2 + b / 2, cy - a / 4 - b / 4], right = [cx + a / 2 + b / 2, cy + a / 4 - b / 4],
        front = [cx + a / 2 - b / 2, cy + a / 4 + b / 4], left = [cx - a / 2 - b / 2, cy - a / 4 + b / 4];
    function up(p) { return [p[0], p[1] - h]; }
    var sw = ' stroke="' + c.s + '" stroke-width=".8" stroke-linejoin="round"';
    return {
      svg: '<polygon points="' + pts([left, front, up(front), up(left)]) + '" fill="' + c.l + '"' + sw + '/>'
         + '<polygon points="' + pts([front, right, up(right), up(front)]) + '" fill="' + c.r + '"' + sw + '/>'
         + '<polygon points="' + pts([up(back), up(right), up(front), up(left)]) + '" fill="' + c.t + '"' + sw + '/>',
      back: back, right: right, front: front, left: left, up: up
    };
  }
  function contact(x, y, rx) { return '<ellipse cx="' + x + '" cy="' + (y + 3) + '" rx="' + rx + '" ry="' + f1(rx * 0.42) + '" fill="#0F172A" opacity=".13" filter="' + U('soft') + '"/>'; }
  function slot(x, y, w, h, fill) { return '<polygon points="' + pts([[x - w, y - w / 2 - h / 2], [x + w, y + w / 2 - h / 2], [x + w, y + w / 2 + h / 2], [x - w, y - w / 2 + h / 2]]) + '" fill="' + fill + '"/>'; }

  function defs(keys) {
    var s = '<defs><filter id="' + X + 'soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.4"/></filter>'
      + '<filter id="' + X + 'tag" x="-20%" y="-30%" width="140%" height="170%"><feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#0F172A" flood-opacity=".13"/></filter>'
      + '<filter id="' + X + 'glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
      + '<linearGradient id="' + X + 'plat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7F9FC"/><stop offset="1" stop-color="#E8EDF4"/></linearGradient>'
      + '<linearGradient id="' + X + 'cloud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E3EAF4"/></linearGradient>';
    keys.forEach(function (k) {
      var c = CHAR[k];
      s += '<linearGradient id="' + X + 'gt-' + k + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + shade(base(k), .5) + '"/><stop offset="1" stop-color="' + shade(base(k), .08) + '"/></linearGradient>'
        + '<linearGradient id="' + X + 'gb-' + k + '" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="' + c.body[0] + '"/><stop offset="1" stop-color="' + c.body[1] + '"/></linearGradient>'
        + '<radialGradient id="' + X + 'gs-' + k + '" cx=".36" cy=".32" r=".75"><stop offset="0" stop-color="' + shade(c.skin, .22) + '"/><stop offset=".6" stop-color="' + c.skin + '"/><stop offset="1" stop-color="' + shade(c.skin, -.18) + '"/></radialGradient>';
    });
    return s + '</defs>';
  }

  /* ---------- الشخصيات: قرص الحرف قاعدةً، وفوقه مجسّمٌ بسيط بسمات الشخصية ---------- */
  function star(x, y, r, fill) {
    var q = r * 0.32;
    return '<path d="M' + x + ',' + (y - r) + ' L' + (x + q) + ',' + (y - q) + ' L' + (x + r) + ',' + y + ' L' + (x + q) + ',' + (y + q) + ' L' + x + ',' + (y + r) + ' L' + (x - q) + ',' + (y + q) + ' L' + (x - r) + ',' + y + ' L' + (x - q) + ',' + (y - q) + ' Z" fill="' + fill + '"/>';
  }
  function figure(k, c) {
    var h = c.hair, s = '<ellipse cx="0" cy="-8.5" rx="12.5" ry="4.6" fill="#0F172A" opacity=".2"/>';
    var body = '<path d="M-12,-9 L-12.6,-23.5 Q-12.8,-33.6 -4.2,-34.4 L4.2,-34.4 Q12.8,-33.6 12.6,-23.5 L12,-9 A12,4.8 0 0 1 -12,-9 Z" fill="' + U('gb-' + k) + '"/>';
    var head = '<circle cx="0" cy="-43.6" r="9.6" fill="' + U('gs-' + k) + '"/>';
    if (k === 'alice') {
      s += body
        + '<path d="M-7.6,-33.7 Q0,-27.4 7.6,-33.7" fill="none" stroke="#5266B8" stroke-width="2.2" stroke-linecap="round"/>'
        + '<path d="M-2.8,-31.2 V-24.8 M2.8,-31.2 V-24.8" stroke="#8CB8FF" stroke-width="1" stroke-linecap="round"/>'
        + star(-7, -19.5, 2.3, '#4C8DF6') + star(6.2, -16, 2, '#4C8DF6') + star(-2.4, -12.6, 1.7, '#4C8DF6')
        + head
        + '<path d="M-9.7,-42.6 C-10.4,-54.8 10.4,-54.8 9.7,-42.6 C7.2,-48.4 -7.2,-48.4 -9.7,-42.6 Z" fill="' + h + '"/>'
        + '<circle cx="0" cy="-56.4" r="5.9" fill="' + h + '"/>'
        + '<path d="M-3,-58.6 Q0,-60.9 3,-58.6" stroke="#4A4252" stroke-width="1" fill="none" stroke-linecap="round"/>'
        + '<path d="M-9.4,-42.2 q-2.8,3.4 -.6,6.6 M9.4,-42.2 q2.8,3.4 .6,6.6" stroke="' + h + '" stroke-width="1.6" fill="none" stroke-linecap="round"/>';
    } else if (k === 'mallory') {
      s += body
        + '<path d="M-3.8,-34.2 L0,-26.4 L3.8,-34.2 Z" fill="#0A0A0D"/>'
        + '<path d="M-6.4,-34 L-1.3,-22.6 M6.4,-34 L1.3,-22.6" stroke="#55555F" stroke-width="1.5" stroke-linecap="round"/>'
        + '<path d="M-10.6,-44 C-11.4,-57 11.4,-57 10.6,-44 C11.6,-38 11.2,-33.6 13.4,-29.4 C9,-29.8 7.8,-33 7.4,-36 L-7.4,-36 C-7.8,-33 -9,-29.8 -13.4,-29.4 C-11.2,-33.6 -11.6,-38 -10.6,-44 Z" fill="' + h + '"/>'
        + head
        + '<path d="M-9.8,-44.4 C-7.4,-54 7.8,-54.6 10,-45.8 C6.4,-50 -1.6,-48.8 -9.8,-44.4 Z" fill="' + h + '"/>';
    } else if (k === 'eve') {
      s += body
        + '<rect x="-5.8" y="-36.4" width="11.6" height="5.6" rx="2.8" fill="#3B3B45"/>'
        + head
        + '<path d="M-10.6,-42.6 C-11.2,-55.6 11.2,-55.6 10.6,-42.6 L10.9,-35.6 L7.6,-35.6 L7.6,-44 C3.4,-48.8 -3.4,-48.8 -7.6,-44 L-7.6,-35.6 L-10.9,-35.6 Z" fill="' + h + '"/>'
        + '<path d="M0,-52.8 V-48.6" stroke="#3A3440" stroke-width=".9"/>'
        + '<g fill="none" stroke="#8B5CF6" stroke-width="1.3"><rect x="-6.7" y="-45.4" width="5.5" height="3.9" rx="1.1"/><rect x="1.2" y="-45.4" width="5.5" height="3.9" rx="1.1"/><path d="M-1.2,-43.6 H1.2"/></g>';
    } else if (k === 'bob') {
      s += body
        + '<path d="M-4.6,-34.2 Q0,-26.8 4.6,-34.2 Z" fill="#F3F4F6"/>'
        + head
        + '<path d="M-9.6,-43 C-10.2,-53.6 10.2,-53.6 9.6,-43 C7,-48 -7,-48 -9.6,-43 Z" fill="' + h + '"/>'
        + [[-6.5, -50.4], [-2.4, -52.8], [2.2, -52.8], [6.4, -50.4], [-8.6, -46.8], [8.6, -46.8]].map(function (p) { return '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="2.8" fill="' + h + '"/>'; }).join('')
        + '<path d="M-9.8,-33.6 Q0,-27 9.8,-33.6" fill="none" stroke="#111827" stroke-width="2.4" stroke-linecap="round"/>'
        + '<ellipse cx="-10.3" cy="-32.6" rx="2.9" ry="3.5" fill="#111827" stroke="#22C55E" stroke-width=".9"/><ellipse cx="10.3" cy="-32.6" rx="2.9" ry="3.5" fill="#111827" stroke="#22C55E" stroke-width=".9"/>';
    }
    return s;
  }
  function token(k, x, y) {
    var c = CHAR[k];
    return '<g transform="translate(' + x + ',' + y + ')">'
      + '<ellipse cx="0" cy="3" rx="28" ry="11.5" fill="#0F172A" opacity=".15" filter="' + U('soft') + '"/>'
      + '<path d="M-24,-6 L-24,0 A24,12 0 0 0 24,0 L24,-6 Z" fill="' + shade(base(k), -.3) + '"/>'
      + '<ellipse cx="0" cy="-6" rx="24" ry="12" fill="' + U('gt-' + k) + '"/>'
      + '<ellipse cx="0" cy="-6" rx="18.6" ry="9.3" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.2"/>'
      + '<text x="0" y="0" transform="translate(0,2.6) scale(1,.64)" text-anchor="middle" dominant-baseline="middle" font-family="' + FE + '" font-size="14" font-weight="800" fill="#fff">' + c.letter + '</text>'
      + figure(k, c) + '</g>';
  }

  /* ---------- الأجهزة: مقياسٌ واحد، وتفاصيل قليلة، واسم الجهاز بالإنجليزية مطبوعٌ عليه ---------- */
  function printTop(cx, cy, txt, size, len, col) {
    return '<text transform="matrix(.894,.447,-.894,.447,' + f1(cx) + ',' + f1(cy) + ')" text-anchor="middle" dominant-baseline="central" direction="ltr"'
      + ' font-family="' + FE + '" font-size="' + size + '" font-weight="800" textLength="' + len + '" lengthAdjust="spacingAndGlyphs" fill="' + col + '">' + txt + '</text>';
  }
  function routerDev(x, y) {
    var h = 12, bx = isoBox(x, y, 44, 26, h, { t: '#E4EDF8', l: '#C0D1E6', r: '#9DB4D2', s: '#4A6A93' });
    var s = contact(x, y, 30);
    [lerp(bx.back, bx.left, .3), lerp(bx.back, bx.right, .3)].forEach(function (p) {
      var q = bx.up(p);
      s += '<path d="M' + f1(q[0]) + ',' + f1(q[1]) + ' V' + f1(q[1] - 15) + '" stroke="#36577F" stroke-width="2.3" stroke-linecap="round"/><circle cx="' + f1(q[0]) + '" cy="' + f1(q[1] - 15) + '" r="2" fill="#36577F"/>';
    });
    s += bx.svg;
    [.18, .3, .42].forEach(function (t, i) { var p = lerp(bx.left, bx.front, t); s += '<circle cx="' + f1(p[0]) + '" cy="' + f1(p[1] - h * .5) + '" r="1.35" fill="' + (i === 1 ? '#F59E0B' : '#22C55E') + '"/>'; });
    [.62, .74, .86].forEach(function (t) { var p = lerp(bx.left, bx.front, t); s += slot(p[0], p[1] - h * .5, 2.4, 3.6, '#2C4A70'); });
    return s + printTop(x + 1, y - h + .5, 'ROUTER', 9.5, 38, '#3B5B85');
  }
  function switchDev(x, y, k) {
    var h = 7, bx = isoBox(x, y, 50, 20, h, { t: '#EEF1F6', l: '#CDD5E0', r: '#AEB9C8', s: '#64748B' }), t = bx.up;
    var s = contact(x, y, 30) + bx.svg;
    /* طبقة الحماية: تظهر حين تذكر الخطوة هذا الجهاز في def (مصفوفة مفاتيح)؛ ولا أثر لها في المشاهد القديمة */
    if (k) s += '<g id="' + X + 'def-' + k + '" class="fx"><polygon points="' + pts([t(bx.back), t(bx.right), t(bx.front), t(bx.left)]) + '" fill="#CCEFE7" stroke="#0F766E" stroke-width="1.2"/>'
      + '<polygon points="' + pts([bx.left, bx.front, t(bx.front), t(bx.left)]) + '" fill="none" stroke="#0F766E" stroke-width="1.2"/>'
      + '<polygon points="' + pts([bx.front, bx.right, t(bx.right), t(bx.front)]) + '" fill="none" stroke="#0F766E" stroke-width="1.2"/></g>';
    for (var i = 0; i < 5; i++) { var p = lerp(bx.left, bx.front, .17 + i * .155); s += slot(p[0], p[1] - h * .46, 2, 2.8, '#2A3647'); }
    return s + printTop(x, y - h + .5, 'SWITCH', 10, 42, '#46566D');
  }
  /* خادمٌ بوحدتَين في الرفّ؛ وفي خطوتَي الدفاع يكتسي سطحه بلون التدبير المضاد */
  function serverDev(x, y, k, pr) {
    var h = 22, bx = isoBox(x, y, 46, 30, h, { t: '#E6EDF6', l: '#C2CFE0', r: '#A0B3CC', s: '#4A6A93' }), t = bx.up;
    var s = contact(x, y, 34) + bx.svg;
    s += '<path d="M' + pts([[bx.left[0], bx.left[1] - h / 2]]) + ' L' + pts([[bx.front[0], bx.front[1] - h / 2]]) + ' L' + pts([[bx.right[0], bx.right[1] - h / 2]]) + '" fill="none" stroke="#4A6A93" stroke-width=".9" opacity=".75"/>';
    [h * .27, h * .74].forEach(function (yy) {
      [.13, .29, .45].forEach(function (k) { var p = lerp(bx.left, bx.front, k); s += slot(p[0], p[1] - yy, 3.6, 3.4, '#2C4A70'); });
      [.78, .87].forEach(function (k, i) { var p = lerp(bx.left, bx.front, k); s += '<circle cx="' + f1(p[0]) + '" cy="' + f1(p[1] - yy) + '" r="1.25" fill="' + (i ? '#22C55E' : '#38BDF8') + '"/>'; });
    });
    /* حين يجتمع أكثر من خادم في المشهد يأخذ كلٌّ منها طبقة حمايةٍ باسمه (def مصفوفة) */
    s += '<g id="' + X + (k ? 'def-' + k : 'sv-def') + '" class="fx"><polygon points="' + pts([t(bx.back), t(bx.right), t(bx.front), t(bx.left)]) + '" fill="#CCEFE7" stroke="#0F766E" stroke-width="1.2"/>'
      + '<polygon points="' + pts([bx.left, bx.front, t(bx.front), t(bx.left)]) + '" fill="none" stroke="#0F766E" stroke-width="1.2"/>'
      + '<polygon points="' + pts([bx.front, bx.right, t(bx.right), t(bx.front)]) + '" fill="none" stroke="#0F766E" stroke-width="1.2"/></g>';
    return s + (pr ? printTop(x, y - h + .5, pr[0], pr[1], pr[2], '#3B5B85') : printTop(x, y - h + .5, 'SERVER', 9.5, 40, '#3B5B85'));
  }
  /* هاتفٌ قائم على المنصّة، على شاشته بصمة؛ وطبقة الحماية باسمه */
  function phoneDev(x, y, k) {
    var s = '<ellipse cx="' + x + '" cy="' + (y + 2) + '" rx="13" ry="5" fill="#0F172A" opacity=".16" filter="' + U('soft') + '"/>'
      + '<rect x="' + (x - 6.6) + '" y="' + (y - 29) + '" width="17" height="31" rx="3.4" fill="#0B1220"/>'
      + '<rect x="' + (x - 9) + '" y="' + (y - 30) + '" width="17" height="31" rx="3.4" fill="#334155" stroke="#0F172A" stroke-width=".8"/>'
      + '<rect x="' + (x - 7.2) + '" y="' + (y - 27.4) + '" width="13.4" height="25" rx="1.8" fill="#E8F0FB"/>';
    s += '<g fill="none" stroke="#2563EB" stroke-width="1" stroke-linecap="round">' + [1.4, 3, 4.6].map(function (r) {
      return '<path d="M' + f1(x - .5 - r) + ',' + (y - 12.5) + ' A' + r + ',' + r + ' 0 0 1 ' + f1(x - .5 + r) + ',' + (y - 12.5) + ' V' + f1(y - 10.6 + r * .5) + '"/>'; }).join('') + '</g>';
    return s + '<g id="' + X + 'def-' + k + '" class="fx"><rect x="' + (x - 9) + '" y="' + (y - 30) + '" width="17" height="31" rx="3.4" fill="none" stroke="#14B8A6" stroke-width="2"/></g>';
  }
  /* قاعدة البيانات: أسطوانةٌ بثلاث طبقات، وطبقة حمايةٍ باسمها */
  function dbDev(x, y, k) {
    var rx = 27, ry = 11.5, h = 34, b = y + 4, t = b - h, w = ' stroke="#4A6A93" stroke-width=".9"';
    function side(c, extra) { return '<path d="M' + (x - rx) + ',' + t + ' V' + b + ' A' + rx + ',' + ry + ' 0 0 0 ' + (x + rx) + ',' + b + ' V' + t + '" fill="' + c + '"' + extra + '/>'; }
    var s = contact(x, y + 6, 32) + side('#B4C6DD', w);
    [.36, .68].forEach(function (f) { s += '<path d="M' + (x - rx) + ',' + f1(t + h * f) + ' A' + rx + ',' + ry + ' 0 0 0 ' + (x + rx) + ',' + f1(t + h * f) + '" fill="none"' + w + ' opacity=".7"/>'; });
    s += '<ellipse cx="' + x + '" cy="' + t + '" rx="' + rx + '" ry="' + ry + '" fill="#E6EDF6"' + w + '/>';
    s += '<g id="' + X + 'def-' + k + '" class="fx">' + side('none', ' stroke="#0F766E" stroke-width="1.4"') + '<ellipse cx="' + x + '" cy="' + t + '" rx="' + rx + '" ry="' + ry + '" fill="#CCEFE7" stroke="#0F766E" stroke-width="1.4"/></g>';
    return s + '<text x="' + x + '" y="' + (t + .5) + '" text-anchor="middle" dominant-baseline="central" direction="ltr" font-family="' + FE + '" font-size="11" font-weight="800" fill="#3B5B85">DB</text>';
  }
  /* سحابة الإنترنت: خارج المنصّة، يصلها الموجّه بوصلةٍ متقطّعة */
  function cloudDev(x, y, rtl) {
    var P = [[-19, 3, 11.5], [-4, -6, 15], [14, -2, 12.5], [26, 5, 8.5]];
    function shapes(extra) {
      return P.map(function (c) { return '<circle cx="' + f1(x + c[0]) + '" cy="' + f1(y + c[1]) + '" r="' + c[2] + '"' + extra + '/>'; }).join('')
        + '<rect x="' + (x - 31) + '" y="' + (y + 1) + '" width="66" height="16" rx="8"' + extra + '/>';
    }
    return '<ellipse cx="' + (x + 2) + '" cy="' + (y + 25) + '" rx="30" ry="4.5" fill="#0F172A" opacity=".07" filter="' + U('soft') + '"/>'
      + '<g fill="#B6C4D8">' + shapes(' stroke="#B6C4D8" stroke-width="2.6"') + '</g>'
      + '<g fill="' + U('cloud') + '">' + shapes('') + '</g>'
      + '<text x="' + (x + 2) + '" y="' + (y + (rtl ? 2.5 : 6)) + '" text-anchor="middle" dominant-baseline="central" direction="ltr" font-family="' + FE + '" font-size="9" font-weight="800" textLength="50" lengthAdjust="spacingAndGlyphs" fill="#475569">INTERNET</text>'
      + (rtl ? '<text x="' + (x + 2) + '" y="' + (y + 12.5) + '" text-anchor="middle" dominant-baseline="central" font-family="' + FA + '" font-size="9.5" font-weight="700" fill="#64748B">الإنترنت</text>' : '');
  }
  /* الطابور: قاعدةٌ وخمسة مواقع مكدّسة؛ لكلّ موقعٍ طبقتان ملوّنتان (مالوري، أليس) تظهر إحداهما حين يُشغَل */
  function queueDev(x, y, n) {
    var s = contact(x, y, 24) + isoBox(x, y, 22, 22, 4, { t: '#CBD5E1', l: '#94A3B8', r: '#7C8BA1', s: '#64748B' }).svg;
    for (var i = 0; i < n; i++) {
      var cy = y - 6 - i * 7;
      s += isoBox(x, cy, 18, 18, 5, { t: '#F8FAFC', l: '#E2E8F0', r: '#CBD5E1', s: '#94A3B8' }).svg;
      Object.keys(QCOL).forEach(function (w) { s += '<g id="' + X + 'q' + i + w + '" opacity="0">' + isoBox(x, cy, 18, 18, 5, QCOL[w]).svg + '</g>'; });
    }
    return s;
  }
  function cookie(x, y, r) {
    return '<g transform="translate(' + f1(x) + ',' + f1(y) + ') scale(' + r4(r / 7) + ')"><circle r="7" fill="#E3A857" stroke="#A86B2D" stroke-width="1.3"/>'
      + [[-2.6, -2.4, 1.3], [2.5, -1.4, 1.1], [-0.4, 2.7, 1.2], [3.2, 3, .9], [-3.8, 1.5, .8]].map(function (c) { return '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + c[2] + '" fill="#5B3416"/>'; }).join('') + '</g>';
  }

  /* رموزٌ صغيرة بيضاء داخل شارات القيم وبطاقات الحزم */
  function penG(col) { return '<path d="M-3,3 L-2.3,.9 L1.4,-2.8 L2.8,-1.4 L-.9,2.3 Z" fill="' + col + '"/>'; }
  function lockG(col) { return '<rect x="-2.7" y="-.5" width="5.4" height="4" rx=".8" fill="' + col + '"/><path d="M-1.6,-.5 V-1.9 A1.6,1.6 0 0 1 1.6,-1.9 V-.5" fill="none" stroke="' + col + '" stroke-width="1.3"/>'; }
  function glyph(k) {
    var o = '<g fill="none" stroke="#fff" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">';
    if (k === 'lock') return lockG('#fff');
    if (k === 'key') return o + '<circle cx="-1.6" cy="0" r="1.7"/><path d="M.1,0 H3.5 M2.3,0 V1.6 M3.5,0 V1.3"/></g>';
    if (k === 'eye') return o + '<path d="M-3.5,0 Q0,-3.1 3.5,0 Q0,3.1 -3.5,0 Z"/></g><circle r="1.05" fill="#fff"/>';
    if (k === 'globe') return o + '<circle r="3.2"/><path d="M-3.2,0 H3.2 M0,-3.2 Q-2,0 0,3.2 M0,-3.2 Q2,0 0,3.2"/></g>';
    if (k === 'q') return o + '<path d="M-1.6,-1.5 A1.7,1.7 0 1 1 .6,.2 Q0,.5 0,1.2"/></g><circle cy="2.7" r=".75" fill="#fff"/>';
    if (k === 'x') return o + '<path d="M-2.2,-2.2 L2.2,2.2 M2.2,-2.2 L-2.2,2.2"/></g>';
    if (k === 'ok') return o + '<path d="M-2.6,.1 L-.8,1.9 L2.7,-1.9"/></g>';
    if (k === 'up') return o + '<path d="M0,3 V-2.6 M-2.4,-.4 L0,-2.8 L2.4,-.4"/></g>';
    if (k === 'pen') return penG('#fff');
    if (k === 'cert') return '<rect x="-3" y="-2.6" width="5.4" height="4.2" rx=".6" fill="none" stroke="#fff" stroke-width="1.2"/><path d="M-1.8,-1 H.9" stroke="#fff" stroke-width="1"/><circle cx="1.7" cy="1.8" r="1.5" fill="#fff"/>';
    return '';
  }
  /* ألوان شارات القيم: [تعبئة، إطار، نصّ، دائرة الرمز] */
  var PT = { slate: ['#FFFFFF', '#CBD5E1', '#334155', '#64748B'], amber: ['#FFFBEB', '#FCD34D', '#92400E', '#D97706'],
    gold: ['#FEF3C7', '#F59E0B', '#78350F', '#B45309'], blue: ['#EFF6FF', '#93C5FD', '#1E3A8A', '#2563EB'],
    green: ['#ECFDF5', '#6EE7B7', '#065F46', '#059669'], violet: ['#F5F3FF', '#C4B5FD', '#4C1D95', '#7C3AED'],
    red: ['#FEF2F2', '#FCA5A5', '#991B1B', '#DC2626'], teal: ['#F0FDFA', '#5EEAD4', '#115E59', '#0F766E'] };

  /* ---------- البطاقات واللوحات: ذيلٌ يشير إلى صاحبه (px يميل رأس الذيل أفقياً) ---------- */
  function callout(x0, y0, w, h, r, tx, dir, tl, px) {
    var x1 = x0 + w, y1 = y0 + h, t = tl || 6, b = 5.5, p = px == null ? tx : px;
    function arc(x, y) { return ' A' + r + ',' + r + ' 0 0 1 ' + f1(x) + ',' + f1(y); }
    var top = dir === 'up' ? ' H' + f1(tx - b) + ' L' + f1(p) + ',' + f1(y0 - t) + ' L' + f1(tx + b) + ',' + f1(y0) : '';
    var bot = dir === 'down' ? ' H' + f1(tx + b) + ' L' + f1(p) + ',' + f1(y1 + t) + ' L' + f1(tx - b) + ',' + f1(y1) : '';
    return 'M' + f1(x0 + r) + ',' + f1(y0) + top + ' H' + f1(x1 - r) + arc(x1, y0 + r) + ' V' + f1(y1 - r) + arc(x1 - r, y1)
      + bot + ' H' + f1(x0 + r) + arc(x0, y1 - r) + ' V' + f1(y0 + r) + arc(x0 + r, y0) + ' Z';
  }
  function tag(o) {
    var CW = 6.9, rows = (o.rows || []).slice(0, 2), pw = 1 + Math.max.apply(null, rows.map(function (r) { return r[0].length; }).concat([2])),
        vw = Math.max.apply(null, rows.map(function (r) { return r[1].length; }).concat([4])),
        block = (pw + vw) * CW, nameW = tw(o.name, 13, 800, o.rtl ? FA : FE),
        w = Math.max(150, Math.round(block + 32), Math.round(nameW + 34)), h = 27 + 12.5 * rows.length, x0 = o.cx - w / 2, y0 = o.cy - h / 2, rtl = o.rtl;
    var s = '<g id="' + X + o.id + '" class="tag">'
      + '<path d="' + callout(x0, y0, w, h, 9, o.tx, o.dir) + '" fill="#fff" stroke="#DDE4EE" filter="' + U('tag') + '"/>'
      + '<rect x="' + (rtl ? x0 + w - 7 : x0 + 4) + '" y="' + (y0 + 10) + '" width="3" height="' + (h - 20) + '" rx="1.5" fill="' + o.col + '"/>'
      + '<text x="' + o.cx + '" y="' + (y0 + 15) + '" text-anchor="middle" dominant-baseline="middle" font-family="' + (rtl ? FA : FE) + '" font-size="13" font-weight="800" fill="' + o.col + '">' + esc(o.name) + '</text>';
    var bx = o.cx - block / 2;
    rows.forEach(function (r, i) {
      s += '<text y="' + (y0 + 31.5 + i * 12.5) + '" direction="ltr" text-anchor="start" dominant-baseline="middle" font-family="' + FM + '" font-size="11.5" font-weight="500">'
        + '<tspan x="' + f1(bx) + '" fill="#64748B">' + esc(r[0]) + '</tspan><tspan x="' + f1(bx + pw * CW) + '" fill="#0F172A">' + esc(r[1]) + '</tspan></text>';
    });
    return s + '</g>';
  }
  /* لوحة اسمٍ صغيرة بذيلٍ يشير إلى صاحبها؛ تتّسع لاسمها */
  function plate(o, rtl) {
    var fam = rtl ? FA : FE, w = Math.max(o.w || 54, Math.ceil(tw(o.text, 11.5, 700, fam)) + 22), x0 = o.cx - w / 2;
    return '<g id="' + X + o.id + '" class="tag"><path d="' + callout(x0, o.cy - 9.5, w, 19, 9.5, o.tx, o.dir, o.tl, o.px) + '" fill="#fff" stroke="#DDE4EE" filter="' + U('tag') + '"/>'
      + '<text x="' + o.cx + '" y="' + (o.cy + .6) + '" text-anchor="middle" dominant-baseline="middle" font-family="' + fam + '" font-size="11.5" font-weight="700" fill="#475569">' + esc(o.text) + '</text></g>';
  }

  /* ---------- الشارات ---------- */
  function badges(D, rtl) {
    var s = '', bp = D.badgePos || {}, a = rtl ? -1 : 1, fam = rtl ? FA : FE, dir = rtl ? 'rtl' : 'ltr';
    if (bp.clock) {
      var x = bp.clock[0], y = bp.clock[1];
      s += '<g id="' + X + 'b-clock" class="fx">'
        + (reduced() ? '' : '<circle cx="' + x + '" cy="' + y + '" r="10.5" fill="none" stroke="#F59E0B" stroke-width="1.4"><animate attributeName="r" values="10.5;17;10.5" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0;.9" dur="2s" repeatCount="indefinite"/></circle>')
        + '<circle cx="' + x + '" cy="' + y + '" r="10.5" fill="#fff" stroke="#D97706" stroke-width="1.6" filter="' + U('tag') + '"/>'
        + '<path d="M' + x + ',' + (y - 6) + ' V' + y + ' L' + (x + 4.2) + ',' + (y + 2.6) + '" fill="none" stroke="#B45309" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></g>';
    }
    if (bp.full) {
      var ft = (D.words && (rtl ? D.words.full : D.words.full_en)) || (rtl ? 'ممتلئ' : 'FULL'), fx = bp.full[0], fy = bp.full[1], fw = Math.ceil(tw(ft, 10.5, 800, fam)) + 16;
      s += '<g id="' + X + 'b-full" class="fx"><g id="' + X + 'b-full-a"><rect x="' + f1(fx - fw / 2) + '" y="' + (fy - 8) + '" width="' + fw + '" height="16" rx="8" fill="#DC2626" stroke="#fff" stroke-width="1.3" filter="' + U('tag') + '"/>'
        + '<text x="' + fx + '" y="' + (fy + .6) + '" text-anchor="middle" dominant-baseline="middle" font-family="' + fam + '" font-size="10.5" font-weight="800" fill="#fff">' + ft + '</text></g></g>';
    }
    if (bp.noack) {
      var nt = rtl ? 'لا ACK يعود' : 'No ACK returns', nx = bp.noack[0], ny = bp.noack[1], nw = Math.ceil(tw(nt, 10.5, 800, fam)) + 32, ix = nx - a * (nw / 2 - 11);
      s += '<g id="' + X + 'b-noack" class="fx"><rect x="' + f1(nx - nw / 2) + '" y="' + (ny - 9.5) + '" width="' + nw + '" height="19" rx="9.5" fill="#fff" stroke="#FECACA" filter="' + U('tag') + '"/>'
        + '<circle cx="' + f1(ix) + '" cy="' + ny + '" r="5.6" fill="#DC2626"/><path d="M' + f1(ix - 2.2) + ',' + (ny - 2.2) + ' L' + f1(ix + 2.2) + ',' + (ny + 2.2) + ' M' + f1(ix + 2.2) + ',' + (ny - 2.2) + ' L' + f1(ix - 2.2) + ',' + (ny + 2.2) + '" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>'
        + '<text x="' + f1(ix + a * 9) + '" y="' + (ny + .6) + '" direction="' + dir + '" text-anchor="start" dominant-baseline="middle" font-family="' + fam + '" font-size="10.5" font-weight="800" fill="#B91C1C">' + nt + '</text></g>';
    }
    if (bp.okA) {
      var ox = bp.okA[0], oy = bp.okA[1];
      s += '<g id="' + X + 'b-okA" class="fx"><g id="' + X + 'b-okA-a"><circle cx="' + ox + '" cy="' + oy + '" r="9.5" fill="#059669" stroke="#fff" stroke-width="1.6" filter="' + U('tag') + '"/>'
        + '<path d="M' + (ox - 4.2) + ',' + oy + ' L' + (ox - 1.2) + ',' + (oy + 3) + ' L' + (ox + 4.4) + ',' + (oy - 3.2) + '" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g></g>';
    }
    if (bp.cookie) {
      /* لوحة التدبير المضاد بجوار الخادم: كعكةٌ واسم الآلية، وذيلٌ يميل إليه */
      var ct = (D.words && D.words.cookies) || (rtl ? 'كوكيز SYN' : 'SYN cookies'), cx = bp.cookie[0], cy = bp.cookie[1], cw = Math.ceil(tw(ct, 11.5, 800, fam)) + 38, x0 = cx - cw / 2, ic = cx - a * (cw / 2 - 14);
      s += '<g id="' + X + 'b-cookie" class="fx"><path d="' + callout(x0, cy - 10, cw, 20, 10, cx + 18, bp.cookie[3] || 'up', bp.cookie[4] || 9, bp.cookie[2]) + '" fill="#ECFDF8" stroke="#0F766E" stroke-width="1.1" filter="' + U('tag') + '"/>'
        + cookie(ic, cy, 6.2)
        + '<text x="' + f1(ic + a * 10) + '" y="' + (cy + .6) + '" direction="' + dir + '" text-anchor="start" dominant-baseline="middle" font-family="' + fam + '" font-size="11.5" font-weight="800" fill="#0F766E">' + ct + '</text></g>';
    }
    /* شارات القيم: رمزٌ في دائرةٍ ونصٌّ قصير؛ الرياضيات تُكتب من اليسار دائماً، والرمز في جهة بداية اللغة */
    Object.keys(D.pills || {}).forEach(function (k) {
      var o = D.pills[k], c = PT[o.tone] || PT.slate, txt = rtl ? o.t : (o.t_en || o.t), lt = o.ltr !== false,
          fm = lt ? FE : fam, w = Math.ceil(tw(txt, 10.5, 800, fm)) + 31, x = o.at[0], y = o.at[1], ix = x - a * (w / 2 - 10);
      s += '<g id="' + X + 'b-' + k + '" class="fx"><g id="' + X + 'b-' + k + '-a">'
        + '<rect x="' + f1(x - w / 2) + '" y="' + f1(y - 8.5) + '" width="' + w + '" height="17" rx="8.5" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.1" filter="' + U('tag') + '"/>'
        + '<circle cx="' + f1(ix) + '" cy="' + y + '" r="6" fill="' + c[3] + '"/>'
        + '<g transform="translate(' + f1(ix) + ',' + y + ')">' + glyph(o.ico) + '</g>'
        + '<text x="' + f1(ix + a * 9.5) + '" y="' + f1(y + .6) + '" direction="' + (lt ? 'ltr' : dir) + '" text-anchor="' + (lt && rtl ? 'end' : 'start') + '" dominant-baseline="middle" font-family="' + fm + '" font-size="10.5" font-weight="800" fill="' + c[2] + '">' + esc(txt) + '</text></g></g>';
    });
    return s + '<g id="' + X + 'b-drop"></g><g id="' + X + 'b-pulse"></g>';
  }

  /* ---------- المشهد الثابت ---------- */
  function build(svg, D, L, pre) {
    X = pre || X; svg.__pre = X;
    var P = D.pos, H = D.hosts, rtl = L === 'ar';
    function nm(h) { return rtl ? h.name : (h.name_en || h.name); }
    var T = [200, 92], RV = [396, 190], B = [200, 288], LV = [4, 190], th = 8;
    var chars = Object.keys(H).filter(function (k) { return H[k].kind === 'token'; }).map(function (k) { return H[k].char; });
    TINT = {};
    if (D.tint) Object.keys(H).forEach(function (k) { if (H[k].kind === 'token' && /^#[0-9A-Fa-f]{6}$/.test(H[k].color || '')) TINT[H[k].char] = H[k].color; });
    var s = defs(chars);
    s += '<polygon points="' + pts([LV, B, [B[0], B[1] + th], [LV[0], LV[1] + th]]) + '" fill="#D5DDEA"/>'
      + '<polygon points="' + pts([B, RV, [RV[0], RV[1] + th], [B[0], B[1] + th]]) + '" fill="#C6D0DF"/>'
      + '<polygon points="' + pts([T, RV, B, LV]) + '" fill="' + U('plat') + '" stroke="#D3DBE7"/>';
    var g = '';
    for (var i = 1; i < 5; i++) {
      var a = lerp(T, LV, i / 5), b = [a[0] + (RV[0] - T[0]), a[1] + (RV[1] - T[1])];
      var c = lerp(T, RV, i / 5), d = [c[0] + (LV[0] - T[0]), c[1] + (LV[1] - T[1])];
      g += '<path d="M' + pts([a]) + ' L' + pts([b]) + ' M' + pts([c]) + ' L' + pts([d]) + '"/>';
    }
    s += '<g stroke="#E1E7F0" stroke-width="1" fill="none">' + g + '</g>';
    /* الكابلات إلى المحور (المبدّل افتراضياً)، ووصلة الموجّه إلى الإنترنت أو خطّ التنصّت متقطّعان */
    var hub = D.hub || 'S';
    Object.keys(P).forEach(function (k) {
      if (k === hub) return;
      var via = H[k].via || hub, d2 = 'M' + pts([P[k]]) + ' L' + pts([P[via]]);
      s += via === hub && !H[k].tap
        ? '<g id="' + X + 'cb-' + k + '"><path d="' + d2 + '" stroke="#B9C5D6" stroke-width="4.2" stroke-linecap="round" fill="none"/><path d="' + d2 + '" stroke="#EAEFF6" stroke-width="1.5" stroke-linecap="round" fill="none"/></g>'
        : '<path id="' + X + 'cb-' + k + '" d="' + d2 + '" stroke="#94A3B8" stroke-width="2" stroke-dasharray="3 4" stroke-linecap="round" fill="none"/>';
      s += '<path id="' + X + 'ch-' + k + '" class="ch" d="' + d2 + '" filter="' + U('glow') + '"/>';
    });
    s += '<g id="' + X + 'dir"></g><g id="' + X + 'pk"></g>';
    /* الأجسام من الخلف إلى الأمام، والطابور واحدٌ منها */
    var objs = Object.keys(P).map(function (k) { return [k, P[k]]; });
    if (D.queue) objs.push(['Q', D.queue.pos]);
    var many = Object.keys(H).filter(function (k) { return H[k].kind === 'server'; }).length > 1 || Object.keys(H).some(function (k) { return H[k].kind === 'db'; });
    objs.sort(function (p, q) { return p[1][1] - q[1][1] || p[1][0] - q[1][0]; }).forEach(function (o) {
      var k = o[0], x = o[1][0], y = o[1][1], h = H[k], body;
      if (k === 'Q') body = queueDev(x, y, D.queue.size || 5);
      else if (h.kind === 'token') body = token(h.char, x, y);
      else if (h.kind === 'server') body = serverDev(x, y, many ? k : '', h.print);
      else if (h.kind === 'db') body = dbDev(x, y, k);
      else if (h.kind === 'phone') body = phoneDev(x, y, k);
      else if (h.kind === 'router') body = routerDev(x, y);
      else if (h.kind === 'cloud') body = cloudDev(x, y, rtl);
      else body = switchDev(x, y, k);
      s += '<g id="' + X + 'o-' + k + '" class="obj">' + body + '</g>';
    });
    s += '<g id="' + X + 'pkl"></g>' + badges(D, rtl);
    (D.tags || []).forEach(function (t) {
      var h = H[t.h];
      s += tag({ id: 't-' + t.h, cx: t.cx, cy: t.cy, name: nm(h), col: h.color, rows: h.rows, rtl: rtl, tx: P[t.h][0], dir: t.dir });
    });
    (D.plates || []).forEach(function (p) {
      var o = {}; for (var k in p) o[k] = p[k];
      o.text = p.h ? nm(H[p.h]) : (rtl ? p.text : (p.text_en || p.text));
      s += plate(o, rtl);
    });
    svg.innerHTML = s;
  }

  /* ---------- الحزم: مكعّباتٌ تحمل اسم أعلامها، وتتوالى بترتيبها في دورةٍ واحدة ---------- */
  function cube(col, big) { var z = big ? 1.9 : 1; return isoBox(0, 0, 10 * z, 10 * z, 7 * z, { t: shade(col, .5), l: col, r: shade(col, -.25), s: shade(col, -.35) }).svg; }
  function pill(col, txt, ck, lk, sg) {
    var ic = ck || lk || sg, tt = tw(txt, 9.5, 800, FE), w = 12 + tt + (ic ? 12 : 0), tx = ic ? 6 : 0;
    return '<g transform="translate(0,-22)"><rect x="' + f1(-w / 2) + '" y="-7.5" width="' + f1(w) + '" height="15" rx="7.5" fill="' + col + '" stroke="#fff" stroke-width="1.3"/>'
      + (ck ? cookie(-w / 2 + 8.5, 0, 4.6) : (lk || sg) ? '<g transform="translate(' + f1(-w / 2 + 8.5) + ',-.4)">' + (lk ? lockG('#fff') : penG('#fff')) + '</g>' : '')
      + '<text x="' + tx + '" y=".5" text-anchor="middle" dominant-baseline="central" direction="ltr" font-family="' + FE + '" font-size="9.5" font-weight="800" fill="#fff">' + esc(txt) + '</text></g>';
  }
  function flowPath(D, f) {
    var p = f.p.map(function (k) { return D.pos[k].slice(); });
    if (f.drop) p[p.length - 1] = lerp(p[p.length - 2], p[p.length - 1], f.drop);
    return p.map(function (q) { return [q[0], q[1] - 3]; });
  }
  function plen(p) { var L = 0; for (var i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return L; }
  function at(p, t) {
    var L = plen(p) * t;
    for (var i = 1; i < p.length; i++) { var d = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (L <= d) return lerp(p[i - 1], p[i], d ? L / d : 0); L -= d; }
    return p[p.length - 1];
  }
  function packets(D, st) {
    var red = reduced(), items = (st.flows || []).map(function (f) {
      var p = flowPath(D, f);
      return { f: f, p: p, T: Math.max(1.2, plen(p) / 85), d: Math.max(.1, f.d || .25) };
    });
    /* دورةٌ مشتركة: كلّ حزمةٍ تنتظر موعدها ثمّ تسير، فيتكرّر التتابع كلّه بترتيبه */
    var P = Math.max(st.period || 0, Math.round((items.reduce(function (m, it) { return Math.max(m, it.d + it.T); }, 0) + .9) * 10) / 10), low = '', high = '';
    /* المكعّب يمرّ تحت الأجهزة (يعبرها)، واسم أعلامه في طبقةٍ فوقها فيبقى مقروءاً، ولا يظهر إلا أثناء المسير */
    function anim(it, kt, op, body) {
      var t0 = it.d / P, t1 = (it.d + it.T) / P;
      return '<g opacity="0"><animate attributeName="opacity" values="0;0;' + op + ';' + op + ';0;0" keyTimes="' + kt.map(r4).join(';') + '" dur="' + P + 's" repeatCount="indefinite"/>'
        + '<animateMotion path="M' + it.p.map(function (q) { return f1(q[0]) + ',' + f1(q[1]); }).join(' L') + '" dur="' + P + 's" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;' + r4(t0) + ';' + r4(t1) + ';1"/>'
        + body + '</g>';
    }
    items.forEach(function (it, n) {
      var f = it.f, col = fc(f.c), op = f.faint ? .5 : 1, lab = f.label ? pill(col, f.label, f.ck, f.lk, f.sg) : '';
      if (red) {
        if (f.rm === false) return;
        var m = at(it.p, f.rm != null ? f.rm : items.length > 1 ? .3 + .4 * n / (items.length - 1) : .55), tr = '<g transform="translate(' + f1(m[0]) + ',' + f1(m[1]) + ')" opacity="' + op + '">';
        low += tr + cube(col, f.big) + '</g>'; if (lab) high += tr + lab + '</g>';
        return;
      }
      var t0 = it.d / P, t1 = (it.d + it.T) / P, e = .12 / P, span = t1 - t0, end = f.drop ? .72 : (f.pe || .86);
      low += anim(it, f.drop ? [0, t0, t0 + e, t0 + span * .8, t1, 1] : [0, t0, t0 + e, t1, t1 + e, 1], op, cube(col, f.big));
      if (lab) high += anim(it, [0, t0 + span * .08, t0 + span * .08 + e, t0 + span * end, t0 + span * end + e, 1], op, lab);
    });
    return { low: low, high: high, items: items, P: P };
  }

  /* ---------- الطابور عبر الزمن: من يشغل كلّ موقعٍ، ومتى يمتلئ ---------- */
  function timeline(st, items, n) {
    var Q = st.gauge || st.queue || {}, occ = [], ev = [];
    for (var i = 0; i < n; i++) occ.push((Q.init || [])[i] || '');
    (Q.ev || []).forEach(function (e) { ev.push({ t: e.f != null ? items[e.f].d + items[e.f].T : e.t, e: e }); });
    ev.sort(function (a, b) { return a.t - b.t; });
    var tl = occ.map(function (w) { return [[0, w]]; }), cnt = [[0, occ.filter(Boolean).length]];
    ev.forEach(function (x) {
      var e = x.e, k = e.slot;
      if (e.op === '+') { if (k == null) k = occ.indexOf(''); if (k < 0) return; occ[k] = e.who || 'M'; }
      else { if (k == null) k = occ.lastIndexOf(e.who || 'M'); if (k < 0) return; occ[k] = ''; }
      tl[k].push([x.t, occ[k]]); cnt.push([x.t, occ.filter(Boolean).length]);
    });
    return { tl: tl, cnt: cnt, fin: occ };
  }
  /* شفافيّةٌ متقطّعة تتبع جدولاً زمنياً [[ثانية، قيمة]]، في دورة الحزم نفسها */
  function discrete(el, steps, P, on) {
    if (!el) return;
    Array.prototype.slice.call(el.children).forEach(function (c) { if (c.tagName === 'animate') el.removeChild(c); });
    var kt = [], vs = [];
    steps.forEach(function (sp) {
      var v = on(sp[1]) ? 1 : 0, k = Math.min(.999, sp[0] / P);
      if (kt.length && Math.abs(kt[kt.length - 1] - k) < 1e-4) vs[vs.length - 1] = v;
      else { kt.push(k); vs.push(v); }
    });
    var K = [], V = [];
    vs.forEach(function (v, i) { if (!V.length || V[V.length - 1] !== v) { K.push(kt[i]); V.push(v); } });
    el.setAttribute('opacity', reduced() ? V[V.length - 1] : V[0]);
    if (V.length < 2 || reduced()) return;
    var an = document.createElementNS(NS, 'animate');
    an.setAttribute('attributeName', 'opacity'); an.setAttribute('calcMode', 'discrete');
    an.setAttribute('values', V.join(';')); an.setAttribute('keyTimes', K.map(r4).join(';'));
    an.setAttribute('dur', P + 's'); an.setAttribute('repeatCount', 'indefinite');
    el.appendChild(an);
  }

  /* ---------- أسهم الاتّجاه: على كلّ وصلةٍ تعبرها حزمة سهمٌ بلونها، وسهمان متجاوران للذهاب والإياب ----------
   * يبدأ السهم باهتاً، وحين تعبره حزمته يضيء ويندفع قليلاً ثمّ يستقرّ مضيئاً حتى نهاية الدورة، فيُعرف الاتّجاه والترتيب.
   * وعند تفضيل الحركة المخفّفة تظهر الأسهم كلّها مضيئةً ثابتة. */
  var DIM = .35, PUSH = .4;   /* شفافيّة السهم قبل حزمته، ومدّة اندفاعه بالثواني */
  var REACH = { token: 25, server: 42, 'switch': 27, router: 27, cloud: 35, db: 28, phone: 9 };
  function arrows(D, st, items, P) {
    var seen = {}, list = [], out = '', red = reduced();
    (st.flows || []).forEach(function (f, n) {
      if (f.faint) return;
      for (var i = 1; i < f.p.length; i++) {
        var k = f.p[i - 1] + '>' + f.p[i], d = i === f.p.length - 1 && f.drop ? f.drop : 0;
        /* d موضع الإسقاط إن وُجد، وthru: عبرت الوصلةَ حزمةٌ لم تُسقَط، فلها اللون */
        if (seen[k]) { if (d) seen[k].d = d; else if (!seen[k].thru) { seen[k].thru = true; seen[k].c = fc(f.c); seen[k].by = []; } if (!d || !seen[k].thru) seen[k].by.push([n, i]); continue; }
        list.push(seen[k] = { a: f.p[i - 1], b: f.p[i], c: fc(f.c), d: d, thru: !d, by: [[n, i]] });
      }
    });
    list.forEach(function (o) {
      var p = D.pos[o.a], q = D.pos[o.b], dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L,
          /* المبدّل مستطيل، فمداه أطول على محور طوله */
          reach = function (k) { var kd = D.hosts[k].kind; return kd === 'switch' && dx * dy > 0 ? 36 : REACH[kd] || 26; },
          ra = reach(o.a), rb = L - reach(o.b), m = (ra + rb) / 2, two = seen[o.b + '>' + o.a];
      /* علامة ✕ على الوصلة: السهم قبلها، أو بعدها إن عبرت حزمةٌ أخرى وكان ما بعدها أوسع؛ فإن ضاق المكان كفت العلامة */
      var xd = o.d ? L * o.d : two && two.d ? L - L * two.d : 0;
      if (xd) {
        var x0 = xd - 9, x1 = xd + 9;
        if ((o.thru || !o.d) && rb - x1 > x0 - ra) { ra = x1; } else rb = x0;
        if (rb - ra < 5) return;
        m = (ra + rb) / 2;
      }
      /* كلّ اتّجاهٍ عن يمين مسيره، فلا يتراكب السهمان */
      var off = two ? 6.5 : 0, k = two ? 1.1 : 1.3, x = p[0] + ux * m - uy * off, y = p[1] + uy * m + ux * off;
      /* لحظات عبور حزم هذا السهم: ما قطعته الحزمة حتى موضعه، وبعده بقليلٍ لينكشف من تحت مكعّبها */
      var ts = o.by.map(function (h) {
        var it = items[h[0]];
        return it.d + (plen(it.p.slice(0, h[1])) + m) / plen(it.p) * it.T + .13;
      }).sort(function (a, b) { return a - b; }).filter(function (t, i, all) { return t + PUSH < P && (!i || t - all[i - 1] > PUSH + .1); });
      var an = '', mv = '';
      if (!red && ts.length) {
        var kt = [0], vs = ['0 0'];
        ts.forEach(function (t) { kt.push(t / P, (t + PUSH * .4) / P, (t + PUSH) / P); vs.push('0 0', '5 0', '0 0'); });
        kt.push(1); vs.push('0 0');
        an = '<animate attributeName="opacity" values="' + DIM + ';' + DIM + ';1;1" keyTimes="0;' + r4(ts[0] / P) + ';' + r4((ts[0] + .12) / P) + ';1" dur="' + P + 's" repeatCount="indefinite"/>';
        mv = '<animateTransform attributeName="transform" type="translate" values="' + vs.join(';') + '" keyTimes="' + kt.map(r4).join(';') + '" dur="' + P + 's" repeatCount="indefinite"/>';
      }
      out += '<g transform="translate(' + f1(x) + ',' + f1(y) + ') rotate(' + f1(Math.atan2(dy, dx) * 180 / Math.PI) + ')"' + (an ? ' opacity="' + DIM + '"' : '') + '>' + an
        + '<g>' + mv + '<path class="dir" d="M-4.6,-4.6 L5.4,0 L-4.6,4.6 L-2.4,0 Z" transform="scale(' + k + ')" fill="' + o.c + '" stroke="#fff" stroke-width="3" stroke-linejoin="round" paint-order="stroke"/></g></g>';
    });
    return out;
  }

  /* ---------- تطبيق الخطوة على المشهد ---------- */
  function apply(svg, D, st) {
    X = svg.__pre || X;
    function q(id) { return svg.querySelector('#' + X + id); }
    var red = reduced();
    var hide = st.hide || [], pkeys = Object.keys(D.pills || {});
    Object.keys(D.pos).forEach(function (k) {
      var dim = (st.dim || []).indexOf(k) >= 0, gone = hide.indexOf(k) >= 0;
      ['o-', 't-', 'cb-'].forEach(function (pre) { var el = q(pre + k); if (!el) return; if (pre !== 'cb-') el.classList.toggle('dim', dim && !gone); el.classList.toggle('gone', gone); });
    });
    ['clock', 'full', 'noack', 'okA', 'cookie'].concat(pkeys).forEach(function (b) { var el = q('b-' + b); if (el) el.classList.toggle('on', (st.badges || []).indexOf(b) >= 0); });
    /* def: true للخادم كما في المشاهد السابقة، أو مصفوفة مفاتيح الأجهزة المحميّة في هذه الخطوة */
    var defs = Array.isArray(st.def) ? st.def : [];
    var sd = q('sv-def'); if (sd) sd.classList.toggle('on', !!st.def && !Array.isArray(st.def));
    Object.keys(D.pos).forEach(function (k) { var el = q('def-' + k); if (el) el.classList.toggle('on', defs.indexOf(k) >= 0); });
    /* إبراز الكابلات: لون الحزمة الأولى التي تعبره، أو لونٌ محايد تحدّده الخطوة */
    var cab = {};
    var hub = D.hub || 'S';
    (st.flows || []).forEach(function (f) {
      if (f.faint) return;
      f.p.forEach(function (k) { if (k !== hub && !cab[k] && hide.indexOf(k) < 0) cab[k] = (st.cables && st.cables[k]) || st.cable || f.c; });
    });
    Object.keys(D.pos).forEach(function (k) {
      var el = q('ch-' + k); if (!el) return;
      el.classList.toggle('on', !!cab[k]);
      if (cab[k]) el.setAttribute('stroke', fc(cab[k]));
    });
    var pk = packets(D, st), P = pk.P, items = pk.items;
    q('dir').innerHTML = arrows(D, st, items, P);
    q('pk').innerHTML = pk.low;
    q('pkl').innerHTML = pk.high;
    /* الطابور: لون كلّ موقعٍ بحسب شاغله عبر الدورة، وشارة الامتلاء */
    if (D.queue) {
      var n = D.queue.size || 5, tm = timeline(st, items, n);
      for (var i = 0; i < n; i++) Object.keys(QCOL).forEach(function (w) { discrete(q('q' + i + w), tm.tl[i], P, function (v) { return v === w; }); });
      discrete(q('b-full-a'), tm.cnt, P, function (v) { return v >= n; });
    }
    /* علامة الإسقاط: تظهر حيث تتوقّف الحزمة، لحظة إسقاطها */
    var drops = {}, dh = '';
    items.forEach(function (it) {
      if (!it.f.drop) return;
      var e = it.p[it.p.length - 1], key = f1(e[0]) + ',' + f1(e[1]), td = it.d + it.T;
      if (!drops[key] || drops[key].t > td) drops[key] = { e: e, t: td };
    });
    Object.keys(drops).forEach(function (k) {
      var o = drops[k], x = o.e[0], y = o.e[1];
      dh += '<g transform="translate(' + f1(x) + ',' + f1(y) + ')"><g opacity="' + (red ? 1 : 0) + '">'
        + (red ? '' : '<animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;' + r4(Math.min(.999, o.t / P)) + '" dur="' + P + 's" repeatCount="indefinite"/>')
        + '<circle r="8" fill="#DC2626" stroke="#fff" stroke-width="1.6" filter="' + U('tag') + '"/><path d="M-3,-3 L3,3 M3,-3 L-3,3" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g></g>';
    });
    q('b-drop').innerHTML = dh;
    /* نبضة الكوكي: حلقةٌ حول الخادم لحظة يحسب كوكي لحزمةٍ واصلة بدل أن يحجز لها */
    var ph = '', bp = (D.badgePos || {}).pulse;
    if (bp && !red) items.forEach(function (it) {
      if (!it.f.pulse) return;
      var t0 = Math.min(.95, (it.d + it.T) / P), w = Math.min(.999 - t0, .9 / P), kt = '0;' + r4(t0) + ';' + r4(t0 + .01) + ';' + r4(t0 + w) + ';1';
      ph += '<ellipse cx="' + bp[0] + '" cy="' + bp[1] + '" rx="24" ry="12" fill="none" stroke="#14B8A6" stroke-width="2.4" opacity="0">'
        + '<animate attributeName="opacity" values="0;0;.95;0;0" keyTimes="' + kt + '" dur="' + P + 's" repeatCount="indefinite"/>'
        + '<animate attributeName="rx" values="24;24;24;40;40" keyTimes="' + kt + '" dur="' + P + 's" repeatCount="indefinite"/>'
        + '<animate attributeName="ry" values="12;12;12;20;20" keyTimes="' + kt + '" dur="' + P + 's" repeatCount="indefinite"/></ellipse>';
    });
    /* نبضة الحساب المحلّي: حلقةٌ حول الشخصية لحظة تحسب شيئاً لا يغادر جهازها */
    if (!red) (st.pulses || []).forEach(function (pu) {
      var o = D.pos[pu.h], tt = typeof pu.t === 'number' ? pu.t : (pu.t && items[pu.t.f] ? items[pu.t.f].d + items[pu.t.f].T : 0);
      if (!o) return;
      var t0 = Math.min(.95, tt / P), w = Math.min(.999 - t0, 1.1 / P), kt = '0;' + r4(t0) + ';' + r4(t0 + .01) + ';' + r4(t0 + w) + ';1';
      ph += '<ellipse cx="' + o[0] + '" cy="' + (o[1] - 4) + '" rx="26" ry="13" fill="none" stroke="' + fc(pu.c || 'amber') + '" stroke-width="2.4" opacity="0">'
        + '<animate attributeName="opacity" values="0;0;.95;0;0" keyTimes="' + kt + '" dur="' + P + 's" repeatCount="indefinite"/>'
        + '<animate attributeName="rx" values="26;26;26;44;44" keyTimes="' + kt + '" dur="' + P + 's" repeatCount="indefinite"/>'
        + '<animate attributeName="ry" values="13;13;13;22;22" keyTimes="' + kt + '" dur="' + P + 's" repeatCount="indefinite"/></ellipse>';
    });
    q('b-pulse').innerHTML = ph;
    /* شارات القيم تظهر في لحظتها من الدورة: حين تصل حزمةٌ بعينها أو بعد ثوانٍ محدّدة */
    pkeys.forEach(function (k) {
      var el = q('b-' + k + '-a'), at = (st.at || {})[k];
      if (!el) return;
      var tt = at == null ? null : typeof at === 'number' ? at : (items[at.f] ? items[at.f].d + items[at.f].T : null);
      discrete(el, tt == null ? [[0, 1]] : [[0, 0], [tt, 1]], P, function (v) { return v === 1; });
    });
    /* علامة النجاح: حين تصل ACK أليس ويُبنى الاتصال */
    if (st.okAt != null && items[st.okAt]) discrete(q('b-okA-a'), [[0, 0], [items[st.okAt].d + items[st.okAt].T, 1]], P, function (v) { return v === 1; });
    try { svg.setCurrentTime(0); } catch (e) {}
    return { P: P };
  }

  /* صورةٌ مستقلّة لشخصيةٍ على قرصها؛ يرسمها محرّك النماذج (models/) فتبقى الشخصيات واحدةً في التطبيق */
  function charSVG(k) {
    var px = X, pt = TINT, s; X = 'c-'; TINT = {};
    s = '<svg xmlns="' + NS + '" width="256" height="352" viewBox="-32 -72 64 88">' + defs([k]) + token(k, 0, 0) + '</svg>';
    X = px; TINT = pt; return s;
  }

  return { build: build, apply: apply, esc: esc, charSVG: charSVG };
})();

/* ============================================================================
 * مشغّل المشهد داخل الدرس: رأس الخطوة، المشهد، الشرح، الحالة، البطاقتان، سؤال التوقّع،
 * وأزرار تنقّلٍ تلتصق بأسفل الشاشة فلا يغيب المشهد عن النظر.
 * ==========================================================================*/
var SceneUI = (function () {
  'use strict';
  var CK = '<svg class="ck" viewBox="-8 -8 16 16" aria-hidden="true"><circle r="7" fill="#E3A857" stroke="#A86B2D" stroke-width="1.3"/><circle cx="-2.6" cy="-2.4" r="1.3" fill="#5B3416"/><circle cx="2.5" cy="-1.4" r="1.1" fill="#5B3416"/><circle cx="-.4" cy="2.7" r="1.2" fill="#5B3416"/><circle cx="3.2" cy="3" r=".9" fill="#5B3416"/></svg>';
  var CH = {
    ar: { step: function (i, n) { return 'الخطوة ' + (i + 1) + ' من ' + n; }, prev: '→ السابق', next: 'التالي ←', done: 'تمّ ✓', replay: 'أعِد الخطوة',
      predict: 'توقّع قبل أن تتقدّم', right: '✓ صحيح. ', wrong: '✗ ليس تماماً. ', hdr: 'ترويسة الحزمة', arrow: ' ← ', src: 'المصدر', dst: 'الوجهة', flags: 'الأعلام',
      seq: 'رقم التسلسل <bdi>Seq</bdi>', ack: 'رقم الإقرار <bdi>Ack</bdi>', notset: 'غير مُفعَّل', note: 'ملاحظة', spoofed: 'منتحَل', cookie: 'كوكي',
      queue: 'طابور أنصاف الاتصالات', at: 'لدى الخادم', empty: 'فارغ', of: function (n, m) { return n + ' من ' + m; }, about: 'عن هذا المشهد',
      know: 'ما يعرفه كلّ طرف', klg: 'المظلَّل سرٌّ لا يغادر صاحبه، و«؟» ما لا يستطيع حسابه، و«—» ما لم يصله.', q: '؟' },
    en: { step: function (i, n) { return 'Step ' + (i + 1) + ' of ' + n; }, prev: '← Back', next: 'Next →', done: 'Done ✓', replay: 'Replay step',
      predict: 'Predict before you advance', right: '✓ Right. ', wrong: '✗ Not quite. ', hdr: 'Packet header', arrow: ' → ', src: 'Source', dst: 'Destination', flags: 'Flags',
      seq: 'Seq number', ack: 'Ack number', notset: 'not set', note: 'Note', spoofed: 'spoofed', cookie: 'cookie',
      queue: 'Half-open queue', at: 'on the server', empty: 'empty', of: function (n, m) { return n + ' of ' + m; }, about: 'About this scene',
      know: 'Who knows what', klg: 'Shaded values are secrets that never leave their owner; “?” is what that party cannot compute; “—” is what has not reached them.', q: '?' }
  };
  /* الفاصلة بين رقمين (51,200) جزءٌ من العدد فلا تقسمه */
  var ISL = /[A-Za-z0-9…⁰¹²³⁴⁵⁶⁷⁸⁹ᵃᵇᵐ₀₁₂₃₄₅₆₇₈₉](?:(?:[A-Za-z0-9….:\/_\-–·→↔=+−×⁰¹²³⁴⁵⁶⁷⁸⁹ᵃᵇᵐ₀₁₂₃₄₅₆₇₈₉ ?]|,(?=\d))*[A-Za-z0-9…⁰¹²³⁴⁵⁶⁷⁸⁹ᵃᵇᵐ₀₁₂₃₄₅₆₇₈₉?])?/g;
  var LK = '<svg class="lk" viewBox="-4 -4.6 8 9" aria-hidden="true"><rect x="-3" y="-.6" width="6" height="4.4" rx=".9" fill="#B45309"/><path d="M-1.8,-.6 V-2 A1.8,1.8 0 0 1 1.8,-2 V-.6" fill="none" stroke="#B45309" stroke-width="1.3"/></svg>';
  var seq = 0;
  var esc = SC.esc;
  /* topBar: محدِّد الشريط العلويّ الملتصق في التطبيق المضيف؛ يبقى المشهد كاملاً تحته وفوق أزرار التنقّل */
  var CFG = { topBar: '#view-module .tabs', store: true };
  function config(o) { for (var k in o) CFG[k] = o[k]; }
  function reduced() { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } }

  function placeholder(key, d) { return '<section class="scn" data-scene="' + esc(d.scene) + '" data-key="' + esc(key) + '"></section>'; }
  function mountAll(root) {
    if (!root) return;
    Array.prototype.forEach.call(root.querySelectorAll('.scn[data-scene]'), function (el) {
      var D = SCENES[el.getAttribute('data-scene')];
      if (D && !el.__scn) mount(el, D);
    });
  }

  function mount(el, D) {
    var L = (window.state && state.language === 'en') ? 'en' : 'ar', c = CH[L], N = D.steps.length, cur = 0, pre = 'scn' + (++seq) + '-';
    el.__scn = true;
    el.setAttribute('dir', L === 'ar' ? 'rtl' : 'ltr'); el.setAttribute('lang', L);
    function t(o, k) { return (L === 'en' && o[k + '_en'] != null) ? o[k + '_en'] : o[k]; }
    /* المقطع اللاتيني معزول، ومسافاته غير قابلة للكسر فلا ينقسم على سطرين */
    function iso(s) { return (L === 'ar' && s) ? String(s).replace(ISL, function (m) { return '\u2066' + m.replace(/ /g, '\u00A0').replace(/[–\/-]/g, '\u2060$&\u2060') + '\u2069'; }) : s; }
    var host = function (k) { return D.hosts[k]; };
    var ep = function (x) { return typeof x === 'string' ? host(x).rows.map(function (r) { return r[1]; }).join(':') : x.ep; };
    var nameOf = function (x) { return typeof x === 'string' ? t(host(x), 'name') : t(x, 'name'); };
    var notes = (D.notes || []).map(function (sec) {
      return '<h5>' + esc(t(sec, 'h')) + '</h5><ul>' + sec.items.map(function (it) { return '<li>' + esc(iso(t(it, 't'))) + '</li>'; }).join('') + '</ul>';
    }).join('');
    el.innerHTML = '<div class="diagram-title scn-name">📊 ' + esc(t(D, 'title')) + '</div>'
      + (D.lead ? '<p class="scn-lead">' + esc(iso(t(D, 'lead'))) + '</p>' : '')
      + '<div class="scn-ph"><div class="scn-count"></div><h4 class="scn-title"></h4><div class="scn-prog" aria-hidden="true"></div></div>'
      + '<div class="scn-fig"><svg class="scn-svg" viewBox="0 20 400 332" role="img" aria-labelledby="' + pre + 'title ' + pre + 'cap" xmlns="http://www.w3.org/2000/svg"></svg></div>'
      + '<p class="scn-cap" id="' + pre + 'cap" aria-live="polite"></p>'
      + '<div class="scn-chips" aria-live="polite"></div>'
      + '<div class="scn-cards"></div>'
      + '<div class="scn-pq"></div>'
      + '<div class="scn-nav"><button type="button" class="scn-prev">' + c.prev + '</button>'
        + '<div class="scn-mid"><span class="scn-ct"></span><button type="button" class="scn-rep" title="' + c.replay + '" aria-label="' + c.replay + '">↻</button></div>'
        + '<button type="button" class="scn-next">' + c.next + '</button></div>'
      + (notes ? '<details class="scn-notes"><summary>' + c.about + '</summary><div class="scn-notes-b">' + notes + '</div></details>' : '');
    el.querySelector('.scn-title').id = pre + 'title';
    var $ = function (s) { return el.querySelector(s); }, svg = $('.scn-svg');

    function segCard(g) {
      var hl = g.hl || [], ch = function (k) { return hl.indexOf(k) >= 0 ? ' chg' : ''; };
      var flags = ['SYN', 'ACK', 'FIN', 'RST'].map(function (f) { return '<span class="fl' + (g.flags.indexOf(f) >= 0 ? ' on' + ch(f) : '') + '">' + f + '</span>'; }).join('');
      var end = function (k, x) { return '<span class="addr' + ch(k) + '">' + esc(ep(x)) + '</span>' + (typeof x !== 'string' && x.spoof ? '<span class="spf">' + c.spoofed + '</span>' : ''); };
      var val = function (k, v) {
        if (v == null) return '<span class="nil">— ' + c.notset + '</span>';
        if (k === 'seq' && g.cookie) return '<span class="ckv">' + CK + '<span class="addr' + ch(k) + '">' + esc(v) + '</span></span><span class="gl">' + esc(D.words ? t(D.words, 'cookie') : c.cookie) + '</span>';
        return '<span class="addr' + ch(k) + '">' + esc(v) + '</span>';
      };
      var sender = g.by || g.src, sh = typeof sender === 'string' ? host(sender) : host('V');
      var card1 = '<div class="ac"><div class="ac-h"><i style="background:' + (sh.color || '#1F3864') + '"></i>' + c.hdr
        + ' <small>' + esc(nameOf(sender)) + c.arrow + esc(nameOf(g.dst)) + '</small></div><table><tbody>'
        + '<tr><th>' + c.src + '</th><td>' + end('src', g.src) + '</td></tr>'
        + '<tr><th>' + c.dst + '</th><td>' + end('dst', g.dst) + '</td></tr>'
        + '<tr><th>' + c.flags + '</th><td>' + flags + '</td></tr>'
        + '<tr><th>' + c.seq + '</th><td>' + val('seq', g.seq) + '</td></tr>'
        + '<tr><th>' + c.ack + '</th><td>' + val('ack', g.ack) + '</td></tr>'
        + (g.note ? '<tr><th>' + c.note + '</th><td><span class="gl">' + esc(iso(t(g, 'note'))) + '</span></td></tr>' : '')
        + '</tbody></table></div>';
      return card1;
    }
    function queueCard(Q) {
      var rows = Q.rows || [], size = (D.queue && D.queue.size) || 5;
      var body = rows.length ? rows.map(function (r, i) {
        return '<tr><th><i class="sq ' + (r.who || 'M') + '"></i>' + (i + 1) + '</th><td>'
          + (r.old ? '<s class="addr">' + esc(r.old) + '</s>' : '') + '<span class="addr' + (r.old ? ' chg' : '') + '">' + esc(r.ep) + '</span></td>'
          + '<td><span class="qs q-' + (r.t || r.who || 'M') + '">' + esc(iso(t(r, 's'))) + '</span></td></tr>';
      }).join('') : '<tr><td colspan="3"><span class="nil">' + c.empty + '</span></td></tr>';
      var icon = function (r) { return r.t === 'ck' ? CK : '<span class="xi ' + r.t + '">' + (r.t === 'bad' ? '✕' : r.t === 'ok' ? '✓' : '–') + '</span>'; };
      var extra = (Q.extra || []).map(function (r) {
        return '<tr class="xr"><th>' + icon(r) + '</th><td><span class="addr">' + esc(r.ep) + '</span></td><td><span class="qs q-' + r.t + '">' + esc(iso(t(r, 's'))) + '</span></td></tr>';
      }).join('');
      var slots = ''; for (var i = 0; i < size; i++) slots += '<i class="' + (rows[i] ? (rows[i].who || 'M') : '') + '"></i>';
      var card2 = '<div class="ac qc"><div class="ac-h"><i style="background:#B91C1C"></i>' + esc(D.words ? t(D.words, 'queue') : c.queue) + ' <small>' + c.at + '</small></div><table><tbody>'
        + body + extra + '</tbody></table>'
        + '<div class="blg"><span class="slots" aria-hidden="true">' + slots + '</span><span><b>' + c.of(rows.length, size) + '</b> · ' + esc(t(Q, 'note')) + '</span></div></div>';
      return card2;
    }
    /* رياضياتٌ تُكتب من اليسار: ^x أو ^{xy} أسٌّ مرفوع، و\n سطرٌ جديد */
    function fmt(v) { return esc(v).replace(/\^\{([^}]*)\}|\^([A-Za-z0-9]+)/g, function (m, p, r) { return '<sup>' + (p || r) + '</sup>'; }).replace(/\n/g, '<br>'); }
    function dot(k) { var h = D.hosts[k]; return '<i class="dot" style="background:' + ((h && h.color) || '#1F3864') + '"></i>'; }
    /* بطاقة الحساب: من يحسب، وماذا يحسب، أو جملةٌ قصيرة */
    function calcCard(C) {
      var rows = (C.rows || []).map(function (r) {
        var th = r.who ? '<span class="who">' + dot(r.who) + esc(nameOf(r.who)) + '</span>' : esc(t(r, 'k'));
        var td = r.v != null ? '<span class="mth' + (r.hl ? ' chg' : '') + '">' + fmt(r.v) + '</span>' : '<span class="tx">' + esc(iso(t(r, 'x'))) + '</span>';
        return '<tr><th>' + th + '</th><td>' + td + '</td></tr>';
      }).join('');
      return '<div class="ac cc"><div class="ac-h"><i style="background:' + (C.col || '#1F3864') + '"></i>' + esc(t(C, 'h')) + (C.sub ? ' <small>' + esc(t(C, 'sub')) + '</small>' : '') + '</div><table><tbody>' + rows
        + (C.note ? '<tr><th></th><td><span class="gl">' + esc(iso(t(C, 'note'))) + '</span></td></tr>' : '') + '</tbody></table></div>';
    }
    /* بطاقة المعرفة: صفوفٌ للقيم وأعمدةٌ للأطراف؛ *سرّ، +جديد في هذه الخطوة، ? يتعذّر حسابه */
    function knowCard(K) {
      var head = '<tr><th></th>' + K.cols.map(function (k) { return '<th>' + dot(k) + esc(nameOf(k)) + '</th>'; }).join('') + '</tr>';
      var cell = function (x) {
        if (x == null || x === '') return '<span class="kn">—</span>';
        var o = typeof x === 'string' ? { v: x } : x, v = o.v, nw = false, sec = false;
        if (v === '?') return '<span class="kq">' + c.q + '</span>';
        if (v.charAt(0) === '+') { nw = true; v = v.slice(1); }
        if (v.charAt(0) === '*') { sec = true; v = v.slice(1); }
        if (v === '✓' || v === '✗') return '<span class="' + (v === '✓' ? 'kok' : 'kno') + (nw ? ' chg' : '') + '">' + v + '</span>' + (o.n ? '<span class="kn2">' + esc(iso(t(o, 'n'))) + '</span>' : '');
        return '<span class="kv' + (sec ? ' sec' : '') + (nw ? ' chg' : '') + '">' + (sec ? LK : '') + fmt(v) + '</span>' + (o.n ? '<span class="kn2">' + esc(iso(t(o, 'n'))) + '</span>' : '');
      };
      var body = K.rows.map(function (r) {
        return '<tr><th>' + (r.s ? '<b class="sym">' + esc(r.s) + '</b><wbr>' : '') + '<span class="kl">' + esc(iso(t(r, 'k'))) + '</span></th>'
          + r.c.map(function (x) { return '<td>' + cell(x) + '</td>'; }).join('') + '</tr>';
      }).join('');
      return '<div class="ac kc"><div class="ac-h"><i style="background:#7C3AED"></i>' + (K.h ? esc(t(K, 'h')) : c.know) + '</div><table><thead>' + head + '</thead><tbody>' + body + '</tbody></table>'
        + '<div class="blg">' + esc(iso(K.foot ? t(K, 'foot') : c.klg)) + '</div></div>';
    }
    function cards(st) {
      var one = st.seg ? segCard(st.seg) : st.calc ? calcCard(st.calc) : '', two = st.queue ? queueCard(st.queue) : st.know ? knowCard(st.know) : '';
      $('.scn-cards').innerHTML = one + two;
    }
    function chips(st) {
      $('.scn-chips').innerHTML = (st.state || []).map(function (s) { return '<span class="chip ' + s.t + '"><i></i>' + esc(iso(t(s, 'k'))) + ': <b>' + esc(iso(t(s, 'v'))) + '</b></span>'; }).join('');
    }
    function predict(st) {
      var box = $('.scn-pq'), p = st.predict;
      if (!p) { box.hidden = true; box.innerHTML = ''; return; }
      box.hidden = false;
      var dr = L === 'ar' ? 'rtl' : 'ltr';
      box.innerHTML = '<div class="pq-t">' + c.predict + '</div><div class="pq-q" dir="' + dr + '">' + esc(iso(t(p, 'q'))) + '</div><div class="pq-o">'
        + p.opts.map(function (o, k) { return '<button type="button" dir="' + dr + '" data-k="' + k + '">' + esc(iso(t(o, 't'))) + '</button>'; }).join('') + '</div><div class="pq-w" dir="' + dr + '" aria-live="polite"></div>';
      Array.prototype.forEach.call(box.querySelectorAll('.pq-o button'), function (b) {
        b.addEventListener('click', function () {
          var k = +b.getAttribute('data-k'), ok = !!p.opts[k].ok;
          Array.prototype.forEach.call(box.querySelectorAll('.pq-o button'), function (x, j) { x.disabled = true; if (p.opts[j].ok) x.classList.add('right'); });
          if (!ok) b.classList.add('wrong');
          box.querySelector('.pq-w').textContent = (ok ? c.right : c.wrong) + iso(t(p, 'why'));
          var nx = $('.scn-next'); nx.classList.remove('nudge'); void nx.offsetWidth; nx.classList.add('nudge');
        });
      });
    }
    /* إن لم يكن المشهد ظاهراً كاملاً بين شريط التبويبات الملتصق وأزرار التنقّل، يُعاد إلى النظر ثمّ تبدأ حركته من أوّلها */
    function keepInView() {
      var top = 0, tabs = CFG.topBar ? document.querySelector(CFG.topBar) : null;
      if (tabs) { var cs = getComputedStyle(tabs); if (cs.position === 'sticky' || cs.position === 'fixed') top = Math.max(0, tabs.getBoundingClientRect().bottom); }
      var head = $('.scn-ph').getBoundingClientRect(), fig = $('.scn-fig').getBoundingClientRect(), navTop = $('.scn-nav').getBoundingClientRect().top;
      if (head.top >= top - 2 && fig.bottom <= navTop + 2) return;
      try { window.scrollBy({ top: head.top - top - 8, behavior: reduced() ? 'auto' : 'smooth' }); } catch (e) { window.scrollBy(0, head.top - top - 8); }
      var done = false;
      var restart = function () { if (done) return; done = true; document.removeEventListener('scrollend', restart); try { svg.setCurrentTime(0); } catch (e) {} };
      document.addEventListener('scrollend', restart);
      setTimeout(restart, 700);
    }
    function show(i, user) {
      cur = Math.max(0, Math.min(N - 1, i));
      var st = D.steps[cur];
      $('.scn-count').textContent = c.step(cur, N);
      $('.scn-title').textContent = t(st, 'title');
      var prog = $('.scn-prog'), ph = '';
      prog.style.gridTemplateColumns = 'repeat(' + N + ',minmax(0,1fr))';
      for (var k = 0; k < N; k++) ph += '<i class="' + (k < cur ? 'on' : k === cur ? 'cur' : '') + '"></i>';
      prog.innerHTML = ph;
      SC.apply(svg, D, st);
      $('.scn-cap').textContent = iso(t(st, 'caption'));
      chips(st); cards(st); predict(st);
      $('.scn-prev').disabled = cur === 0;
      $('.scn-next').disabled = cur === N - 1;
      $('.scn-next').textContent = cur === N - 1 ? c.done : c.next;
      $('.scn-ct').textContent = (cur + 1) + ' / ' + N;
      if (user) keepInView();
      if (CFG.store) try { localStorage.setItem('scn:' + (D.id || el.getAttribute('data-scene')) + ':step', String(cur)); } catch (e) {}
    }
    SC.build(svg, D, L, pre);
    var saved = 0;
    if (CFG.store) try { saved = +localStorage.getItem('scn:' + (D.id || el.getAttribute('data-scene')) + ':step') || 0; } catch (e) {}
    show(saved);
    /* الأسهم: في العربية يتقدّم السهم الأيسر، وفي الإنجليزية الأيمن؛ يكفي أن يكون التركيز داخل المشهد */
    if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
    el.addEventListener('keydown', function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || !el.__scn) return;
      var tg = e.target && e.target.tagName;
      if (tg === 'INPUT' || tg === 'TEXTAREA' || tg === 'SELECT') return;
      var fwd = L === 'ar' ? 'ArrowLeft' : 'ArrowRight', bwd = L === 'ar' ? 'ArrowRight' : 'ArrowLeft';
      if (e.key === fwd && cur < N - 1) { e.preventDefault(); show(cur + 1, true); }
      else if (e.key === bwd && cur > 0) { e.preventDefault(); show(cur - 1, true); }
    });
    /* تتيح للصفحة المضيفة حفظ موضع القارئ واستعادته */
    el.__scnShow = function (i) { show(i); }; el.__scnCur = function () { return cur; };
    $('.scn-prev').addEventListener('click', function () { show(cur - 1, true); });
    $('.scn-next').addEventListener('click', function () { show(cur + 1, true); });
    $('.scn-rep').addEventListener('click', function () { SC.apply(svg, D, D.steps[cur]); keepInView(); });
  }

  return { placeholder: placeholder, mountAll: mountAll, config: config };
})();
