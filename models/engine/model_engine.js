/* ============================================================================
 * النماذج التفاعلية (Models): مجسّماتٌ ثلاثية الأبعاد يجرّب فيها الطالب بيده فيرى نتيجة اختياره
 * M3: محرّكٌ ثلاثيّ الأبعاد بإسقاطٍ متعامد على Canvas، بلا مكتباتٍ خارجية ولا طلبات شبكة.
 * ModelUI: بطاقة النموذج في الدرس: المسرح، وأدوات التحكّم، وسطر النتيجة، ومصدر المحتوى من الكتاب.
 * كلّ نموذجٍ ملفٌّ مستقلّ في models/ يسجّل نفسه في MODELS، ويرسم بأوامر المحرّك في كلّ إطار.
 * لا يُرسم إطارٌ إلا عند الحركة أو السحب، ومن فضّل الحركة المخفّفة يرى الحالة النهائية مباشرةً.
 * ==========================================================================*/
var MODELS = window.MODELS || {};
var M3 = (function () {
  'use strict';
  var FA = "Tajawal,Cairo,'Segoe UI',Tahoma,sans-serif", FE = "Outfit,'Segoe UI',Tahoma,sans-serif";
  /* ألوان الكتاب الثابتة */
  var C = { ink: '#1B365D', navy: '#274B7D', teal: '#16938F', amber: '#F2A900', crimson: '#B3232B', cream: '#F4E7CB', grey: '#A7B1BC', paper: '#F3F7FC', slab: '#DCE6F2' };
  function reduced() { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } }

  /* ---------- الألوان والإضاءة ---------- */
  var RGB = {};
  function rgb(c) { if (!RGB[c]) { var n = parseInt(c.slice(1), 16); RGB[c] = [n >> 16, (n >> 8) & 255, n & 255]; } return RGB[c]; }
  function mix(a, b, t) {
    var p = rgb(a), q = rgb(b), r = Math.round(p[0] + (q[0] - p[0]) * t), g = Math.round(p[1] + (q[1] - p[1]) * t), l = Math.round(p[2] + (q[2] - p[2]) * t);
    return '#' + ((1 << 24) + (r << 16) + (g << 8) + l).toString(16).slice(1);
  }
  function rgba(c, a) { var p = rgb(c); return 'rgba(' + p[0] + ',' + p[1] + ',' + p[2] + ',' + a + ')'; }
  var LT = [-0.36, -0.46, 0.81];   /* الضوء من يسار الناظر وأعلاه، ثابتٌ معه، فيتبدّل الظلّ حين يُدار المجسّم */
  function tone(c, n) {
    var v = (n[0] * LT[0] + n[1] * LT[1] + n[2] * LT[2] - .4) * .85;
    return v >= 0 ? mix(c, '#FFFFFF', Math.min(.4, v)) : mix(c, '#0A1B36', Math.min(.4, -v));
  }

  /* ---------- أشكالٌ جاهزة: مضلّعاتٌ محدّبة على الأرض، عكس عقارب الساعة ---------- */
  function rrect(w, d, r, seg) {
    var p = [], x = w / 2 - r, y = d / 2 - r, n = seg || Math.max(4, Math.round(r / 2.6));
    [[x, -y, -90], [x, y, 0], [-x, y, 90], [-x, -y, 180]].forEach(function (c) {
      for (var i = 0; i <= n; i++) { var a = (c[2] + 90 * i / n) * Math.PI / 180; p.push([c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)]); }
    });
    return p;
  }
  function circle(r, n) { var p = [], m = n || 40; for (var i = 0; i < m; i++) { var a = i / m * Math.PI * 2; p.push([r * Math.cos(a), r * Math.sin(a)]); } return p; }
  /* مضلّعٌ محدّب بزوايا مدوّرة من رؤوسه */
  function rpoly(v, r, seg) {
    var out = [], n = v.length, m = seg || 6;
    v.forEach(function (p, i) {
      var a = v[(i + n - 1) % n], b = v[(i + 1) % n], ua = unit(a, p), ub = unit(b, p), half = Math.acos(ua[0] * ub[0] + ua[1] * ub[1]) / 2, d = r / Math.tan(half),
          p1 = [p[0] + ua[0] * d, p[1] + ua[1] * d], p2 = [p[0] + ub[0] * d, p[1] + ub[1] * d];
      for (var k = 0; k <= m; k++) { var t = k / m; out.push([(1 - t) * (1 - t) * p1[0] + 2 * t * (1 - t) * p[0] + t * t * p2[0], (1 - t) * (1 - t) * p1[1] + 2 * t * (1 - t) * p[1] + t * t * p2[1]]); }
    });
    return out;
    function unit(q, o) { var x = q[0] - o[0], y = q[1] - o[1], l = Math.hypot(x, y); return [x / l, y / l]; }
  }

  var EASE = {
    io: function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; },
    out: function (t) { return 1 - Math.pow(1 - t, 3); },
    'in': function (t) { return t * t; },
    lin: function (t) { return t; },
    back: function (t) { var c = 1.35; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); }
  };

  /* ---------- صور الشخصيات من محرّك المشاهد نفسه، فتبقى الشخصيات واحدةً في التطبيق كلّه ---------- */
  var IMG = {};
  function charImg(k, done) {
    if (IMG[k]) return IMG[k];
    if (typeof SC === 'undefined' || !SC.charSVG) return null;
    var im = new Image(); im.onload = done; im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(SC.charSVG(k));
    return (IMG[k] = im);
  }

  /* ============================== المسرح ============================== */
  function Stage(host, o) {
    var cv = document.createElement('canvas'), g = cv.getContext('2d'), ov = document.createElement('div');
    ov.className = 'mdl-ov'; cv.setAttribute('aria-hidden', 'true'); host.appendChild(cv); host.appendChild(ov);
    var W = 0, H = 0, k = 1, dpr = 1, ox = 0, oy = 0, A = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], st = [], sY, cY, sE, cE,
        hits = [], hid = null, tags = {}, tick = 0, tw = [], raf = 0, seen = true, dead = false;
    var S = { yaw: o.yaw || 0, el: o.el || 28, dy: 0, de: 0, C: C, rtl: !!o.rtl, host: host, ov: ov, k: 1 };

    /* ---- المصفوفات: كلّ جسمٍ يُحرَّك ويُدار في إطاره ---- */
    function mul(b) {
      var a = A;
      A = [a[0] * b[0] + a[1] * b[4] + a[2] * b[8], a[0] * b[1] + a[1] * b[5] + a[2] * b[9], a[0] * b[2] + a[1] * b[6] + a[2] * b[10], a[0] * b[3] + a[1] * b[7] + a[2] * b[11] + a[3],
        a[4] * b[0] + a[5] * b[4] + a[6] * b[8], a[4] * b[1] + a[5] * b[5] + a[6] * b[9], a[4] * b[2] + a[5] * b[6] + a[6] * b[10], a[4] * b[3] + a[5] * b[7] + a[6] * b[11] + a[7],
        a[8] * b[0] + a[9] * b[4] + a[10] * b[8], a[8] * b[1] + a[9] * b[5] + a[10] * b[9], a[8] * b[2] + a[9] * b[6] + a[10] * b[10], a[8] * b[3] + a[9] * b[7] + a[10] * b[11] + a[11]];
      return S;
    }
    S.save = function () { st.push(A); return S; };
    S.restore = function () { A = st.pop(); return S; };
    S.move = function (x, y, z) { return mul([1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z || 0]); };
    S.rotZ = function (d) { var a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return mul([c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0]); };
    S.rotX = function (d) { var a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return mul([1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0]); };
    S.rotY = function (d) { var a = d * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return mul([c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0]); };
    S.scale = function (x, y, z) { return mul([x, 0, 0, 0, 0, y == null ? x : y, 0, 0, 0, 0, z == null ? x : z, 0]); };
    S.basis = function (p, a, b, c) { return mul([a[0], b[0], c[0], p[0], a[1], b[1], c[1], p[1], a[2], b[2], c[2], p[2]]); };
    /* جسمٌ في إطاره: يُحفظ الإطار قبله ويُستعاد بعده */
    S.at = function (x, y, z, fn) { S.save().move(x, y, z); fn(); return S.restore(); };

    S.P = function (p) {
      var x = A[0] * p[0] + A[1] * p[1] + A[2] * p[2] + A[3], y = A[4] * p[0] + A[5] * p[1] + A[6] * p[2] + A[7], z = A[8] * p[0] + A[9] * p[1] + A[10] * p[2] + A[11],
          u = x * cY - y * sY, v = x * sY + y * cY;
      return [ox + u * k, oy - (z * cE + v * sE) * k, z * sE - v * cE];
    };
    /* العمودي بعد دوران الجسم والناظر */
    function nrm(n) {
      var x = A[0] * n[0] + A[1] * n[1] + A[2] * n[2], y = A[4] * n[0] + A[5] * n[1] + A[6] * n[2], z = A[8] * n[0] + A[9] * n[1] + A[10] * n[2], l = Math.hypot(x, y, z) || 1;
      return [(x * cY - y * sY) / l, (x * sY + y * cY) / l, z / l];
    }
    function facing(n) { return n[2] * sE - n[1] * cE; }
    S.depth = function (x, y, z) { return S.P([x, y, z || 0])[2]; };
    /* أجسامٌ متجاورة تُرسم من الأبعد إلى الأقرب: [[x, y, رسم], ...] */
    S.sorted = function (list) { list.map(function (it) { return [S.depth(it[0], it[1], it[3] || 0), it[2]]; }).sort(function (a, b) { return a[0] - b[0]; }).forEach(function (it) { it[1](); }); };

    function path(p, close) { g.beginPath(); for (var i = 0; i < p.length; i++) { if (i) g.lineTo(p[i][0], p[i][1]); else g.moveTo(p[i][0], p[i][1]); } if (close !== false) g.closePath(); }
    /* ما يُرسم بعد S.hit(id) يصير منطقة لمسٍ بهذا الاسم حتى S.hit() */
    S.hit = function (id) { hid = id || null; return S; };
    function area(p) { if (hid) hits.push([hid, p]); }

    /* ---- منشورٌ قائم من مضلّعٍ محدّب: c لون، a شفافية، top لون السطح، edge لمعة الحافة، line إطار ---- */
    S.prism = function (poly, z0, z1, q) {
      q = q || {};
      var n = poly.length, a = q.a == null ? 1 : q.a, c = q.c || C.slab, T = [], B = [], F = [], N = [], i, j;
      if (a <= .01) return S;
      for (i = 0; i < n; i++) { T.push(S.P([poly[i][0], poly[i][1], z1])); B.push(S.P([poly[i][0], poly[i][1], z0])); }
      for (i = 0; i < n; i++) { j = (i + 1) % n; var ex = poly[j][0] - poly[i][0], ey = poly[j][1] - poly[i][1]; N.push(nrm([ey, -ex, 0])); F.push(facing(N[i]) > 1e-4); }
      var tn = nrm([0, 0, 1]), up = facing(tn) > 0, cap = up ? T : B;
      g.globalAlpha = a;
      /* الجوانب المقابلة للناظر شريطٌ واحد بتدرّجٍ يتبع اتّجاه كلّ وجه، فلا تظهر فواصل بينها */
      var s0 = -1; for (i = 0; i < n; i++) if (F[i] && !F[(i + n - 1) % n]) { s0 = i; break; }
      if (s0 >= 0 && z1 !== z0) {
        var ch = []; for (i = s0; F[i % n] && ch.length < n; i++) ch.push(i % n);
        var last = (ch[ch.length - 1] + 1) % n, idx = ch.concat([last]), band = idx.map(function (v) { return B[v]; }).concat(idx.slice().reverse().map(function (v) { return T[v]; }));
        var a0 = B[ch[0]], a1 = B[last], gx = a1[0] - a0[0], gy = a1[1] - a0[1], gl = gx * gx + gy * gy, gr;
        if (gl > 2) {
          gr = g.createLinearGradient(a0[0], a0[1], a1[0], a1[1]);
          /* حرفٌ حادّ: لونان في الموضع نفسه. وانحناءٌ: لونٌ واحد من متوسّط الوجهين، فلا تظهر أضلاع */
          ch.forEach(function (v, m) {
            var t = tone(c, N[v]), pv = ch[m - 1], x0 = Math.max(0, Math.min(1, ((B[v][0] - a0[0]) * gx + (B[v][1] - a0[1]) * gy) / gl));
            if (m && N[v][0] * N[pv][0] + N[v][1] * N[pv][1] + N[v][2] * N[pv][2] > .8) t = tone(c, [(N[v][0] + N[pv][0]) / 2, (N[v][1] + N[pv][1]) / 2, (N[v][2] + N[pv][2]) / 2]);
            else if (m) gr.addColorStop(x0, tone(c, N[pv]));
            gr.addColorStop(x0, t);
          });
          gr.addColorStop(1, tone(c, N[ch[ch.length - 1]]));
        } else gr = tone(c, N[ch[0]]);
        path(band); g.fillStyle = gr; g.fill(); area(band);
        /* عتمةٌ خفيفة أسفل الجانب */
        if (q.sh !== 0) {
          var ys = band.map(function (p) { return p[1]; }), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys), v2 = g.createLinearGradient(0, y0, 0, y1);
          v2.addColorStop(0, 'rgba(255,255,255,.14)'); v2.addColorStop(.45, 'rgba(255,255,255,0)'); v2.addColorStop(1, 'rgba(8,22,48,.16)');
          g.fillStyle = v2; g.fill();
        }
        if (q.line) { g.strokeStyle = q.line; g.lineWidth = (q.lw || .8) * k; g.lineJoin = 'round'; g.stroke(); }
      }
      path(cap); area(cap);
      var tc = tone(q.top || c, up ? tn : [-tn[0], -tn[1], -tn[2]]), xs = cap.map(function (p) { return p[0]; }), yy = cap.map(function (p) { return p[1]; }),
          tg = g.createLinearGradient(Math.min.apply(null, xs), Math.min.apply(null, yy), Math.max.apply(null, xs), Math.max.apply(null, yy));
      tg.addColorStop(0, mix(tc, '#FFFFFF', .28)); tg.addColorStop(1, tc);
      g.fillStyle = tg; g.fill();
      if (q.line) { g.strokeStyle = q.line; g.lineWidth = (q.lw || .8) * k; g.lineJoin = 'round'; g.stroke(); }
      if (s0 >= 0 && q.edge !== 0 && up) {
        path(idx.map(function (v) { return T[v]; }), false); g.strokeStyle = 'rgba(255,255,255,' + (q.edge || .75) + ')'; g.lineWidth = 1.1 * k; g.stroke();
      }
      g.globalAlpha = 1;
      return S;
    };
    S.box = function (w, d, z0, z1, q) { return S.prism(rrect(w, d, q && q.r != null ? q.r : 3), z0, z1, q); };
    S.cyl = function (r, z0, z1, q) { return S.prism(circle(r), z0, z1, q); };

    /* ---- رسومٌ على مستوى: إطارٌ، ودائرة، ونقاط ---- */
    S.flat = function (pts, q) {
      var p = pts.map(S.P); path(p, q.open ? false : true); g.globalAlpha = q.a == null ? 1 : q.a;
      if (q.fill) { g.fillStyle = q.fill; g.fill(); }
      if (q.line) { g.strokeStyle = q.line; g.lineWidth = (q.w || 1) * k; g.lineCap = g.lineJoin = 'round'; g.setLineDash((q.dash || []).map(function (d) { return d * k; })); g.lineDashOffset = (q.off || 0) * k; g.stroke(); g.setLineDash([]); }
      g.globalAlpha = 1; if (!q.open) area(p); return S;
    };
    S.ring = function (r, z, q) { return S.flat(circle(r, 48).map(function (p) { return [p[0], p[1], z || 0]; }), q); };
    /* ظلٌّ ناعم على الأرض: تدرّجٌ دائريّ يُسقَط على المستوى */
    S.blob = function (x, y, z, rx, ry, a) {
      var O = S.P([x, y, z]), U = S.P([x + rx, y, z]), V = S.P([x, y + ry, z]);
      g.save(); g.setTransform(dpr * (U[0] - O[0]), dpr * (U[1] - O[1]), dpr * (V[0] - O[0]), dpr * (V[1] - O[1]), dpr * O[0], dpr * O[1]);
      var r = g.createRadialGradient(0, 0, 0, 0, 0, 1); r.addColorStop(0, 'rgba(12,30,62,' + a + ')'); r.addColorStop(.55, 'rgba(12,30,62,' + a * .55 + ')'); r.addColorStop(1, 'rgba(12,30,62,0)');
      g.fillStyle = r; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore(); return S;
    };
    /* خطٌّ مضيء في الفضاء: مسار هجومٍ أو رسالة */
    S.beam = function (pts, q) {
      var p = pts.map(S.P), c = q.c || C.crimson, w = (q.w || 3) * k, a = q.a == null ? 1 : q.a;
      if (p.length < 2) return S;
      g.lineCap = g.lineJoin = 'round'; if (q.dash) { g.setLineDash(q.dash.map(function (d) { return d * k; })); g.lineDashOffset = (q.off || 0) * k; }
      [[3.4, .1], [2, .2], [1, 1]].forEach(function (s, i) { if (q.thin && i < 2) return; path(p, false); g.globalAlpha = a * s[1]; g.strokeStyle = c; g.lineWidth = w * s[0]; g.stroke(); });
      if (!q.thin) { path(p, false); g.globalAlpha = a * .55; g.strokeStyle = '#FFFFFF'; g.lineWidth = w * .32; g.stroke(); }
      g.setLineDash([]);
      if (q.head) {
        var e = p[p.length - 1], b = p[p.length - 2], an = Math.atan2(e[1] - b[1], e[0] - b[0]), s = w * 2.3;
        g.globalAlpha = a; g.fillStyle = c; g.beginPath(); g.moveTo(e[0] + Math.cos(an) * s * .9, e[1] + Math.sin(an) * s * .9);
        g.lineTo(e[0] + Math.cos(an + 2.35) * s, e[1] + Math.sin(an + 2.35) * s); g.lineTo(e[0] + Math.cos(an - 2.35) * s, e[1] + Math.sin(an - 2.35) * s); g.closePath(); g.fill();
      }
      g.globalAlpha = 1; return S;
    };
    S.line = function (pts, q) { q.thin = true; return S.beam(pts, q); };
    /* خطوطٌ كثيرة بضربةٍ واحدة: [[p, q], ...] */
    S.mesh = function (segs, q) {
      g.beginPath(); segs.forEach(function (s) { var a = S.P(s[0]), b = S.P(s[1]); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); });
      g.globalAlpha = q.a == null ? 1 : q.a; g.strokeStyle = q.c; g.lineWidth = (q.w || 1) * k; g.lineCap = 'round'; g.stroke(); g.globalAlpha = 1; return S;
    };
    /* كرةٌ مواجهة للناظر */
    S.ball = function (p, r, q) {
      var e = S.P(p), R = r * k, c = q.c || C.crimson, a = q.a == null ? 1 : q.a, gr = g.createRadialGradient(e[0] - R * .35, e[1] - R * .4, R * .1, e[0], e[1], R);
      gr.addColorStop(0, mix(c, '#FFFFFF', .62)); gr.addColorStop(.5, c); gr.addColorStop(1, mix(c, '#0A1B36', .28));
      g.globalAlpha = a; if (q.glow) { g.globalAlpha = a * .22; g.fillStyle = c; g.beginPath(); g.arc(e[0], e[1], R * q.glow, 0, 7); g.fill(); g.globalAlpha = a; }
      g.fillStyle = gr; g.beginPath(); g.arc(e[0], e[1], R, 0, 7); g.fill();
      if (hid) { var cc = []; for (var i = 0; i < 12; i++) cc.push([e[0] + Math.cos(i / 6 * Math.PI) * (R + 5), e[1] + Math.sin(i / 6 * Math.PI) * (R + 5)]); area(cc); }
      g.globalAlpha = 1; return S;
    };
    /* رسمٌ حرّ ثنائيّ الأبعاد عند نقطة، بمقياس المسرح: للأيقونات الصغيرة */
    S.icon = function (p, s, fn, a) { var e = S.P(p); g.save(); g.globalAlpha = a == null ? 1 : a; g.translate(e[0], e[1]); g.scale(s * k, s * k); g.lineCap = g.lineJoin = 'round'; fn(g); g.restore(); return S; };
    /* شخصيةٌ من شخصيات الكتاب على قرصها */
    S.person = function (who, p, s, a) {
      var im = charImg(who, S.touch), e = S.P(p), w = 64 * s * k, h = 88 * s * k;
      if (im && im.complete && im.naturalWidth) { g.globalAlpha = a == null ? 1 : a; g.drawImage(im, e[0] - w / 2, e[1] - h * 72 / 88, w, h); g.globalAlpha = 1; }
      return S;
    };

    /* ---- كتابةٌ محفورة على سطح: at نقطة الوسط، وu يمين الكتابة، وv أسفلها ---- */
    S.print = function (txt, at, u, v, size, q) {
      q = q || {};
      var O = S.P(at), U = S.P([at[0] + u[0], at[1] + u[1], at[2] + u[2]]), V = S.P([at[0] + v[0], at[1] + v[1], at[2] + v[2]]),
          a = U[0] - O[0], b = U[1] - O[1], c = V[0] - O[0], d = V[1] - O[1];
      if (a * d - b * c <= .02 * k * k) return S;   /* الوجه لا يواجه الناظر */
      var ar = /[\u0600-\u06FF]/.test(txt);
      g.save(); g.setTransform(dpr * a, dpr * b, dpr * c, dpr * d, dpr * O[0], dpr * O[1]);
      g.font = (q.w || 800) + ' ' + size + 'px ' + (ar ? FA : FE); g.textAlign = q.align || 'center'; g.textBaseline = 'middle';
      try { g.direction = ar ? 'rtl' : 'ltr'; } catch (e) {}
      if (q.fit) { var w = g.measureText(txt).width; if (w > q.fit) g.scale(q.fit / w, q.fit / w); }
      g.globalAlpha = q.a == null ? 1 : q.a; g.fillStyle = q.c || '#fff'; g.fillText(txt, 0, size * (ar ? -.03 : .05)); g.restore(); return S;
    };
    /* على الوجه الأمامي (y ثابت) وعلى السطح (z ثابت) */
    S.front = function (txt, x, y, z, size, q) { return S.print(txt, [x, y, z], [1, 0, 0], [0, 0, -1], size, q); };
    S.floor = function (txt, x, y, z, size, q) { return S.print(txt, [x, y, z], [1, 0, 0], [0, -1, 0], size, q); };

    /* ---- لافتاتٌ حقيقية فوق الرسم: نصٌّ يُقرأ ويُنقر، تتبع موضعها في الفضاء ولا تخرج عن المسرح ---- */
    S.tag = function (id, q) {
      var e = tags[id];
      if (!e) {
        e = tags[id] = document.createElement(q.on ? 'button' : 'span'); if (q.on) { e.type = 'button'; e.addEventListener('click', function () { e.__on && e.__on(); }); }
        e.setAttribute('data-tag', id); ov.appendChild(e);
      }
      e.__on = q.on; e.__t = tick;
      var cls = 'mdl-tag ' + (q.cls || ''); if (e.className !== cls) { e.className = cls; e.__w = 0; }
      if (e.__h !== q.html) { e.innerHTML = e.__h = q.html; e.__w = 0; }
      if (q.on) { var dis = !!q.off; if (e.disabled !== dis) e.disabled = dis; }
      if (q.label && e.getAttribute('aria-label') !== q.label) e.setAttribute('aria-label', q.label);
      if (q.pressed != null) e.setAttribute('aria-pressed', q.pressed ? 'true' : 'false');
      if (e.style.display === 'none') { e.style.display = ''; }
      if (!e.__w) { e.__w = e.offsetWidth; e.__hh = e.offsetHeight; }
      var p = S.P(q.at), ax = q.ax == null ? .5 : q.ax, ay = q.ay == null ? .5 : q.ay, x = p[0] + (q.dx || 0) * k + (q.px || 0) - e.__w * ax, y = p[1] + (q.dy || 0) * k + (q.py || 0) - e.__hh * ay;
      if (q.free !== true) { x = Math.max(4, Math.min(W - e.__w - 4, x)); y = Math.max(4, Math.min(H - e.__hh - 4, y)); }
      e.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
      var op = q.a == null ? 1 : q.a; e.style.opacity = op === 1 ? '' : op.toFixed(2);
      return S;
    };
    /* زرٌّ شفّاف يطابق جسماً مرسوماً، فيُبلغ بلوحة المفاتيح وقارئ الشاشة: pts نقاط الجسم في إطاره */
    S.zone = function (id, pts, q) {
      var p = pts.map(S.P), xs = p.map(function (e) { return e[0]; }), ys = p.map(function (e) { return e[1]; }), x = Math.min.apply(null, xs), y = Math.min.apply(null, ys), e = tags[id];
      if (!e) {
        e = tags[id] = document.createElement('button'); e.type = 'button'; e.className = 'mdl-zone'; e.setAttribute('data-tag', id);
        /* ترتيب التنقّل بلوحة المفاتيح يتبع ترتيب المعنى (n)، لا ترتيب الرسم */
        e.__n = q.n || 0; ov.insertBefore(e, Array.prototype.filter.call(ov.children, function (c) { return c.__n > e.__n; })[0] || null);
        e.addEventListener('click', function () { e.__on && e.__on(); });
      }
      e.__on = q.on; e.__t = tick; if (e.style.display === 'none') e.style.display = '';
      if (e.getAttribute('aria-label') !== q.label) e.setAttribute('aria-label', q.label);
      if (q.pressed != null) e.setAttribute('aria-pressed', q.pressed ? 'true' : 'false');
      e.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
      e.style.width = (Math.max.apply(null, xs) - x).toFixed(1) + 'px'; e.style.height = (Math.max.apply(null, ys) - y).toFixed(1) + 'px';
      return S;
    };

    /* ---------- الحركة: انتقالاتٌ محدودة المدّة، وتسلسلٌ يُلغى حين يبدأ غيره ---------- */
    S.to = function (obj, key, val, ms, q) {
      q = q || {};
      tw = tw.filter(function (t) { return !(t.o === obj && t.k === key); });
      if (reduced() || dead) { obj[key] = val; if (q.done) q.done(); S.touch(); return S; }
      tw.push({ o: obj, k: key, a: null, b: val, t: performance.now() + (q.d || 0), ms: ms || 400, e: EASE[q.e || 'io'], done: q.done, seq: q.seq });
      S.touch(); return S;
    };
    S.wait = function (ms, fn) { if (reduced() || dead) { fn(); return S; } tw.push({ fn: fn, t: performance.now() + ms, seq: true }); S.touch(); return S; };
    /* يوقف التسلسل الجاري (المواعيد والانتقالات الموسومة seq) */
    S.halt = function () { tw = tw.filter(function (t) { return !t.seq; }); return S; };
    S.busy = function () { return tw.length > 0; };

    function step(now) {
      var run = tw; tw = [];
      var keep = [];
      run.forEach(function (t) {
        if (now < t.t) { keep.push(t); return; }
        if (t.fn) { keep.push(t); t.fire = true; return; }
        if (t.a == null) t.a = t.o[t.k];
        var p = Math.min(1, (now - t.t) / t.ms); t.o[t.k] = t.a + (t.b - t.a) * t.e(p);
        if (p < 1) keep.push(t); else { t.o[t.k] = t.b; if (t.done) { t.fire = true; keep.push(t); } }
      });
      /* المواعيد تُنفَّذ بعد الانتقالات، وما تضيفه أو تلغيه يبقى */
      tw = keep.concat(tw);
      tw.filter(function (t) { return t.fire; }).sort(function (a, b) { return a.t - b.t; }).forEach(function (t) {
        var i = tw.indexOf(t); if (i < 0) return; tw.splice(i, 1); (t.fn || t.done)();
      });
    }
    function frame(now) { raf = 0; if (dead || !document.documentElement.contains(host)) { dead = true; return; } step(now); if (seen || !tw.length) draw(); if (tw.length) S.touch(); }
    S.touch = function () { if (!raf && !dead) raf = requestAnimationFrame(frame); return S; };

    function size() {
      var w = host.clientWidth; if (!w) return;
      k = Math.min(w / o.w, (o.max || 420) / o.h); W = w; H = Math.round(o.h * k); S.k = k; S.W = W; S.H = H;
      dpr = Math.min(window.devicePixelRatio || 1, 2.5);
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + 'px'; cv.style.height = H + 'px'; ov.style.height = H + 'px';
      Object.keys(tags).forEach(function (id) { tags[id].__w = 0; });
      draw();
    }
    function draw() {
      if (!W) return;
      tick++; hits = []; hid = null; st = []; A = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
      var y = (S.yaw + S.dy) * Math.PI / 180, e = (S.el + S.de) * Math.PI / 180;
      sY = Math.sin(y); cY = Math.cos(y); sE = Math.sin(e); cE = Math.cos(e); ox = W / 2 + (o.cx || 0) * k; oy = (o.oy == null ? o.h * .6 : o.oy) * k;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
      o.draw(S, g);
      Object.keys(tags).forEach(function (id) { if (tags[id].__t !== tick) tags[id].style.display = 'none'; });
    }
    S.draw = draw;

    /* ---------- اللمس: نقرةٌ تختار، وسحبٌ أفقيّ يُدير المجسّم ثمّ يعود إلى وضعه ---------- */
    function inside(p, x, y) { var r = false; for (var i = 0, j = p.length - 1; i < p.length; j = i++) { if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) r = !r; } return r; }
    function pick(ev) { var b = cv.getBoundingClientRect(), x = ev.clientX - b.left, y = ev.clientY - b.top; for (var i = hits.length - 1; i >= 0; i--) if (inside(hits[i][1], x, y)) return hits[i][0]; return null; }
    var drag = null, moved = false;
    host.addEventListener('pointerdown', function (ev) { if (ev.button) return; drag = { x: ev.clientX, y: ev.clientY, id: ev.pointerId, m: ev.pointerType === 'mouse' }; moved = false; });
    host.addEventListener('pointermove', function (ev) {
      if (!drag) { if (ev.pointerType === 'mouse' && ev.target === cv) cv.style.cursor = pick(ev) ? 'pointer' : 'grab'; return; }
      var dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
      if (!moved && Math.abs(dx) > 7 && Math.abs(dx) > Math.abs(dy)) { moved = true; try { host.setPointerCapture(drag.id); } catch (e) {} host.classList.add('turning'); if (o.turned) o.turned(); }
      if (!moved) return;
      tw = tw.filter(function (t) { return t.o !== S; });
      S.dy = Math.max(-34, Math.min(34, dx * .32)); if (drag.m) S.de = Math.max(-10, Math.min(16, dy * .16)); S.touch();
    });
    function up() { if (!drag) return; drag = null; host.classList.remove('turning'); if (moved) { S.to(S, 'dy', 0, 650, { e: 'back' }); S.to(S, 'de', 0, 650, { e: 'out' }); setTimeout(function () { moved = false; }, 60); } }
    host.addEventListener('pointerup', up); host.addEventListener('pointercancel', up);
    /* نقرةٌ تأتي في ختام سحبٍ لا تُحسب اختياراً */
    host.addEventListener('click', function (ev) { if (moved) { ev.stopPropagation(); ev.preventDefault(); return; } if (ev.target !== cv) return; var id = pick(ev); if (id && o.hit) o.hit(id); }, true);

    if (window.ResizeObserver) new ResizeObserver(function () { if (host.clientWidth !== W) size(); }).observe(host);
    else window.addEventListener('resize', function () { if (!dead) size(); });
    /* أوّل ظهورٍ في الشاشة: يُبنى المجسّم أمام الطالب مرّةً واحدة */
    var first = true;
    function enter() { if (first) { first = false; if (o.enter) o.enter(S); } }
    if (window.IntersectionObserver) new IntersectionObserver(function (en) { seen = en[en.length - 1].isIntersecting; if (seen) { S.touch(); if (en[en.length - 1].intersectionRatio > .3) enter(); } }, { threshold: [0, .35] }).observe(host);
    else setTimeout(enter, 200);
    size();
    return S;
  }

  return { Stage: Stage, C: C, mix: mix, rgba: rgba, rrect: rrect, circle: circle, rpoly: rpoly, reduced: reduced, FA: FA, FE: FE };
})();

/* ============================================================================
 * بطاقة النموذج في الدرس
 * ==========================================================================*/
var ModelUI = (function () {
  'use strict';
  /* المقطع اللاتيني في النصّ العربيّ معزول، ومسافاته غير قابلة للكسر، كما في المشاهد */
  var ISL = /[A-Za-z0-9](?:(?:[A-Za-z0-9.:\/_\-–+=×÷−&'% ]|,(?=\d))*[A-Za-z0-9%+])?/g;
  var MEM = {};   /* حالة كلّ نموذج في هذه الزيارة، فلا تضيع عند تبديل اللغة */
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function placeholder(key, d) { return '<section class="mdl" data-model="' + esc(d.model) + '" data-key="' + esc(key) + '"></section>'; }
  function mountAll(root) {
    if (!root) return;
    Array.prototype.forEach.call(root.querySelectorAll('.mdl[data-model]'), function (el) {
      var D = MODELS[el.getAttribute('data-model')]; if (D && !el.__mdl) { el.__mdl = true; mount(el, D, el.getAttribute('data-model')); }
    });
  }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }

  function mount(root, D, id) {
    var L = (window.state && state.language === 'en') ? 'en' : 'ar', ar = L === 'ar';
    root.setAttribute('dir', ar ? 'rtl' : 'ltr'); root.setAttribute('lang', L);
    var M = { L: L, ar: ar, root: root, id: id, mem: MEM[id] || (MEM[id] = {}) };
    /* T نصٌّ خام للرسم والسمات، وH نصٌّ جاهز للصفحة: معزول اللاتيني، و**غليظ**، و`صيغة` تُقرأ من اليسار */
    M.T = function (a, b) { return ar ? a : b; };
    M.X = function (s) {
      return String(s).split('`').map(function (t, i) {
        if (i % 2) return '<bdi class="mth" dir="ltr">' + esc(t) + '</bdi>';
        /* الإحالة ورقمها لا يفترقان في آخر السطر */
        t = t.replace(/(القسم|القسمان|الفصل|الشكل|الشكلان|Sections?|Chapter|Figures?) (?=\d)/g, '$1\u00A0');
        if (ar) t = t.replace(ISL, function (m) { return '\u2066' + m.replace(/ /g, '\u00A0').replace(/[–\/-]/g, '\u2060$&\u2060') + '\u2069'; });
        return esc(t);
      }).join('').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
    };
    M.H = function (a, b) { return M.X(ar ? a : b); };
    M.num = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); };
    root.innerHTML = '';
    root.appendChild(el('div', 'diagram-title mdl-name', '📊 ' + M.H(D.title, D.title_en)));
    root.appendChild(el('p', 'mdl-lead', M.H(D.lead, D.lead_en)));
    var bar = el('div', 'mdl-top'), host = el('div', 'mdl-stage'), body = el('div', 'mdl-body');
    host.setAttribute('role', 'group'); host.setAttribute('aria-label', M.T(D.title, D.title_en));
    root.appendChild(bar); root.appendChild(host); root.appendChild(body);
    M.bar = bar; M.body = body; M.host = host;

    /* تلميح السحب: يختفي بعد أوّل سحبٍ ولا يعود */
    var hinted = false; try { hinted = localStorage.getItem('mdl:turn') === '1'; } catch (e) {}
    var hint = hinted ? null : el('div', 'mdl-hint', '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M4 12c0-2.4 3.6-4 8-4s8 1.6 8 4-3.6 4-8 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M14.5 13 11.6 16l2.9 3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>' + M.H('اسحب لتديره', 'Drag to turn'));

    M.stage = function (o) {
      o.rtl = ar; o.turned = function () { if (hint) { hint.classList.add('off'); hint = null; try { localStorage.setItem('mdl:turn', '1'); } catch (e) {} } };
      var S = M3.Stage(host, o); if (hint) host.appendChild(hint); return (M.S = S);
    };
    /* ---- أدوات التحكّم ---- */
    M.btn = function (html, cls, fn, box) { var b = el('button', 'mdl-btn ' + (cls || ''), html); b.type = 'button'; b.addEventListener('click', fn); (box || body).appendChild(b); return b; };
    /* اختيار واحدٍ من عدّة: opts [[مفتاح، نصّ]] */
    M.seg = function (label, opts, cur, fn, box, cls) {
      var w = el('div', 'mdl-row'), s = el('div', 'mdl-seg ' + (cls || '')); s.setAttribute('role', 'radiogroup'); s.setAttribute('aria-label', label);
      if (label && cls !== 'mdl-tabs') w.appendChild(el('div', 'mdl-lab', M.X(label)));
      opts.forEach(function (o) {
        var b = el('button', '', (o[2] || '') + M.X(o[1])); b.type = 'button'; b.setAttribute('role', 'radio'); b.__k = o[0];
        b.addEventListener('click', function () { if (w.value === o[0] && cls !== 'again') return; w.set(o[0]); fn(o[0]); });
        b.addEventListener('keydown', function (e) {
          var d = e.key === 'ArrowDown' ? 1 : e.key === 'ArrowUp' ? -1 : e.key === 'ArrowLeft' ? (ar ? 1 : -1) : e.key === 'ArrowRight' ? (ar ? -1 : 1) : 0; if (!d) return;
          e.preventDefault(); var all = Array.prototype.slice.call(s.children), n = all[(all.indexOf(b) + d + all.length) % all.length]; n.focus(); n.click();
        });
        s.appendChild(b);
      });
      w.set = function (k) { w.value = k; var any = false; Array.prototype.forEach.call(s.children, function (b) { var on = b.__k === k; any = any || on; b.setAttribute('aria-checked', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; }); if (!any && s.firstChild) s.firstChild.tabIndex = 0; };
      w.lock = function (v) { Array.prototype.forEach.call(s.children, function (b) { b.disabled = !!v; }); };
      w.set(cur); w.appendChild(s); (box || body).appendChild(w); return w;
    };
    /* سطر النتيجة: kind = ok | bad | info | ask */
    M.say = function (kind, html) {
      if (!M.out) { M.out = el('div', 'mdl-say'); M.out.setAttribute('aria-live', 'polite'); body.appendChild(M.out); }
      M.out.className = 'mdl-say ' + kind; M.out.innerHTML = html; M.out.hidden = !html;
    };
    /* نقاط التقدّم: كم أتمّ من المهمّة */
    M.dots = function (n, box) {
      var d = el('div', 'mdl-dots' + (n > 8 ? ' many' : '')); (box || bar).appendChild(d);
      return function (done, cur, text) { var h = ''; for (var i = 0; i < n; i++) h += '<i class="' + (done[i] ? 'on' : '') + (i === cur ? ' cur' : '') + '"></i>'; d.innerHTML = '<span aria-hidden="true">' + h + '</span>' + (text ? '<b>' + text + '</b>' : ''); };
    };
    M.el = el;
    D.make(M);
    var notes = D.notes ? D.notes(M) : [];
    if (notes.length) {
      var de = el('details', 'mdl-notes', '<summary>' + M.H('عن هذا النموذج', 'About this model') + '</summary><div class="mdl-notes-b">' + notes.map(function (s) {
        return '<h5>' + s[0] + '</h5><ul>' + s[1].map(function (t) { return '<li>' + t + '</li>'; }).join('') + '</ul>'; }).join('') + '</div>');
      root.appendChild(de);
    }
    root.__M = M;
  }
  return { placeholder: placeholder, mountAll: mountAll };
})();
