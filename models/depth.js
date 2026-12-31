/* الدفاع في العمق (الفصل 1، القسم 1.5، الشكل 1.5): ثماني طبقات تُنزع وتُعاد، وهجومٌ ينزل حتى توقفه إحداها */
MODELS.depth = {
  title: 'الدفاع في العمق', title_en: 'Defence in depth',
  lead: 'ثماني طبقاتٍ فوق بيانات الجامعة. أطلق هجوماً وانظر من يوقفه، ثمّ المس تلك الطبقة لتنزعها، وأطلقه من جديد.',
  lead_en: 'Eight layers above the university\'s data. Launch an attack and see what stops it, then touch that layer to remove it and launch again.',
  make: function (M) {
    var T = M.T, H = M.H, C = M3.C, W = 218, D = 104, TH = 17, GAP = 10.5, Z0 = 62;
    /* الثلاث الأولى بشرية وإدارية ومادية، والخمس بعدها تقنية */
    var LAY = [
      ['phys', T('الأمن المادي', 'Physical security'), H('صدّه الأمن المادي', 'Physical security kept it out')], ['pol', T('السياسات', 'Policies'), ''], ['train', T('التدريب', 'Training'), H('صدّه التدريب', 'Training kept it out')],
      ['fw', T('جدار الحماية', 'Firewall'), ''], ['seg', T('تقسيم الشبكة', 'Network segmentation'), H('حصره تقسيم الشبكة', 'Network segmentation contained it')],
      ['mfa', T('المصادقة متعددة العوامل', 'Multi-factor authentication'), H('أوقفته المصادقة متعددة العوامل', 'Multi-factor authentication stopped it')],
      ['enc', T('التشفير', 'Encryption'), H('أبطله التشفير', 'Encryption defeated it')], ['mon', T('المراقبة', 'Monitoring'), H('كشفته المراقبة', 'Monitoring caught it')]];
    /* لكلّ هجومٍ وطبقة: [هل توقفه؟، لماذا] */
    var ENC = H('نسخ الملفات فوجدها مشفّرة، ولا مفتاح معه.', 'It copied the files and found them encrypted, with no key.'),
        MON = H('رُصد نقلٌ غير معتاد للبيانات، فعزل الفريق الحساب.', 'An unusual data transfer was spotted, and the team isolated the account.');
    var ATK = {
      cred: { n: T('كلمة مرور مورّدٍ مسروقة', 'A supplier\'s stolen password'), l: {
        phys: [0, H('دخل عبر الإنترنت، لا من الباب.', 'It came over the internet, not through the door.')], pol: [0, H('حساب المورّد معتمدٌ في السياسة.', 'The policy recognises the supplier\'s account.')],
        train: [0, H('وقع الخطأ عند المورّد، لا عند موظّفينا.', 'The mistake was made at the supplier, not by our staff.')], fw: [0, H('بوابة المورّدين مسموحٌ بها في القواعد.', 'The rules allow the supplier portal.')],
        seg: [0, H('في التقسيم ثغرة: وصلةٌ من البوابة إلى الداخل.', 'There is a gap in the segmentation: a link from the portal to the inside.')], mfa: [1, H('كلمة المرور صحيحة، لكنّ العامل الثاني عند صاحبه.', 'The password is correct, but the second factor is still with its owner.')], enc: [1, ENC], mon: [1, MON] } },
      phish: { n: T('رسالة تصيّدٍ إلى موظف', 'A phishing email to an employee'), l: {
        phys: [0, H('وصلت بالبريد، لا من الباب.', 'It arrived by email, not through the door.')], pol: [0, H('تمنع السياسة فتح المريب، لكنّها لا توقف نقرة.', 'The policy forbids opening suspicious mail, but it cannot stop a click.')],
        train: [1, H('عرفها الموظف المدرَّب وأبلغ عنها.', 'The trained employee recognised it and reported it.')], fw: [0, H('البريد مسموحٌ به، والاتصال خرج من الداخل.', 'Mail is allowed in, and the connection went out from the inside.')],
        seg: [1, H('بقي المهاجم في قسم الجهاز المصاب، ولم يبلغ الخوادم.', 'The attacker stayed in the infected machine\'s segment and never reached the servers.')], mfa: [1, H('سرق كلمة المرور وحدها، والدخول يطلب عاملاً ثانياً.', 'It stole only the password, and signing in asks for a second factor.')], enc: [1, ENC], mon: [1, MON] } },
      laptop: { n: T('حاسوبٌ محمول مسروق', 'A stolen laptop'), l: {
        phys: [1, H('لم يخرج الجهاز من المكتب المقفل.', 'The laptop never left the locked office.')], pol: [0, H('تُلزم السياسة بالإبلاغ عن فقده، ولا تعيده.', 'The policy requires reporting the loss; it does not bring the laptop back.')],
        train: [0, H('أبلغ صاحبه سريعاً، لكنّ القرص في يد السارق.', 'Its owner reported it quickly, but the disk is in the thief\'s hands.')], fw: [0, H('الجهاز خارج الشبكة كلّها.', 'The laptop is outside the network altogether.')],
        seg: [0, H('لا يحتاج السارق إلى الشبكة.', 'The thief does not need the network.')], mfa: [0, H('يقرأ السارق القرص مباشرةً، دون تسجيل دخول.', 'The thief reads the disk directly, without signing in.')],
        enc: [1, H('القرص مشفّرٌ كلّه، فلا يُقرأ منه شيءٌ دون المفتاح.', 'The whole disk is encrypted, so nothing on it can be read without the key.')], mon: [0, H('لا ترى المراقبة جهازاً غير متصل.', 'Monitoring cannot see a device that is offline.')] } }
    };
    var m = M.mem; if (!m.atk) { m.atk = 'cred'; m.off = {}; m.found = { cred: {}, phish: {}, laptop: {} }; }
    var v = { on: [], z: null, mark: {}, fall: [], core: 0, rip: 0, ripZ: 0 }, run = null;
    LAY.forEach(function (l, i) { v.on[i] = m.off[l[0]] ? 0 : 1; v.fall[i] = 1; });
    function z(i) { return Z0 + (7 - i) * (TH + GAP); }
    var BX = M.ar ? -78 : 78, BY = -D / 2 + 13, TOP = z(0) + TH, slab = M3.rrect(W, D, 13), face = [[-W / 2, -D / 2], [W / 2, -D / 2]];

    function draw(S) {
      S.blob(4, -6, -20, 178, 130, .28);
      S.box(262, 160, -20, 0, { c: '#D5E1EF', top: '#EDF3FA', r: 26 });
      S.front(T('بيانات الجامعة وأنظمتها', 'University data and systems'), 0, -80.4, -10, 12, { c: '#38567F', fit: 210 });
      /* البيانات والأنظمة تحت الطبقات */
      var cc = M3.mix('#5587C6', C.crimson, v.core);
      S.blob(-34, -6, .4, 44, 34, .25); S.blob(40, -4, .4, 48, 34, .25);
      S.at(-34, 0, 0, function () { S.cyl(27, 1, 14, { c: M3.mix('#3C6BA8', C.crimson, v.core) }).cyl(27, 17, 30, { c: cc }).cyl(27, 33, 46, { c: M3.mix('#86AEDF', C.crimson, v.core * .85) }); });
      S.at(40, 0, 0, function () {
        S.box(62, 44, 1, 46, { c: M3.mix('#C9D7E8', '#E9B9BC', v.core), r: 5 });
        for (var q = 0; q < 3; q++) { S.flat([[-24, -22.4, 11 + q * 13], [10, -22.4, 11 + q * 13]], { open: true, line: '#5E7EA6', w: 3.2 }); S.flat([[21, -22.4, 11 + q * 13], [21.1, -22.4, 11 + q * 13]], { open: true, line: v.core > .5 ? C.crimson : '#22A06B', w: 4 }); }
      });
      if (v.z != null && v.z < Z0) S.beam([[BX, BY, Z0], [BX, BY, Math.max(v.z, 48)]], { w: 3.6, head: v.z <= 48 });
      for (var i = 7; i >= 0; i--) layer(S, i);
      if (v.z != null && v.z < TOP + 40) S.beam([[BX, BY, TOP + 34], [BX, BY, Math.max(v.z, TOP)]], { w: 3.6, head: v.z >= TOP - 1 && v.z > TOP + 2 });
      S.blob(BX, BY, TOP + .5, 20, 12, .18);
      S.person('mallory', [BX, BY, TOP + 38], .6);
      S.tag('atk', { at: [BX + (M.ar ? 26 : -26), BY, TOP + 62], ax: M.ar ? 0 : 1, ay: .5, cls: 'bad sm', html: M.X(ATK[m.atk].n) });
    }
    function layer(S, i) {
      var id = LAY[i][0], on = v.on[i], zz = z(i) + (1 - v.fall[i]) * 90, side = (1 - on) * (M.ar ? 28 : -28), mk = v.mark[id], hum = i < 3,
          c = hum ? '#D9B872' : M3.mix('#2B5C93', C.teal, (i - 3) / 4), stop = mk && mk.s === 1;
      if (stop) c = M3.mix(c, '#0F766E', .9 * mk.a);
      S.hit(id).at(side, 0, zz, function () {
        if (on < .98) S.flat(slab.map(function (p) { return [p[0], p[1], TH / 2]; }), { line: '#8FA6C2', w: 1.2, dash: [4, 4], a: 1 - on, fill: 'rgba(255,255,255,.25)' });
        if (on > .02) S.prism(slab, 0, TH, { c: c, a: v.fall[i] * on * (stop ? 1 : .96), edge: 1 });
        S.front(LAY[i][1], M.ar ? 12 : -8, -D / 2 - .3, TH / 2, 12.6, { c: on > .5 ? (hum && !stop ? '#3E2C05' : '#fff') : '#6B80A0', fit: 150, a: Math.max(.55, on) * v.fall[i] });
        S.front(String(i + 1), M.ar ? W / 2 - 13 : -W / 2 + 13, -D / 2 - .3, TH / 2, 11, { c: on > .5 ? (hum && !stop ? '#6B4E12' : 'rgba(255,255,255,.8)') : '#8FA6C2', a: v.fall[i] });
        if (mk && on > .5) S.icon([M.ar ? -W / 2 + 15 : W / 2 - 15, -D / 2 - .4, TH / 2], 1, function (g) {
          g.fillStyle = stop ? '#fff' : C.crimson; g.beginPath(); g.arc(0, 0, 6.6, 0, 7); g.fill(); g.strokeStyle = stop ? '#0F766E' : '#fff'; g.lineWidth = 2; g.beginPath();
          if (stop) { g.moveTo(-3, .2); g.lineTo(-.8, 2.4); g.lineTo(3.2, -2.4); } else { g.moveTo(-2.3, -2.3); g.lineTo(2.3, 2.3); g.moveTo(2.3, -2.3); g.lineTo(-2.3, 2.3); } g.stroke();
        }, mk.a);
      }).hit();
      /* الجزء الظاهر من الهجوم بين هذه الطبقة والتي فوقها */
      if (v.z != null) {
        var hi = i ? z(i - 1) : TOP, t = z(i) + TH;
        if (v.z < hi && on > .5 && (mk || v.z <= t)) S.at(BX, BY, t + .3, function () { S.ring(8, 0, { fill: mk && !stop ? '#5E1218' : 'rgba(255,255,255,.35)', line: stop ? '#fff' : C.crimson, w: 1.6 }); });
        if (v.z < hi && i) S.beam([[BX, BY, hi], [BX, BY, Math.max(v.z, t)]], { w: 3.6 });
        if (stop && v.rip > 0) S.at(BX, BY, t + .4, function () { S.ring(9 + 34 * (1 - v.rip), 0, { line: '#fff', w: 2.4, a: v.rip }); });
      }
      S.zone('z-' + id, [[side + face[0][0], face[0][1], zz], [side + face[1][0], face[1][1], zz + TH]], { n: i + 1, on: function () { toggle(id); }, pressed: !m.off[id], label: LAY[i][1] });
    }

    var dots = null, dotBox = M.el('div', ''); M.bar.appendChild(dotBox);
    var S = M.stage({ w: 306, h: 396, max: 470, yaw: M.ar ? 17 : -17, el: 23, oy: 326, draw: draw, hit: toggle,
      enter: function (S) { if (m.seen) return; m.seen = 1; for (var i = 7; i >= 0; i--) { v.fall[i] = 0; S.to(v.fall, i, 1, 420, { d: (7 - i) * 70, e: 'out' }); } } });
    M.seg(T('اختر الهجوم', 'Choose the attack'), Object.keys(ATK).map(function (k) { return [k, ATK[k].n]; }), m.atk, function (k) { m.atk = k; restore(); });
    var row = M.el('div', 'mdl-btns'); M.body.appendChild(row);
    M.btn(H('أطلق الهجوم', 'Launch the attack'), 'hit', launch, row);
    var back = M.btn(H('أعد الطبقات كلّها', 'Restore all layers'), '', restore, row);
    M.say('info', ''); var log = M.el('div', 'mdl-card'); M.body.appendChild(log);

    function stops() { return LAY.filter(function (l) { return ATK[m.atk].l[l[0]][0]; }).map(function (l) { return l[0]; }); }
    function tally() {
      var s = stops(), f = m.found[m.atk], n = s.filter(function (k) { return f[k]; }).length;
      dotBox.innerHTML = ''; dots = M.dots(s.length, dotBox);
      dots(s.map(function (k, i) { return i < n; }), n, n === s.length ? H('كشفتَ كلّ الطبقات التي توقف هذا الهجوم', 'You have found every layer that stops this attack')
        : H('كشفتَ ' + n + ' من ' + (s.length === 2 ? 'طبقتين توقفان' : s.length + ' طبقاتٍ توقف') + 'ه', 'You have found ' + n + ' of the ' + s.length + ' layers that stop this attack'));
      back.disabled = !Object.keys(m.off).length;
    }
    function clear() { S.halt(); run = null; v.z = null; v.mark = {}; v.rip = 0; S.to(v, 'core', 0, 250); log.hidden = true; log.innerHTML = ''; tally(); S.touch(); }
    function restore() { LAY.forEach(function (l, i) { if (m.off[l[0]]) { delete m.off[l[0]]; S.to(v.on, i, 1, 420, { e: 'back' }); } }); clear(); intro(); }
    function intro() { M.say('ask', H('توقّع: أيّ طبقةٍ توقفه أوّلاً؟ ثمّ أطلق الهجوم.', 'Predict which layer will stop it first, then launch the attack.')); }
    function toggle(id) {
      var i = LAY.map(function (l) { return l[0]; }).indexOf(id); if (i < 0) return;
      if (m.off[id]) delete m.off[id]; else m.off[id] = 1;
      clear(); S.to(v.on, i, m.off[id] ? 0 : 1, 420, { e: m.off[id] ? 'io' : 'back' });
      M.say('ask', m.off[id] ? H('نُزعت طبقة «' + LAY[i][1] + '». أطلق الهجوم وانظر ما بقي أمامه.', '“' + LAY[i][1] + '” is out. Launch the attack and see what is left in its way.') : H('عادت طبقة «' + LAY[i][1] + '» إلى مكانها.', '“' + LAY[i][1] + '” is back in place.'));
    }
    function launch() {
      clear(); var a = ATK[m.atk], me = run = {}, t = 260, rows = [];
      log.hidden = false; log.innerHTML = '<h5>' + H('ما جرى عند كلّ طبقة', 'What happened at each layer') + '</h5><table class="mdl-tab"><tbody></tbody></table>'; var tb = log.querySelector('tbody');
      M.say('info', H('ينزل الهجوم…', 'The attack is going down…'));
      v.z = TOP + 34; var hitAt = -1;
      for (var i = 0; i < 8 && hitAt < 0; i++) {
        var id = LAY[i][0]; if (m.off[id]) continue;
        (function (i, id, s) {
          S.wait(t, function () { if (run !== me) return; S.to(v, 'z', z(i) + TH, 190, { e: 'lin', seq: 1 }); });
          S.wait(t + 200, function () {
            if (run !== me) return; v.mark[id] = { s: s, a: 0 }; S.to(v.mark[id], 'a', 1, 160);
            var r = M.el('tr', '', '<th>' + (i + 1) + ' ' + M.X(LAY[i][1]) + '</th><td>' + a.l[id][1] + '</td>'); if (s) r.style.background = '#E9F7F4'; tb.appendChild(r);
            if (s) { v.rip = 1; S.to(v, 'rip', 0, 900, { e: 'out' }); }
          });
        })(i, id, a.l[id][0]);
        t += 330; if (a.l[id][0]) hitAt = i;
      }
      if (hitAt < 0) S.wait(t, function () { if (run !== me) return; S.to(v, 'z', 40, 320, { e: 'in', seq: 1 }); });
      S.wait(t + (hitAt < 0 ? 340 : 120), function () {
        if (run !== me) return;
        if (hitAt < 0) {
          v.z = 40; S.to(v, 'core', 1, 260);
          M.say('bad', '<p><b>' + H('وصل الهجوم إلى البيانات.', 'The attack reached the data.') + '</b> ' + H('نزعتَ كلّ طبقةٍ تقدر على هذا الهجوم، ولم تُغنِ عنها البقية. فالعبرة بتنوّع الطبقات، لا بعددها وحده.', 'You removed every layer able to stop this attack, and the rest could not stand in for them. What counts is the variety of the layers, not only their number.') + '</p>');
        } else {
          var L0 = LAY[hitAt], f = m.found[m.atk]; f[L0[0]] = 1; tally();
          var left = stops().filter(function (k) { return !m.off[k] && k !== L0[0]; }).length;
          M.say('ok', '<p><b>' + L0[2] + '.</b> ' + a.l[L0[0]][1] + '</p><p>' + (left ? H('المس الطبقة لتنزعها، وأطلق الهجوم من جديد: من يوقفه بعدها؟', 'Touch that layer to remove it and launch again: what stops the attack now?') : H('هذه آخر طبقةٍ توقفه. ماذا لو نُزعت هي أيضاً؟', 'This is the last layer that stops it. What if it were removed too?')) + '</p>');
        }
      });
    }
    clear(); intro();
  },
  notes: function (M) {
    var H = M.H;
    return [[H('من الكتاب', 'From the book'), [
      H('الطبقات الثماني وترتيبها، والهجوم الذي يعبر الخمس الأولى وتوقفه المصادقة متعددة العوامل: القسم 1.5 والشكل 1.5.', 'The eight layers and their order, and the attack that passes the first five and is stopped by multi-factor authentication: Section 1.5 and Figure 1.5.'),
      H('كلمة مرور المورّد المسروقة أوّل خطوةٍ في اختراق Target: دراسة الحالة في الفصل 1.', 'The supplier\'s stolen password was the first step in the Target breach: the Chapter 1 case study.')]],
      [H('من اختيار النموذج', 'Chosen for the model'), [
        H('هجوما التصيّد والحاسوب المسروق، وما توقفه كلّ طبقةٍ منهما، تبسيطٌ للشرح. وفي الواقع قد تُضعف الطبقة الهجوم ولا توقفه.', 'The phishing and stolen-laptop attacks, and which layers stop them, are simplified for teaching. In reality a layer may weaken an attack without stopping it.'),
        H('المراقبة تكشف ولا تمنع، وينفع كشفها حين تتبعه استجابة، كما بيّنت حادثة Target.', 'Monitoring detects; it does not prevent. Its alert helps only when a response follows, as the Target case showed.')]]];
  }
};
