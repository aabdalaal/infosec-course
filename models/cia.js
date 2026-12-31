/* ثالوث CIA (الفصل 1، القسم 1.4، الشكل 1.4): منصّةٌ على ثلاثة أركان، تميل حين يسقط ركن ولا تستوي إلا بأداته */
MODELS.cia = {
  title: 'ثالوث CIA', title_en: 'The CIA triad',
  lead: 'سجلات الطلبة على منصّةٍ تحملها ثلاثة أركان. اقرأ الواقعة، ثمّ المس الركن الذي تُسقطه، وأعده بأداته.',
  lead_en: 'Student records rest on a platform held up by three pillars. Read what happened, touch the pillar it brings down, then raise it again with its tool.',
  make: function (M) {
    var T = M.T, H = M.H, C = M3.C, HP = 74;
    var P = {
      C: { x: 0, y: 76, c: C.navy, n: T('السريّة', 'Confidentiality'), d: [0, 1] },
      I: { x: 80, y: -44, c: C.teal, n: T('السلامة', 'Integrity'), d: [.86, -.5] },
      A: { x: -80, y: -44, c: C.amber, n: T('التوافر', 'Availability'), d: [-.86, -.5] }
    }, KEYS = ['C', 'I', 'A'];
    var PROPS = [T('الأصالة', 'Authenticity'), T('المساءلة', 'Accountability'), T('عدم الإنكار', 'Non-repudiation'), T('الخصوصية', 'Privacy')];
    var EV = [
      { p: 'C', t: H('أُرسل ملفٌّ حسّاس إلى عنوان بريدٍ خاطئ.', 'A sensitive file was emailed to the wrong address.'),
        why: H('كُشفت المعلومة لمن لا يحقّ له الاطّلاع عليها، وإن لم يقصد أحدٌ ضرراً.', 'The information was disclosed to someone with no right to see it, even though nobody meant any harm.') },
      { p: 'A', t: H('أغرقت طلباتٌ مزيّفة خادم التسجيل حتى توقّف.', 'Fake requests flooded the registration server until it stopped.'),
        why: H('البيانات سرّيةٌ وصحيحة كما كانت، لكنّ أصحابها لا يصلون إليها وقت الحاجة.', 'The data is as secret and as correct as before, but the people entitled to it cannot reach it when they need it.') },
      { p: 'I', t: H('عُدّلت درجةٌ في السجلّ دون تخويل، ولم يلاحظ أحد.', 'A grade in the register was changed without authorisation, and nobody noticed.'),
        why: H('التعديل الصامت أخطر أحياناً من الحذف: يواصل صاحب البيانات قراراته عليها وهي فاسدة.', 'Silent modification is sometimes worse than deletion: the owner keeps deciding on data that is already corrupt.') },
      { p: 'C', t: H('عام 2013 سُرقت بيانات حسابات Yahoo كلّها، وعددها نحو ثلاثة مليارات.', 'In 2013 the data of every Yahoo account was stolen, about three billion of them.'),
        why: H('انكشفت بيانات الناس لمن سرقها، ولم يُعرف حجم الانكشاف كاملاً إلا عام 2017.', 'People\'s data was exposed to whoever stole it, and the full scale was not known until 2017.') },
      { p: 'I', t: H('عبثت دودة Stuxnet بأوامر أجهزة الطرد المركزي، وعرضت على المشغّلين قراءاتٍ طبيعية.', 'The Stuxnet worm tampered with the commands of centrifuges while showing operators normal readings.'),
        why: H('تغيّرت الأوامر دون تخويل وكذبت القراءات، فلم يعد ما يراه المشغّل صحيحاً.', 'Commands were changed without authorisation and the readings lied, so what the operator saw was no longer true.') },
      { p: 'A', t: H('في فبراير 2017 أوقف أمرٌ أُدخل خطأً أثناء الصيانة خدمة Amazon S3 ساعات.', 'In February 2017 a mistyped maintenance command took Amazon S3 down for hours.'),
        why: H('تعطّلت مواقع وتطبيقات كثيرة، ولم يكن وراء ذلك مهاجمٌ أصلاً.', 'Many sites and applications went down with it, and there was no attacker behind it at all.') }
    ];
    var TOOL = {
      C: H('التشفير', 'Encryption'), I: H('دوالّ الاختزال والتوقيع الرقمي', 'Hash functions and digital signatures'), A: H('التكرار وترشيح الحركة', 'Redundancy and traffic filtering')
    };
    /* الركن الساقط، ثمّ الأداة التي اختيرت له خطأً */
    var MISS = {
      CI: H('الاختزال والتوقيع يكشفان التعديل، ولا يخفيان المحتوى عن قارئه.', 'Hashing and signing reveal a change; they do not hide the content from a reader.'),
      CA: H('التكرار يُبقي الخدمة عاملة، ولا يمنع أحداً من القراءة.', 'Redundancy keeps the service running; it stops nobody from reading.'),
      IC: H('التشفير وحده يخفي المحتوى ولا يمنع العبث به (القسم 5.4).', 'Encryption alone hides the content but does not prevent tampering (Section 5.4).'),
      IA: H('التكرار ينسخ البيانات كما هي، فينقل التعديل إلى النسخة الثانية.', 'Redundancy copies the data as it is, so the change travels to the second copy.'),
      AC: H('التشفير لا يعيد خدمةً متوقّفة، وضياع مفتاحه يوقف غيرها (القسم 5.2).', 'Encryption does not bring back a stopped service, and losing its key can stop another one (Section 5.2).'),
      AI: H('الاختزال والتوقيع يثبتان صحّة البيانات، ولا يوصلانها إلى أصحابها.', 'Hashing and signing prove the data is correct; they do not deliver it to its owners.')
    };
    var m = M.mem; if (m.i == null) { m.i = 0; m.done = []; m.ph = 'ask'; m.down = null; }
    var h = { C: 1, I: 1, A: 1 }, v = { s: 0, f: { C: 0, I: 0, A: 0 }, up: 1, dir: [0, 0], ringA: 0, ring: null };
    if (m.down) { h[m.down] = 0; v.s = 1; v.dir = P[m.down].d; v.f[m.down] = 1; }

    var tri = M3.rpoly([[-134, -70], [134, -70], [0, 142]], 40);
    function top(k) { return 8 + HP * (.36 + .64 * h[k]) + 7; }
    function pillar(S, k) {
      var p = P[k], f = v.f[k], c = M3.mix(p.c, '#7C8798', f * .55), z = top(k) - 7;
      S.hit(k).at(p.x, p.y, 0, function () {
        S.blob(0, -3, .4, 40, 34, .24);
        S.box(50, 50, 0, 8, { c: c, r: 10 });
        S.box(31, 31, 8, z, { c: c, r: 6 });
        S.front(k, 0, -15.7, 8 + (z - 8) / 2, 22, { c: k === 'A' ? '#4A3300' : '#FFFFFF', a: .95 });
        if (f > 0) {
          S.flat([[-9, -15.8, z - 2], [-3, -15.8, z - 11], [-8, -15.8, z - 17], [1, -15.8, z - 26]], { open: true, line: '#8E1A21', w: 1.7, a: f });
          S.flat([[8, -15.8, z], [4, -15.8, z - 8], [10, -15.8, z - 14]], { open: true, line: '#8E1A21', w: 1.5, a: f });
        }
        S.box(44, 44, z, z + 7, { c: c, r: 9 });
      }).hit();
    }
    function draw(S) {
      S.blob(6, -10, -22, 206, 168, .26);
      S.box(290, 250, -22, 0, { c: '#D5E1EF', top: '#EDF3FA', r: 30, edge: .9 });
      S.flat(M3.rrect(262, 222, 20).map(function (p) { return [p[0], p[1], .2]; }), { line: '#CFDCEA', w: 1.1 });
      var xs = [99, 33, -33, -99]; PROPS.forEach(function (t, i) { S.front(t, M.ar ? xs[i] : -xs[i], -125.4, -11, M.ar ? 11.5 : 10, { c: '#4A6488', w: 700, fit: 59 }); });
      S.sorted(KEYS.map(function (k) { return [P[k].x, P[k].y, function () { pillar(S, k); }]; }));
      /* إطار المنصّة من رؤوس الأركان الثلاثة: تميل نحو الأقصر */
      var a = [P.A.x, P.A.y, top('A')], b = [P.I.x, P.I.y, top('I')], c = [P.C.x, P.C.y, top('C')],
          e1 = norm(sub(b, a)), n = norm(cross(sub(b, a), sub(c, a))), e2 = cross(n, e1), o = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3];
      S.save().basis(o, e1, e2, n).move(0, 0, (1 - v.up) * 120);
      S.prism(tri, 0, 12, { c: '#B9CCE2', top: '#EAF1F9', edge: 1, a: .3 + .42 * v.up, line: 'rgba(120,150,190,.55)' });
      S.flat(M3.rpoly([[-114, -59], [114, -59], [0, 121]], 32).map(function (p) { return [p[0], p[1], 12.2]; }), { line: '#D6E1EE', w: 1.1 });
      S.floor(T('سجلات الطلبة', 'Student records'), 0, -47, 12.3, 15, { c: '#38567F', fit: 150 });
      S.save().move(v.dir[0] * v.s * 34, 14 + v.dir[1] * v.s * 34, 12);
      S.blob(0, -2, .3, 42, 36, .28);
      S.cyl(29, 1, 12, { c: '#3C6BA8' }).cyl(29, 14.5, 25.5, { c: '#5587C6' }).cyl(29, 28, 39, { c: '#86AEDF' });
      S.ring(20, 39.2, { line: 'rgba(255,255,255,.75)', w: 1.2 });
      S.restore();
      S.restore();
      if (v.ring && v.ringA > 0) S.at(P[v.ring].x, P[v.ring].y, .6, function () { S.ring(30 + 26 * (1 - v.ringA), 0, { line: '#16938F', w: 3, a: v.ringA }); });
      /* أسماء الأركان أزرارٌ يختار بها الطالب */
      var ask = m.ph === 'ask';
      [['C', 0, 142, top('C') + 34, .5, 1], ['I', 108, -46, 40, 0, .5], ['A', -108, -46, 40, 1, .5]].forEach(function (g) {
        var k = g[0], dn = m.down === k;
        S.tag(k, { at: [g[1], g[2], g[3]], ax: g[4], ay: g[5], px: k === 'C' && !M.ar && S.W < 400 ? -28 : 0, on: function () { guess(k); }, off: !ask,
          cls: dn ? 'bad' : v.ring === k && m.ph === 'done' ? 'ok' : ask ? 'ask' : '', html: '<i style="color:' + P[k].c + '"></i>' + M.X(P[k].n) });
      });
    }
    function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
    function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
    function norm(a) { var l = Math.hypot(a[0], a[1], a[2]); return [a[0] / l, a[1] / l, a[2] / l]; }

    var dots = M.dots(EV.length), ev = M.el('p', 'mdl-event'); M.bar.appendChild(ev); ev.style.flex = '1 1 100%'; ev.setAttribute('aria-live', 'polite');
    var S = M.stage({ w: 372, h: 330, max: 400, yaw: -9, el: 29, oy: 212, draw: draw, hit: guess,
      enter: function (S) { if (!m.seen) { m.seen = 1; v.up = 0; S.to(v, 'up', 1, 900, { e: 'back' }); } } });
    var tools = M.el('div', 'mdl-opts'); M.say('info', ''); M.body.appendChild(tools);
    var next = M.btn('', 'go', go); next.hidden = true;

    function paint() {
      ev.innerHTML = EV[m.i].t; dots(m.done, m.i, H('الواقعة ' + (m.i + 1) + ' من ' + EV.length, 'Incident ' + (m.i + 1) + ' of ' + EV.length));
      tools.innerHTML = ''; next.hidden = m.ph !== 'done';
      if (m.ph === 'ask') M.say('ask', H('أيّ ركنٍ يسقط؟ المس اسمه أو عموده في المجسّم.', 'Which pillar falls? Touch its name or its column in the model.'));
      if (m.ph === 'fix') KEYS.forEach(function (k) { M.btn(TOOL[k], '', function () { fix(k, this); }, tools); });
      if (m.ph === 'done') next.innerHTML = m.done.filter(Boolean).length === EV.length ? H('ابدأ من جديد', 'Start again') : H('الواقعة التالية', 'Next incident');
      S.touch();
    }
    function guess(k) {
      if (m.ph !== 'ask' || !P[k]) return;
      var e = EV[m.i], ok = k === e.p; m.ph = 'fix'; m.down = e.p; m.ok = ok;
      v.ring = null; v.dir = P[e.p].d; S.halt();
      S.to(h, e.p, 0, 620, { e: 'in' }); S.to(v.f, e.p, 1, 380, { d: 200 }); S.to(v, 's', 1, 700, { d: 180, e: 'back' });
      paint();
      M.say(ok ? 'ok' : 'bad', '<p><b>' + (ok ? H('نعم، سقطت ' + P[e.p].n + '.', 'Yes, ' + P[e.p].n.toLowerCase() + ' fell.') : H('ليس هذا الركن. الذي سقط: ' + P[e.p].n + '.', 'Not this one. What fell is ' + P[e.p].n.toLowerCase() + '.')) + '</b> ' + e.why + '</p><p>'
        + H('مالت المنصّة كلّها، لا ركنٌ واحد. بأيّ أداةٍ تعيده؟', 'The whole platform tilted, not just one corner. Which tool raises the pillar again?') + '</p>');
    }
    function fix(k, b) {
      var d = m.down;
      if (k !== d) { b.className += ' wrong'; b.disabled = true; M.say('bad', '<p>' + MISS[d + k] + ' ' + H('جرّب أداةً أخرى.', 'Try another tool.') + '</p>'); return; }
      m.ph = 'done'; m.down = null; m.done[m.i] = true; v.ring = d; v.ringA = 1; S.halt();
      S.to(h, d, 1, 760, { e: 'back' }); S.to(v.f, d, 0, 420, { d: 120 }); S.to(v, 's', 0, 760, { e: 'back' }); S.to(v, 'ringA', 0, 1100, { d: 250, e: 'out' });
      paint();
      if (m.done.filter(Boolean).length === EV.length) M.say('ok', '<p><b>' + H('ستّ وقائع، وثلاثة أركان، ولكلّ ركنٍ أداته.', 'Six incidents, three pillars, and each pillar has its own tool.') + '</b> '
        + H('وتكمّل الثالوثَ أربع خصائص محفورة على القاعدة: **الأصالة** أن يكون الطرف ما يدّعيه، و**المساءلة** أن يُنسب كلّ فعلٍ إلى صاحبه، و**عدم الإنكار** ألّا يستطيع التبرّؤ منه، و**الخصوصية** أن يتحكّم المرء في بياناته.',
            'Four properties engraved on the base complete the triad: **authenticity**, that a party is what it claims to be; **accountability**, that every action is traced to whoever did it; **non-repudiation**, that they cannot deny it; and **privacy**, that people control their own data.') + '</p>');
      else M.say('ok', '<p><b>' + H('استوت المنصّة.', 'The platform is level again.') + '</b> ' + TOOL[d] + ' ' + H('أداة ' + P[d].n + '.', d === 'C' ? 'is the tool for confidentiality.' : d === 'I' ? 'are the tools for integrity.' : 'are the tools for availability.') + '</p>');
    }
    function go() {
      if (m.done.filter(Boolean).length === EV.length) { m.done = []; m.i = 0; } else { do { m.i = (m.i + 1) % EV.length; } while (m.done[m.i]); }
      m.ph = 'ask'; m.down = null; v.ring = null; paint();
      M.host.scrollIntoView && 0;
    }
    paint();
    if (m.ph === 'fix') M.say('info', H('بأيّ أداةٍ تعيد الركن؟', 'Which tool raises the pillar again?'));
    else if (m.ph === 'done') M.say('ok', H('استوت المنصّة.', 'The platform is level again.'));
  },
  notes: function (M) {
    var H = M.H;
    return [[H('من الكتاب', 'From the book'), [
      H('الأركان الثلاثة بألوانها الثابتة، والخصائص الأربع المكمّلة: القسم 1.4 والشكل 1.4.', 'The three pillars in their fixed colours and the four complementary properties: Section 1.4 and Figure 1.4.'),
      H('أداة كلّ ركن: جدول القسم 1.2. ووقائع Yahoo وStuxnet وAmazon S3: مربع «من الواقع» في القسم 1.4.', 'The tool for each pillar: the table in Section 1.2. The Yahoo, Stuxnet and Amazon S3 cases: the “From the field” box in Section 1.4.')]],
      [H('من اختيار النموذج', 'Chosen for the model'), [
        H('صورة المنصّة والأعمدة، وواقعتا خادم التسجيل وتعديل الدرجة، مثالان من بيئة الجامعة.', 'The image of a platform on columns, and the registration-server and changed-grade cases, which are campus examples.'),
        H('أكثر الوقائع تمسّ أكثر من ركن، والنموذج يُسقط ما انتُهك أوّلاً.', 'Most incidents touch more than one pillar; the model drops the one violated first.')]]];
  }
};
