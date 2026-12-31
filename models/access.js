/* أجزاء التحكّم بالوصول الأربعة (الفصل 7، القسم 7.1، الشكل 7.1): طلبٌ يصعد ثلاث درجات، ومصفوفةٌ تُعدَّل وتُقطع أعمدةً وصفوفاً */
MODELS.access = {
  title: 'أجزاء التحكّم بالوصول الأربعة', title_en: 'The four parts of access control',
  lead: 'كوّن طلباً: من، ويفعل ماذا، وبأيّ شيء. ثمّ أرسله وانظر أين يقف. وفي «تعريف السياسة» تكتب أنت القواعد التي تحكمه.',
  lead_en: 'Build a request: who, doing what, to which object. Send it and see where it stops. Under “Defining the policy” you write the rules that govern it.',
  make: function (M) {
    var T = M.T, H = M.H, C = M3.C, a = M.ar ? 1 : -1;
    var WHO = { sara: [T('المحاضرة سارة', 'Sara, a lecturer'), T('سارة', 'Sara'), '#0F8A85'], yousef: [T('الطالب يوسف', 'Yousef, a student'), T('يوسف', 'Yousef'), '#2F66D0'], reg: [T('مسجّل الكلية', 'The college registrar'), T('المسجّل', 'Registrar'), '#B97900'], bak: [T('حساب خدمة النسخ الاحتياطي', 'The backup service account'), T('خدمة النسخ', 'Backup'), '#5B6B82'], anon: [T('شخصٌ لا حساب له', 'Someone with no account'), '', '#7C8796'] };
    var OBJ = { g: [T('ملف درجات المقرر', 'Course grades file'), T('الدرجات', 'Grades')], l: [T('مجلد المحاضرات', 'Lectures folder'), T('المحاضرات', 'Lectures')], s: [T('سجلات الطلبة الشخصية', 'Student personal records'), T('السجلات', 'Records')], p: [T('طابعة القسم', 'Department printer'), T('الطابعة', 'Printer')] };
    var ACT = { r: [T('القراءة', 'Read'), T('قراءة', 'read'), 'M-6.4 0Q0 -7 6.4 0Q0 7 -6.4 0ZM2 0A2 2 0 1 1 -2 0A2 2 0 1 1 2 0Z', '#2F66D0'], w: [T('الكتابة', 'Write'), T('كتابة', 'write'), 'M-5.4 5.4L-4.4 1.8L2.6 -5.2L5.2 -2.6L-1.8 4.4ZM.8 -3.4L3.4 -.8', '#B97900'], a: [T('الاعتماد', 'Approve'), T('اعتماد', 'approve'), 'M-5.4 .4L-1.8 4L5.4 -3.8', '#0F8A85'], p: [T('الطباعة', 'Print'), T('طباعة', 'print'), 'M-3 -1.6V-5.6H3V-1.6M-3 3H-5.8V-1.6H5.8V3H3M-3 .9H3V5.6H-3Z', '#6B4FA0'] };
    var S0 = ['sara', 'yousef', 'reg', 'bak'], O0 = ['g', 'l', 's', 'p'];
    /* مصفوفة القسم 7.1 كما هي في الكتاب */
    var BOOK = { sara: { g: 'rw', l: 'rw', s: '', p: 'p' }, yousef: { g: '', l: 'r', s: '', p: 'p' }, reg: { g: 'ra', l: '', s: 'rw', p: 'p' }, bak: { g: 'r', l: 'r', s: 'r', p: '' } };
    var STEP = [[T('التعريف', 'Identification'), T('من يطلب الوصول؟', 'Who is asking?')], [T('المصادقة', 'Authentication'), T('هل هو حقاً من يدّعي؟', 'Is it really them?')], [T('التخويل', 'Authorization'), T('ما الذي يحق له؟', 'What may they do?')]];
    function copy(p) { return JSON.parse(JSON.stringify(p)); }
    var m = M.mem; if (!m.tab) { m.tab = 'run'; m.who = 'sara'; m.act = 'r'; m.obj = 'g'; m.cred = 'ok'; m.pol = copy(BOOK); m.got = {}; m.log = []; m.view = 'mat'; m.cell = ['yousef', 'g']; }
    var v = { x: 146, z: 0, hop: 0, st: [0, 0, 0, 0], ok: [1, 1, 1, 1], obj: 0, rule: 0, q: -1, gx: m.view === 'acl' ? 1 : 0, gy: m.view === 'cap' ? 1 : 0, sel: 0, wall: 1 }, run = null;
    var HX = [84, 8, -68], HH = [40, 54, 68], SW = 73, P2 = {};
    function glyph(k, col, bg) { return function (g) { if (bg) { g.fillStyle = bg; g.beginPath(); g.arc(0, 0, 9.4, 0, 7); g.fill(); } g.strokeStyle = col; g.lineWidth = 1.9; g.stroke(P2[k] || (P2[k] = new Path2D(ACT[k][2]))); }; }
    function svg(k) { return '<svg class="mdl-act" viewBox="-9 -9 18 18" aria-hidden="true"><path d="' + ACT[k][2] + '" fill="none" stroke="' + ACT[k][3] + '" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>'; }

    /* ---------- المشهد الأوّل: طلبٌ يصعد ثلاث درجات ---------- */
    function pawn(S, x, y, z) {
      var c = WHO[m.who][2];
      S.blob(x, y, z + .4, 17, 13, .26);
      S.at(x, y, z, function () {
        if (m.who === 'bak') { S.box(25, 22, 0, 21, { c: c, r: 5 }); S.box(17, 15, 21, 27, { c: '#8FA0B8', r: 4 }); S.icon([0, -11.4, 10.5], .8, function (g) { g.strokeStyle = '#fff'; g.lineWidth = 2.2; g.beginPath(); g.arc(0, 0, 5.4, -.6, 4.2); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(7.6, -6.4); g.lineTo(7.4, .6); g.lineTo(1.8, -3.2); g.fill(); }); return; }
        S.cyl(12.5, 0, 5, { c: M3.mix(c, '#0A1B36', .25) }); S.cyl(8.6, 5, 21, { c: c }); S.ball([0, 0, 28.5], 8.8, { c: M3.mix(c, '#FFFFFF', .3) });
        if (m.who === 'anon') S.icon([0, -8, 28.5], 1, function (g) { g.fillStyle = '#fff'; g.font = '800 12px ' + M3.FE; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('?', 0, .5); });
      });
    }
    function thing(S) {
      var t = v.obj, w = function (c) { return M3.mix(c, C.teal, t * .55); };
      S.blob(0, 0, .5, 26, 18, .25);
      if (m.obj === 'g') { S.box(32, 7, 0, 42, { c: w('#DCE6F3'), r: 2 }); for (var i = 0; i < 4; i++) { S.flat([[-9, -3.7, 33 - i * 8], [3, -3.7, 33 - i * 8]], { open: true, line: '#7C93B3', w: 2.2 }); S.flat([[8.4, -3.7, 33 - i * 8], [11, -3.7, 33 - i * 8]], { open: true, line: '#0F8A85', w: 2.6 }); } }
      else if (m.obj === 'l') { S.at(0, 4, 0, function () { S.box(40, 4, 0, 34, { c: w('#C98600'), r: 2 }); }); S.box(34, 3, 3, 36, { c: '#fff', r: 1 }); S.at(0, -5, 0, function () { S.box(42, 4, 0, 27, { c: w('#E9AE3C'), r: 2 }); }); }
      else if (m.obj === 's') { [0, 1, 2].forEach(function (i) { S.cyl(17, i * 13, i * 13 + 11, { c: w(['#3C6BA8', '#5587C6', '#86AEDF'][i]) }); }); }
      else { S.box(42, 28, 0, 20, { c: w('#64748B'), r: 4 }); S.at(0, 5, 20, function () { S.box(28, 5, 0, 17, { c: '#fff', r: 1 }); }); S.flat([[-13, -14.4, 7], [13, -14.4, 7]], { open: true, line: '#1F2C40', w: 3 }); S.ball([15, -14, 14.6], 1.8, { c: '#34D399' }); }
    }
    function board(S) {
      S.at(-62 * a, 54, 0, function () {
        [-46, 46].forEach(function (x) { S.at(x, 0, 0, function () { S.cyl(2.2, 0, 104, { c: '#8296B2' }); }); });
        S.hit('board'); S.box(118, 6, 102, 174, { c: '#274B7D', top: '#3C6298', r: 5 }); S.hit();
        S.front(T('قواعد التخويل', 'Authorization rules'), 0, -3.4, 165, 10, { c: '#fff', fit: 100 });
        S0.forEach(function (s, r) { O0.forEach(function (o, c) {
          var x = (42 - c * 28) * a, z = 151 - r * 12.4, on = !!m.pol[s][o], hot = v.rule > 0 && s === m.who && o === m.obj;
          S.flat([[x - 12, -3.6, z - 4.6], [x + 12, -3.6, z - 4.6], [x + 12, -3.6, z + 4.6], [x - 12, -3.6, z + 4.6]], { fill: on ? '#CFE0F5' : 'rgba(255,255,255,.13)' });
          if (hot) S.flat([[x - 13.4, -3.8, z - 6], [x + 13.4, -3.8, z - 6], [x + 13.4, -3.8, z + 6], [x - 13.4, -3.8, z + 6]], { fill: M3.rgba(v.ok[2] ? '#1FB5AF' : '#E0525B', .9 * v.rule), line: '#fff', w: 1.4, a: v.rule });
        }); });
        S.zone('board', [[-59, -3, 102], [59, -3, 174]], { n: 8, on: function () { go('def'); }, label: T('قواعد التخويل: افتح المصفوفة', 'Authorization rules: open the matrix') });
      });
      /* القواعد تصل إلى درجة التخويل */
      S.line([[-62 * a, 50, 102], [-62 * a, 26, 70]], { c: '#D99200', w: 2.2, dash: [4, 4], a: .55 + .45 * v.rule });
    }
    function drawRun(S) {
      S.blob(0, -8, -14, 206, 104, .27);
      S.box(362, 156, -14, 0, { c: '#D5E1EF', top: '#EDF3FA', r: 26 });
      board(S);
      var L = [];
      STEP.forEach(function (s, i) {
        L.push([HX[i] * a, 0, function () {
          var x = HX[i] * a, k = v.st[i], c = M3.mix('#3D608F', v.ok[i] ? '#0F8A85' : C.crimson, k);
          S.blob(x, 0, .3, 50, 40, .16); S.hit('s' + i);
          S.at(x, 0, 0, function () {
            S.box(SW, 60, 0, HH[i], { c: c, r: 6 }); S.front(s[0], 0, -30.4, HH[i] - 15, 13.8, { c: '#fff', fit: SW - 10 });
            if (k > .02) S.icon([(SW / 2 - 8) * -a, -30.4, HH[i] - 1], 1.15, function (g) { g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 6.6, 0, 7); g.fill(); g.strokeStyle = v.ok[i] ? '#0F766E' : C.crimson; g.lineWidth = 2; g.beginPath(); if (v.ok[i]) { g.moveTo(-3, .2); g.lineTo(-.8, 2.4); g.lineTo(3.2, -2.4); } else { g.moveTo(-2.3, -2.3); g.lineTo(2.3, 2.3); g.moveTo(2.3, -2.3); g.lineTo(-2.3, 2.3); } g.stroke(); }, k);
          });
          S.hit(); S.zone('s' + i, [[x - SW / 2, -30, 0], [x + SW / 2, -30, HH[i]]], { n: i + 1, on: function () { about('s' + i); }, label: s[0] + ': ' + s[1] });
        }]);
      });
      L.push([-142 * a, 0, function () { S.at(-142 * a, 0, 0, function () { S.blob(0, 0, .3, 42, 36, .16); S.box(62, 60, 0, 68, { c: M3.mix('#C3D2E5', '#8FD3CC', v.obj), top: M3.mix('#E4ECF6', '#D3F1ED', v.obj), r: 6 }); S.at(0, 2, 68, function () { if (v.obj > .02) S.ring(27, .6, { line: C.teal, w: 2.4, a: v.obj }); thing(S); }); }); }]);
      L.push([v.x * a, -4, function () { pawn(S, v.x * a, -4, v.z + 34 * Math.sin(Math.PI * v.hop)); }, v.z + 40]);
      S.sorted(L);
      if (v.obj > .02) S.beam([[(v.x - 12) * a, -4, 86], [-116 * a, -4, 86]], { c: '#0F8A85', w: 2.6, head: true, a: v.obj });
      /* شريط المساءلة أمام الدرجات كلّها: كلّ خطوةٍ تترك أثراً، والرفض أيضاً */
      S.hit('aud'); S.at(-22 * a, -62, 0, function () { S.box(302, 15, 0, 15, { c: '#1B365D', r: 5 }); S.front(T('المساءلة: كلّ خطوةٍ تترك أثراً', 'Accountability: every step leaves a record'), 0, -7.9, 7.3, 9.6, { c: '#fff', fit: 250 }); }); S.hit();
      S.zone('aud', [[-22 * a - 151, -69, 0], [-22 * a + 151, -69, 15]], { n: 9, on: function () { about('aud'); }, label: T('المساءلة: كيف يُنسب كلّ فعلٍ إلى صاحبه؟', 'Accountability: how is each action tied to its owner?') });
      [84, 8, -68, -142].forEach(function (x, i) { var k = v.st[i]; if (k > .02) S.at(x * a, -62, 15 + (1 - Math.min(1, k)) * -12, function () { S.box(17, 3, 0, 15, { c: v.ok[i] ? '#D8F3EF' : '#FBDDE0', r: 1.4, a: Math.min(1, k) }); S.flat([[-5, -1.8, 10], [5, -1.8, 10]], { open: true, line: v.ok[i] ? '#0F766E' : C.crimson, w: 2.2, a: k }); S.flat([[-5, -1.8, 5.4], [2, -1.8, 5.4]], { open: true, line: v.ok[i] ? '#0F766E' : C.crimson, w: 2.2, a: k }); }); });
      if (v.q >= 0 && v.q < 3) S.tag('q', v.q < 2 ? { at: [HX[v.q] * a, 0, HH[v.q] + 48], ay: 1, cls: 'navy sm', html: M.X(STEP[v.q][1]) } : { at: [(HX[2] + 15) * a, 0, HH[2] + 26], ax: a > 0 ? 0 : 1, cls: 'navy sm', html: M.X(STEP[2][1]) });
      else if (v.q === 3) S.tag('q', { at: [-142 * a, 0, 124], ay: 1, cls: 'ok sm', html: '✓ ' + M.X(ACT[m.act][1]) });
    }

    /* ---------- المشهد الثاني: المصفوفة جدارٌ من اللبنات ---------- */
    var CW = 60, RH = 36, HD = 66, G = 3;
    function rights(s, o) { return m.pol[s][o]; }
    function drawDef(S) {
      var gx = v.gx, gy = v.gy, fl = Math.max(0, 1 - gx - gy), L = [], top = 4 * (RH + G);
      S.blob(0, -4, -14, 206, 84, .27);
      S.box(362, 92, -14, 0, { c: '#D5E1EF', top: '#EDF3FA', r: 26 });
      S.blob(0, 0, .4, 176, 34, .2);
      function lay(x, z, w, h, c, al, y, fn, id) { L.push([x, y, function () { if (id) S.hit(id); S.at(x, y, z, function () { S.box(w, 30, 0, h, { c: c, r: 5, a: al }); fn(); }); S.hit(); }, z]); }
      S0.forEach(function (s, r) {
        var zc = (3 - r) * (RH + G + 6 * gy);
        if (gx < .98) lay((155 - HD / 2) * a, zc, HD, RH, '#1B365D', 1 - gx, 0, function () { S.front(WHO[s][1], 0, -15.4, RH / 2, 12.6, { c: '#fff', fit: HD - 8, a: 1 - gx }); });
        var k = 0;
        O0.forEach(function (o, c) {
          var R = rights(s, o), xm = (155 - HD - G - CW * (c + .5) - G * c) * a, xa = (138 - 69 * (c + .5)) * a, xc = R ? (155 - HD - G - CW * (k + .5) - G * k) * a : xm; if (R) k++;
          var up = 0; for (var j = 0; j < r; j++) if (rights(S0[j], o)) up++;
          var x = xm + (xa - xm) * gx + (xc - xm) * gy, z = (3 - r) * (RH + G) * (1 - gx - gy) + (3 - up) * (RH + G) * gx + zc * gy, id = s + '.' + o, hot = m.cell[0] === s && m.cell[1] === o, n = Math.max(gx, gy);
          if (!R) {
            if (fl > .02) L.push([x, -2, function () { S.hit(id); S.flat([[x - CW / 2 + 2, -15, z + 2], [x + CW / 2 - 2, -15, z + 2], [x + CW / 2 - 2, -15, z + RH - 2], [x - CW / 2 + 2, -15, z + RH - 2]], { fill: hot ? 'rgba(242,169,0,.18)' : 'rgba(255,255,255,.5)', line: hot ? '#C98600' : '#9DB2CC', w: hot ? 2 : 1.2, dash: [4, 4], a: fl }); S.hit(); }, z]);
          } else lay(x, z, CW, RH, hot ? '#2F66D0' : '#4A78B5', 1, hot ? -7 : 0, function () {
            if (n > .02) S.front(gx > gy ? WHO[s][1] : OBJ[o][1], 0, -15.4, RH - 9.6, 11.4, { c: '#fff', fit: CW - 8, a: n });
            for (var i = 0; i < R.length; i++) S.icon([(R.length === 1 ? 0 : R.length === 2 ? 10.5 - i * 21 : 17 - i * 17) * a, -15.6, RH / 2 - 7.2 * n], R.length > 2 ? .82 : 1 - .12 * n, glyph(R.charAt(i), ACT[R.charAt(i)][3], '#fff'));
            if (hot) S.flat([[-CW / 2 + 1, -15.5, 1.4], [CW / 2 - 1, -15.5, 1.4], [CW / 2 - 1, -15.5, RH - 1.4], [-CW / 2 + 1, -15.5, RH - 1.4]], { line: '#FFD166', w: 2 });
          }, id);
          if (R || fl > .5) S.zone('c-' + id, [[x - CW / 2, -15, z], [x + CW / 2, -15, z + RH]], { n: 10 + r * 4 + c, on: function () { pickCell(id); }, pressed: hot, label: WHO[s][0] + T('، ', ', ') + OBJ[o][0] + ': ' + words(R) });
        });
      });
      O0.forEach(function (o, c) {
        var xm = (155 - HD - G - CW * (c + .5) - G * c) * a, xa = (138 - 69 * (c + .5)) * a; if (gy > .98) return;
        lay(xm + (xa - xm) * gx, top, CW, 24, '#B97900', 1 - gy, 0, function () { S.front(OBJ[o][1], 0, -15.4, 12, 11.4, { c: '#fff', fit: CW - 8, a: 1 - gy }); });
      });
      S.sorted(L);
    }
    function low(s) { return M.ar ? s : s.charAt(0).toLowerCase() + s.slice(1); }
    function line(s, k, o) { return [M.ar || !WHO[s][1] ? WHO[s][0] : WHO[s][1], ACT[k][1], low(OBJ[o][0])].join(T('، ', ', ')); }
    function words(R) { return R ? R.split('').map(function (k) { return ACT[k][1]; }).join(T('، ', ', ')) : T('لا حقّ', 'no rights'); }

    /* ---------- أدوات التحكّم ---------- */
    var tabs = M.seg(T('المرحلتان', 'The two phases'), [['run', T('إنفاذ السياسة', 'Enforcing the policy')], ['def', T('تعريف السياسة', 'Defining the policy')]], m.tab, function (k) { m.tab = k; tab(); }, M.bar, 'mdl-tabs');
    var S = M.stage({ w: 376, h: 298, max: 420, yaw: M.ar ? 9 : -9, el: 25, oy: 228, draw: function (S) { (m.tab === 'run' ? drawRun : drawDef)(S); }, hit: function (id) { if (id === 'board') go('def'); else if (id.indexOf('.') > 0) pickCell(id); else about(id); } });
    var rb = M.el('div', 'mdl-body'), db = M.el('div', 'mdl-body'); rb.style.marginTop = db.style.marginTop = 0; M.body.appendChild(rb); M.body.appendChild(db);
    var dotBox = M.el('div', ''); rb.appendChild(dotBox);
    var pk = M.el('div', 'mdl-picks'); rb.appendChild(pk);
    function pick(label, key, opts) {
      var l = M.el('label', 'mdl-pick', '<span>' + M.X(label) + '</span>'), s = M.el('select'); opts.forEach(function (o) { var e = M.el('option'); e.value = o[0]; e.textContent = o[1]; s.appendChild(e); });
      s.value = m[key]; s.addEventListener('change', function () { m[key] = s.value; clear(); M.say('ask', H('توقّع: عند أيّ درجةٍ يقف هذا الطلب؟ ثمّ أرسله.', 'Predict: at which step does this request stop? Then send it.')); }); l.appendChild(s); pk.appendChild(l); return s;
    }
    pick(T('من؟', 'Who?'), 'who', Object.keys(WHO).map(function (k) { return [k, WHO[k][0]]; }));
    pick(T('يفعل ماذا؟', 'Doing what?'), 'act', Object.keys(ACT).map(function (k) { return [k, ACT[k][0]]; }));
    pick(T('بأيّ شيء؟', 'To what?'), 'obj', O0.map(function (k) { return [k, OBJ[k][0]]; }));
    pick(T('وبيانات اعتماده', 'With credentials that are'), 'cred', [['ok', T('صحيحة', 'correct')], ['no', T('خاطئة', 'wrong')]]);
    M.btn(H('أرسل الطلب', 'Send the request'), 'go', send, rb);

    var vs = M.seg(T('اقرأ المصفوفة', 'Read the matrix'), [['mat', T('كاملةً', 'Whole')], ['acl', T('عموداً عموداً', 'By column')], ['cap', T('صفّاً صفّاً', 'By row')]], m.view, function (k) { m.view = k; view(); }, db);
    var ed = M.el('div', 'mdl-card'); db.appendChild(ed);
    M.say('info', ''); var log = M.el('div', 'mdl-card'); M.body.appendChild(log);

    function prog() {
      var K = ['s0', 's1', 's2', 'ok'], d = K.map(function (k) { return !!m.got[k]; }), n = d.filter(Boolean).length; dotBox.innerHTML = '';
      M.dots(4, dotBox)(d, -1, n === 4 ? H('أوقفتَ طلباً عند كلّ درجة، ومرّرتَ طلباً', 'You stopped a request at every step and let one through') : H('المهمّة: أوقف طلباً عند كلّ درجة، ثمّ مرّر طلباً إلى مورده', 'Your task: get a request stopped at each step, then one that gets through'));
    }
    function clear() { S.halt(); run = null; v.x = 146; v.z = 0; v.hop = 0; v.obj = 0; v.rule = 0; v.q = -1; for (var i = 0; i < 4; i++) { v.st[i] = 0; v.ok[i] = 1; } S.touch(); }
    function audit() {
      log.hidden = m.tab !== 'run' || !m.log.length; if (log.hidden) return;
      log.innerHTML = '<h5>' + H('سجلّ التدقيق', 'Audit log') + '</h5><table class="mdl-tab"><tbody>' + m.log.map(function (e) { return '<tr' + (e[5] === 3 ? '' : ' class="no"') + '><th><bdi dir="ltr">' + e[0] + '</bdi></th><td>' + M.X(line(e[1], e[2], e[3])) + '</td><td><b>' + (e[5] === 3 ? H('سُمح به', 'allowed') : H('رُفض عند ' + STEP[e[5]][0], 'denied at ' + STEP[e[5]][0].toLowerCase())) + '</b></td></tr>'; }).join('') + '</tbody></table>';
    }
    function send() {
      clear(); var me = run = {}, i = 0, stop = m.who === 'anon' ? 0 : m.cred === 'no' ? 1 : m.pol[m.who][m.obj].indexOf(m.act) < 0 ? 2 : 3, rq = [m.who, m.act, m.obj, m.cred], t = 0;
      M.say('info', H('الطلب في طريقه…', 'The request is on its way…'));
      for (i = 0; i <= Math.min(2, stop); i++) (function (i) {
        S.wait(t, function () { if (run !== me) return; v.q = i; v.hop = 0; S.to(v, 'x', HX[i], 430, { seq: 1 }); S.to(v, 'z', HH[i], 430, { seq: 1, e: 'out' }); S.to(v, 'hop', 1, 430, { seq: 1, e: 'lin' }); if (i === 2) S.to(v, 'rule', 1, 380, { d: 380, seq: 1 }); });
        t += i === 2 ? 980 : 700;
        S.wait(t, function () { if (run !== me) return; v.ok[i] = stop === i ? 0 : 1; S.to(v.st, i, 1, 260, { e: 'back' }); if (i === 2) v.ok[2] = stop === 2 ? 0 : 1; });
        t += 330;
      })(i);
      /* لون الخلية في اللوحة يسبق حكم الدرجة */
      if (stop >= 2) v.ok[2] = stop === 2 ? 0 : 1;
      if (stop === 3) S.wait(t, function () { if (run !== me) return; v.q = 3; S.to(v, 'obj', 1, 420, { seq: 1 }); S.to(v.st, 3, 1, 260, { d: 200, e: 'back' }); });
      S.wait(t + 260, function () {
        if (run !== me) return; m.got[stop === 3 ? 'ok' : 's' + stop] = 1; prog();
        m.log.unshift([new Date().toTimeString().slice(0, 8), rq[0], rq[1], rq[2], rq[3], stop]); m.log = m.log.slice(0, 4); audit();
        var A = low(ACT[rq[1]][0]), O = low(OBJ[rq[2]][0]);
        M.say(stop === 3 ? 'ok' : 'bad', '<p>' + [H('**رُفض عند التعريف.** لا هويّة بهذا الاسم في النظام، فلا أحد يُسأل عن صدقه.', '**Denied at identification.** The system knows no such identity, so there is nobody to verify.'),
          H('**رُفض عند المصادقة.** الاسم معروف، وهو ليس سرّاً، لكنّ صاحب الطلب لم يُثبت أنه هو.', '**Denied at authentication.** The name is known, and it is no secret, but the requester has not proved it is theirs.'),
          H('**رُفض عند التخويل.** ثبتت الهويّة، لكن لا قاعدة تمنح هذا الحقّ (' + A + ': ' + O + '). وما لم تمنحه قاعدةٌ صريحة فهو مرفوض: هذا هو **الرفض الضمني**.', '**Denied at authorization.** The identity is proven, but no rule grants this right (' + A + ': ' + O + '). What no explicit rule grants is denied: this is **implicit deny**.'),
          H('**سُمح به.** في المصفوفة قاعدةٌ صريحة تمنح هذا الحقّ (' + A + ': ' + O + ').', '**Allowed.** An explicit rule in the matrix grants this right (' + A + ': ' + O + ').')][stop] + '</p><p>' + (stop === 3 ? H('ودخل الطلب سجلّ التدقيق باسم صاحبه.', 'The request went into the audit log under its owner\'s name.') : H('ودخل الرفض سجلّ التدقيق أيضاً: فالمحاولات المرفوضة قد تكون أوّل علامات الهجوم.', 'The denial went into the audit log too: denied attempts can be the first sign of an attack.')) + '</p>');
      });
    }
    function about(id) {
      if (run && S.busy()) return; var i = id === 'aud' ? 3 : +id.slice(1);
      M.say('info', '<p>' + [H('**التعريف: من يطلب الوصول؟** يكتب الطالب معرّفه الجامعي. والمعرّف ليس سرّاً، فلا يُثبت شيئاً وحده.', '**Identification: who is asking for access?** The student types a university ID. The ID is no secret, so it proves nothing by itself.'),
        H('**المصادقة: هل هو حقاً من يدّعي؟** يُدخل كلمة مروره ويوافق على طلبٍ في تطبيق المصادقة.', '**Authentication: is it really who they claim to be?** The student enters a password and approves a prompt in an authenticator app.'),
        H('**التخويل: ما الذي يحق له، وبأيّ صلاحية؟** يرى وحدات مقرراته وحدها، ويرفع واجبه دون أن يعدّل درجته.', '**Authorization: what may they do, and with what permission?** The student sees only their own modules, and can submit work but not change a grade.'),
        H('**المساءلة: كيف يُنسب كلّ فعلٍ إلى صاحبه؟** يُسجَّل وقت رفع الواجب وعنوان الجهاز الذي رُفع منه.', '**Accountability: how is each action tied to its owner?** The log keeps the time the work was submitted and the address of the device used.')][i] + '</p>');
    }
    function view(quiet) {
      S.to(v, 'gx', m.view === 'acl' ? 1 : 0, 620); S.to(v, 'gy', m.view === 'cap' ? 1 : 0, 620); if (quiet) return;
      M.say('info', '<p>' + (m.view === 'mat' ? H('المس خليةً لتعدّل حقوقها. وفي مؤسسةٍ حقيقية تكون المصفوفة ضخمةً وأغلب خلاياها فارغة، فلا تُخزَّن كما هي.', 'Touch a cell to edit its rights. In a real organization the matrix is huge and most of its cells are empty, so it is not stored like this.')
        : m.view === 'acl' ? H('صار لكلّ كائنٍ **قائمة تحكّمٍ بالوصول (ACL)** تجيب عن سؤال: من يصل إلى هذا الكائن؟ وهي الأشيع في أنظمة التشغيل.', 'Each object now has an **access control list (ACL)** that answers: who can reach this object? This form is the more common one in operating systems.')
          : H('صار لكلّ ذاتٍ **قائمة قدرات** تجيب عن سؤال: إلى ماذا تصل هذه الذات؟', 'Each subject now has a **capability list** that answers: what can this subject reach?')) + '</p>');
    }
    function pickCell(id) { m.cell = id.split('.'); editor(); S.touch(); }
    function editor() {
      var s = m.cell[0], o = m.cell[1], R = rights(s, o); ed.innerHTML = '<h5>' + M.X(WHO[s][0]) + ' <span class="mdl-x">' + T('‹', '›') + '</span> ' + M.X(OBJ[o][0]) + '</h5>';
      var b = M.el('div', 'mdl-seg def mdl-rights'); ed.appendChild(b);
      (o === 'p' ? ['p'] : ['r', 'w', 'a']).forEach(function (k) {
        var e = M.btn(svg(k) + M.X(ACT[k][0]), '', function () { var cur = rights(s, o); m.pol[s][o] = cur.indexOf(k) < 0 ? 'rwap'.split('').filter(function (x) { return x === k || cur.indexOf(x) >= 0; }).join('') : cur.replace(k, ''); clear(); editor(); after(k); }, b);
        e.setAttribute('aria-pressed', R.indexOf(k) >= 0 ? 'true' : 'false');
      });
      if (JSON.stringify(m.pol) !== JSON.stringify(BOOK)) M.btn(H('أعد مصفوفة الكتاب', 'Restore the book\'s matrix'), 'mdl-undo', function () { m.pol = copy(BOOK); clear(); editor(); view(); }, b);
    }
    function after(k) {
      var s = m.cell[0], o = m.cell[1], on = rights(s, o).indexOf(k) >= 0;
      M.say('info', '<p><b>' + (on ? H('مُنح الحقّ: ', 'Granted: ') : H('نُزع الحقّ: ', 'Removed: ')) + M.X(line(s, k, o)) + '.</b> ' + H('كتبتَ القاعدة مرّةً واحدة، وستُطبَّق على كلّ طلبٍ يأتي بعدها. جرّبها في «إنفاذ السياسة».', 'You wrote the rule once, and it will be applied to every request that follows. Try it under “Enforcing the policy”.') + '</p>');
    }
    function go(k) { tabs.set(k); m.tab = k; tab(); }
    function tab() {
      var r = m.tab === 'run'; rb.hidden = !r; db.hidden = r; clear(); M.body.appendChild(M.out); M.body.appendChild(log); audit();
      if (r) { prog(); M.say('ask', H('توقّع: عند أيّ درجةٍ يقف هذا الطلب؟ ثمّ أرسله.', 'Predict: at which step does this request stop? Then send it.')); } else { editor(); view(); }
    }
    tab();
  },
  notes: function (M) {
    var H = M.H;
    return [[H('من الكتاب', 'From the book'), [
      H('الأجزاء الأربعة وأسئلتها وأمثلتها، ومرحلتا التعريف والإنفاذ: القسم 7.1 والشكل 7.1.', 'The four parts with their questions and examples, and the two phases of definition and enforcement: Section 7.1 and Figure 7.1.'),
      H('المصفوفة وقيمها، وقطعها إلى قوائم تحكّمٍ بالوصول وقوائم قدرات، والرفض الضمني: القسم 7.1.', 'The matrix and its values, cutting it into access control lists and capability lists, and implicit deny: Section 7.1.')]],
      [H('من اختيار النموذج', 'Chosen for the model'), [
        H('الشخص الذي لا حساب له، وبيانات الاعتماد الخاطئة، مثالان أُضيفا ليُرى الرفض عند كلّ درجة.', 'The person with no account and the wrong credentials are examples added so that a denial can be seen at every step.'),
        H('في الواقع لا تخبر شاشة الدخول بأيّ الخطوتين أخفقت، حتى لا يعرف المهاجم أيّ الأسماء موجود.', 'In reality a sign-in screen does not say which of the two steps failed, so that an attacker cannot learn which names exist.')]]];
  }
};
