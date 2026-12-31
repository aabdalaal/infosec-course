/* التشفير المتناظر وغير المتناظر (الفصل 5، القسمان 5.4 و5.5): صندوقٌ يُقفل بمفتاح، ثمّ شبكةٌ تعدّ المفاتيح */
MODELS.keys = {
  title: 'التشفير المتناظر وغير المتناظر', title_en: 'Symmetric and asymmetric encryption',
  lead: 'تريد أليس أن ترسل صندوقاً إلى بوب، وإيف تنسخ كلّ ما يعبر الشبكة. اختر المفتاح الذي تُقفله به، وتوقّع من يفتحه.',
  lead_en: 'Alice wants to send Bob a box, and Eve copies everything that crosses the network. Choose the key that locks it, and predict who can open it.',
  make: function (M) {
    var T = M.T, H = M.H, C = M3.C, a = M.ar ? 1 : -1;
    var K = { k: '#D99200', b: '#0B8A63', al: '#2F66D0' };
    function key(c, full) { return '<svg class="mdl-key" viewBox="0 0 24 24" aria-hidden="true"><circle cx="7.5" cy="12" r="4.6" fill="' + (full ? c : 'none') + '" stroke="' + c + '" stroke-width="2.6"/><path d="M12.4 12H22M18.4 12v4.4M21.4 12v3.2" fill="none" stroke="' + c + '" stroke-width="2.6" stroke-linecap="round"/>' + (full ? '<circle cx="6.6" cy="12" r="1.3" fill="#fff"/>' : '') + '</svg>'; }
    var LOCKS = [['k', T('المفتاح المشترك', 'The shared key'), key(K.k, 1)], ['bp', T('مفتاح بوب العام', 'Bob\'s public key'), key(K.b, 0)], ['as', T('مفتاح أليس الخاص', 'Alice\'s private key'), key(K.al, 1)], ['ap', T('مفتاح أليس العام', 'Alice\'s public key'), key(K.al, 0)]];
    /* [بوب يفتح؟، بماذا، إيف تفتح؟، بماذا، النتيجة] */
    var R = {
      k: [1, T('بالمفتاح نفسه', 'with the same key'), 0, T('لا تملكه', 'does not have it'), 'ok', H('يفتحه بوب بالمفتاح نفسه، ولا تفتحه إيف.', 'Bob opens it with the same key, and Eve cannot.'), H('لكن كيف وصل هذا المفتاح إلى بوب أوّل مرّة دون أن تراه إيف؟ هذه **مشكلة توزيع المفاتيح**.', 'But how did that key reach Bob the first time without Eve seeing it? This is the **key distribution problem**.')],
      bp: [1, T('بمفتاحه الخاص', 'with his private key'), 0, T('معها العام وحده', 'has only the public one'), 'ok', H('أقفلته أليس بمفتاحٍ يعرفه الجميع، ولا يفتحه إلا مفتاح بوب الخاص.', 'Alice locked it with a key everyone knows, and only Bob\'s private key opens it.'), H('هكذا تُحفظ **السريّة** دون سرٍّ يُتَّفق عليه من قبل.', 'This keeps **confidentiality** with no secret agreed in advance.')],
      as: [1, T('بمفتاح أليس العام', 'with Alice\'s public key'), 1, T('بمفتاح أليس العام', 'with Alice\'s public key'), 'info', H('يفتحه كلّ من عنده مفتاح أليس العام، فلا سريّة هنا.', 'Anyone holding Alice\'s public key opens it, so there is no confidentiality here.'), H('لكنّ أحداً غيرها ما كان ليقفله بهذا المفتاح، فهو يُثبت أنّ الرسالة منها. وهذه فكرة **التوقيع الرقمي** (القسم 5.6).', 'But nobody else could have locked it with this key, so it proves the message came from her. That is the idea of the **digital signature** (Section 5.6).')],
      ap: [0, T('لا مفتاح معه يفتحه', 'no key he has fits'), 0, T('لا مفتاح معها يفتحه', 'no key she has fits'), 'bad', H('لا يفتحه إلا مفتاح أليس الخاص، وهو عندها وحدها.', 'Only Alice\'s private key opens it, and only she has it.'), H('فلم يقرأ بوب نفسه الرسالة. من أراد السريّة أقفل بمفتاح **المستقبِل** العام، لا بمفتاحه هو.', 'So Bob himself could not read the message. To keep a secret, lock with the **recipient\'s** public key, not your own.')]
    };
    var m = M.mem; if (!m.tab) { m.tab = 'box'; m.lock = 'k'; m.seen = {}; m.n = 6; m.mode = 'sym'; }
    var v = { t: 0, e: 0, lid: 0, elid: 0, res: 0, show: 1, sym: m.mode === 'sym' ? 1 : 0, spin: 0 }, run = null;
    function col(k) { return k === 'k' ? K.k : k === 'bp' ? K.b : K.al; }

    function chest(S, x, y, z, lid, c, al, s) {
      S.save().move(x, y, z).scale(s || 1);
      S.blob(0, 0, -z / (s || 1) + .4, 34, 26, .22 * al * (1 - Math.min(.7, z / 90)));
      S.box(50, 36, 0, 24, { c: '#8A5A2B', top: '#5B3816', r: 4, a: al });
      S.flat([[-25, -18.2, 7], [25, -18.2, 7]], { open: true, line: 'rgba(255,226,170,.55)', w: 2, a: al }); 
      if (lid > .03) S.flat([[-19, -10, 24.2], [19, -10, 24.2], [19, 10, 24.2], [-19, 10, 24.2]], { fill: '#FFF7DF', line: '#E8CF93', w: 1, a: al });
      S.save().move(0, 18, 24).rotX(lid * 78).move(0, -18, 0).box(52, 38, 0, 9, { c: '#A06A34', r: 5, a: al }).restore();
      S.icon([0, -18.6, 18], .95, function (g) {
        g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 11, 0, 7); g.fill(); g.strokeStyle = c; g.lineWidth = 2.4; g.stroke(); g.fillStyle = c; g.fillRect(-4.8, -1, 9.6, 7);
        g.lineWidth = 2.2; g.beginPath(); if (lid > .5) { g.arc(3, -2.4, 3, Math.PI, Math.PI * 1.9); } else g.arc(0, -1, 3, Math.PI, 0); g.stroke();
      }, al);
      S.restore();
    }
    function drawBox(S) {
      S.blob(0, -6, -14, 214, 132, .26);
      S.box(372, 214, -14, 0, { c: '#D5E1EF', top: '#EDF3FA', r: 34 });
      S.flat([[112 * a, -24, .3], [-112 * a, -24, .3]], { open: true, line: '#C2D1E3', w: 9 }); S.flat([[112 * a, -24, .4], [-112 * a, -24, .4]], { open: true, line: '#fff', w: 1.8, dash: [6, 8] });
      if (v.e > 0) S.flat([[0, -24, .4], [0, -24 + 62 * v.e, .4]], { open: true, line: '#8B5CF6', w: 2.4, dash: [5, 5] });
      var t = v.t, x = (78 - 152 * t) * a, z = 34 * Math.sin(Math.PI * Math.min(1, t)), r = R[m.lock], c = col(m.lock);
      S.sorted([[0, 72, function () { S.person('eve', [-34 * a, 72, 0], 1); }], [140 * a, 4, function () { S.person('alice', [140 * a, 4, 0], 1); }], [-140 * a, 4, function () { S.person('bob', [-140 * a, 4, 0], 1); }]]
        .concat(v.e > .02 ? [[14 * a, 48, function () { chest(S, (6 + 8 * v.e) * a, -24 + 78 * v.e, 0, v.elid, c, .35 + .55 * v.e, .74); }]] : []).concat([[x, -24, function () { chest(S, x, -24, z, v.lid, c, 1); }]]));
      /* من يملك أيّ مفتاح: تحت كلّ شخصية */
      S.tag('kA', { at: [140 * a, -50, 0], cls: 'sm', ay: 0, html: M.X(T('أليس', 'Alice')) + key(K.k, 1) + key(K.al, 1) + key(K.al, 0) });
      if (v.res <= .02) S.tag('kB', { at: [-140 * a, -50, 0], cls: 'sm', ay: 0, html: M.X(T('بوب', 'Bob')) + key(K.k, 1) + key(K.b, 1) + key(K.b, 0) });
      if (v.res <= .02) S.tag('kE', { at: [-34 * a, 72, 78], ay: 1, cls: 'sm', html: M.X(T('إيف', 'Eve')) + key(K.al, 0) + key(K.b, 0) });
      if (v.res > .02) {
        S.tag('rB', { at: [-140 * a, -50, 0], ay: 0, cls: (r[0] ? 'ok' : 'bad') + ' sm two', a: v.res, html: M.X(T('بوب', 'Bob')) + ' <span>' + (r[0] ? '✓ ' : '✕ ') + M.X(r[1]) + '</span>' });
        S.tag('rE', { at: [-34 * a, 72, 78], ay: 1, cls: (r[2] ? 'ok' : 'bad') + ' sm', a: v.res, html: M.X(T('إيف', 'Eve')) + ' <span>' + (r[2] ? '✓ ' : '✕ ') + M.X(r[3]) + '</span>' });
      }
    }
    function drawNet(S) {
      var n = Math.min(m.n, 40), pts = [], i, j, R1 = 122, seg = [], star = [];
      for (i = 0; i < n; i++) { var an = (i / n + v.spin) * Math.PI * 2 - Math.PI / 2; pts.push([R1 * Math.cos(an), R1 * .92 * Math.sin(an)]); }
      S.blob(0, -6, -14, 196, 172, .26);
      S.cyl(164, -14, 0, { c: '#D5E1EF', top: '#EDF3FA' });
      S.ring(150, .3, { line: '#CFDCEA', w: 1 });
      for (i = 0; i < n; i++) { star.push([[pts[i][0], pts[i][1], 9], [0, 0, 20]]); for (j = i + 1; j < n; j++) seg.push([[pts[i][0], pts[i][1], 9], [pts[j][0], pts[j][1], 9]]); }
      if (v.sym > .01) S.mesh(seg, { c: '#C98600', w: n < 9 ? 2.4 : n < 16 ? 1.5 : .8, a: v.sym * (n < 9 ? .95 : n < 16 ? .75 : .42) });
      if (v.sym < .99) S.mesh(star, { c: K.b, w: n < 16 ? 2 : 1.1, a: (1 - v.sym) * .7 });
      var size = n < 14 ? 11 : n < 26 ? 7.5 : 5.4, L = pts.map(function (p, i) { return [p[0], p[1], function () { S.at(p[0], p[1], 0, function () { S.blob(0, 0, .3, size * 1.6, size * 1.4, .22); S.cyl(size, 0, size * .8, { c: '#274B7D' }); S.ball([0, 0, size * 1.75], size * .82, { c: '#4E7FC0' }); if (v.sym < .6 && n < 14) S.icon([size + 5, -6, 5], .62, glyph(K.b), 1 - v.sym); }); }]; });
      if (v.sym < .98) L.push([0, 0, function () { S.at(0, 0, 0, function () { S.blob(0, 0, .3, 40, 34, .24 * (1 - v.sym)); S.box(66, 20, 0, 40 * (1 - v.sym), { c: '#0F766E', r: 4, a: 1 - v.sym }); if (v.sym < .3) { S.front(T('المفاتيح العامة', 'Public keys'), 0, -10.4, 25, 10.4, { c: '#fff', fit: 58 }); S.front(T('منشورة', 'published'), 0, -10.4, 12, 8.4, { c: 'rgba(255,255,255,.82)', fit: 56 }); } }); }]);
      S.sorted(L);
      S.tag('cnt', { at: [0, 0, 0], dx: 118 * a, dy: -146, py: S.W < 400 && !M.ar ? 32 : 0, cls: 'count', html: '<span>' + (m.mode === 'sym' ? H('مفاتيح سرّية مشتركة', 'shared secret keys') : H('أزواج مفاتيح', 'key pairs')) + '</span><bdi class="mdl-big" dir="ltr">' + M.num(count()) + '</bdi>' });
    }
    function glyph(c) { return function (g) { g.strokeStyle = c; g.lineWidth = 2.8; g.beginPath(); g.arc(-5, 0, 4.4, 0, 7); g.moveTo(-.6, 0); g.lineTo(9, 0); g.moveTo(5.4, 0); g.lineTo(5.4, 4); g.stroke(); }; }
    function count() { return m.mode === 'sym' ? m.n * (m.n - 1) / 2 : m.n; }

    M.seg(T('ما تريد أن تجرّبه', 'What to try'), [['box', T('من يفتح الصندوق؟', 'Who opens the box?')], ['net', T('كم مفتاحاً نحتاج؟', 'How many keys?')]], m.tab, function (k) { m.tab = k; v.show = 0; S.to(v, 'show', 1, 300); tab(); }, M.bar, 'mdl-tabs');
    var S = M.stage({ w: 392, h: 292, max: 400, yaw: M.ar ? 9 : -9, el: 33, oy: 178, draw: function (S) { (m.tab === 'box' ? drawBox : drawNet)(S); } });
    var box = M.el('div', 'mdl-body'), net = M.el('div', 'mdl-body'); box.style.marginTop = net.style.marginTop = 0; M.body.appendChild(box); M.body.appendChild(net);
    var dotBox = M.el('div', ''); box.appendChild(dotBox);
    M.seg(T('تُقفله أليس بـ', 'Alice locks it with'), LOCKS, m.lock, function (k) { m.lock = k; reset(); ask(); }, box);
    M.btn(H('أرسل الصندوق', 'Send the box'), 'go', send, box);
    M.seg(T('نوع التشفير', 'Kind of encryption'), [['sym', T('متناظر', 'Symmetric'), key(K.k, 1)], ['asym', T('غير متناظر', 'Asymmetric'), key(K.b, 0)]], m.mode, function (k) { m.mode = k; S.to(v, 'sym', k === 'sym' ? 1 : 0, 560); tell(); }, net);
    var rg = M.el('div', 'mdl-row', '<div class="mdl-lab">' + H('عدد المستخدمين', 'Number of users') + '</div>'), rw = M.el('div', 'mdl-range'), inp = M.el('input'), out = M.el('output');
    inp.type = 'range'; inp.min = 2; inp.max = 40; inp.value = Math.min(40, m.n); inp.setAttribute('aria-label', T('عدد المستخدمين', 'Number of users')); rw.appendChild(inp); rw.appendChild(out);
    inp.addEventListener('input', function () { m.n = +inp.value; S.to(v, 'spin', (m.n % 2 ? .012 : -.012), 260); tell(); });
    var pre = M.el('div', 'mdl-pre'); [100, 30000].forEach(function (n) { M.btn('<bdi>' + M.num(n) + '</bdi>', '', function () { m.n = n; inp.value = 40; tell(); }, pre); }); rw.appendChild(pre); rg.appendChild(rw); net.appendChild(rg);

    function reset() { S.halt(); run = null; v.t = 0; v.e = 0; v.lid = 0; v.elid = 0; v.res = 0; S.touch(); }
    function prog() { var d = LOCKS.map(function (l) { return !!m.seen[l[0]]; }), n = d.filter(Boolean).length; dotBox.innerHTML = ''; M.dots(4, dotBox)(d, -1, n === 4 ? H('جرّبتَ المفاتيح الأربعة', 'You have tried all four keys') : H('جرّب المفاتيح الأربعة', 'Try all four keys')); }
    function ask() { M.say('ask', H('توقّع قبل الإرسال: هل يفتحه بوب؟ وهل تفتحه إيف؟', 'Predict before you send it: can Bob open it? Can Eve?')); }
    function send() {
      reset(); var me = run = {}, r = R[m.lock]; M.say('info', H('الصندوق في الشبكة، وإيف تنسخه…', 'The box is on the network, and Eve is copying it…'));
      S.to(v, 't', 1, 1500, { seq: 1 });
      S.wait(720, function () { if (run === me) S.to(v, 'e', 1, 700, { seq: 1 }); });
      S.wait(1650, function () { if (run !== me) return; S.to(v, 'res', 1, 240); if (r[0]) S.to(v, 'lid', 1, 620, { e: 'back' }); if (r[2]) S.to(v, 'elid', 1, 620, { e: 'back' }); });
      S.wait(1900, function () {
        if (run !== me) return; m.seen[m.lock] = 1; prog();
        M.say(r[4], '<p><b>' + r[5] + '</b> ' + r[6] + '</p>' + (Object.keys(m.seen).length === 4 ? '<p>' + H('ما يُقفل بأحد المفتاحين لا يفتحه إلا الآخر. ويعمل النوعان معاً في التشفير الهجين: المتناظر السريع للبيانات، وغير المتناظر لمفتاحها وحده (الشكل 5.7).', 'What one key of the pair locks, only the other opens. The two kinds work together in hybrid encryption: fast symmetric encryption for the data, asymmetric for its key alone (Figure 5.7).') + '</p>' : ''));
      });
    }
    function tell() {
      var sym = m.mode === 'sym', big = m.n === 30000; out.innerHTML = M.num(m.n); S.touch();
      M.say(sym ? (big ? 'bad' : 'info') : 'ok', '<p>' + (sym
        ? H('لكلّ اثنين مفتاحٌ سرّيٌّ بينهما، فعدد المفاتيح ', 'Every two people need a secret key between them, so the number of keys is ') + '<bdi class="mth" dir="ltr">' + M.num(m.n) + ' × ' + M.num(m.n - 1) + ' ÷ 2 = <b>' + M.num(count()) + '</b></bdi>.' + (big ? ' ' + H('هذه جامعةٌ من 30 ألف طالبٍ وموظف: نحو 450 مليون مفتاح، يجب أن يصل كلٌّ منها سرّاً.', 'This is a university of 30 thousand students and staff: about 450 million keys, each of which must be delivered in secret.') : '')
        : H('يكفي كلّ مستخدمٍ زوجٌ واحد: ينشر مفتاحه العام، ولا يغادر الخاصُّ جهازه.', 'One pair per user is enough: the public key is published, and the private key never leaves its owner.') + (big ? ' ' + H('فتكفي الجامعةَ نفسها 30 ألف زوج.', 'So 30 thousand pairs are enough for the same university.') : ''))
        + '</p>' + (m.n > 40 ? '<p>' + H('يعرض المجسّم أربعين منهم.', 'The model draws forty of them.') + '</p>' : ''));
    }
    function tab() { box.hidden = m.tab !== 'box'; net.hidden = m.tab === 'box'; reset(); if (m.tab === 'box') { prog(); ask(); } else tell(); M.body.appendChild(M.out); }
    M.say('ask', ''); tab();
  },
  notes: function (M) {
    var H = M.H;
    return [[H('من الكتاب', 'From the book'), [
      H('المفتاح الواحد وزوج المفاتيح، ومشكلة التوزيع، وصيغة `n(n − 1) ÷ 2`، ومثالا 100 مستخدم و30 ألفاً: القسمان 5.4 و5.5.', 'One key versus a key pair, the distribution problem, the formula `n(n − 1) ÷ 2` and the examples of 100 and 30 thousand users: Sections 5.4 and 5.5.'),
      H('أدوار أليس وبوب وإيف: القسم 5.1 والشكل 5.1.', 'The roles of Alice, Bob and Eve: Section 5.1 and Figure 5.1.')]],
      [H('من اختيار النموذج', 'Chosen for the model'), [
        H('الصندوق والقفل تشبيه. وفي الواقع لا يُشفَّر الملفّ كلّه بالمفتاح الخاص للتوقيع، بل خلاصته وحدها (القسم 5.6).', 'The box and the lock are an analogy. In reality a signature does not encrypt the whole file with the private key, only its digest (Section 5.6).')]]];
  }
};
