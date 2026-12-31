/* خريطة التهديدات والتدابير (المراجعة التكاملية بعد الباب الثاني، من جدول القسم 6.2): خمس طبقاتٍ واثنا عشر تهديداً */
MODELS.threatmap = {
  title: 'خريطة التهديدات والتدابير', title_en: 'The map of threats and countermeasures',
  lead: 'اثنا عشر تهديداً على طبقات الشبكة الخمس. وراء كلّ تهديدٍ افتراضُ ثقةٍ يستغلّه. المس أيّ دبّوس، واكشف الافتراض والتدبير الذي يعالجه.',
  lead_en: 'Twelve threats on the five layers of the network. Behind each one is an assumption of trust that it exploits. Touch any pin, then find the assumption and the countermeasure for it.',
  make: function (M) {
    var T = M.T, H = M.H, C = M3.C, a = M.ar ? 1 : -1, W = 280, D = 88, TH = 20, GAP = 66;
    var LAY = [[T('التطبيق', 'Application'), '#274B7D'], [T('النقل', 'Transport'), '#0F8A85'], [T('الشبكة', 'Network'), '#B97900'], [T('الوصلة', 'Data link'), '#8C6A2C'], [T('الفيزيائية', 'Physical'), '#5B6B82']];
    var PIL = { c: T('السريّة', 'Confidentiality'), i: T('السلامة', 'Integrity'), v: T('التوافر', 'Availability'), a: T('الأصالة', 'Authenticity') };
    /* [الطبقة، التهديد، الافتراض، الركن، التدبير، بديلا الافتراض، بديلا التدبير] والبدائل من صفوفٍ أخرى لا تصلح هنا */
    var R = [
      [0, T('التقاط بيانات المصادقة', 'Capturing credentials'), T('لا أحد يسمع ما يُرسَل', 'Nobody hears what is sent'), 'c', T('TLS وHTTPS', 'TLS and HTTPS'), [2, 5], [5, 10]],
      [0, T('تزوير DNS وتسميم ذاكرته', 'DNS spoofing and cache poisoning'), T('الجواب الأول صادق', 'The first answer is true'), 'i', T('DNSSEC، وعشوائية المنفذ والمعرّف', 'DNSSEC, and a random port and identifier'), [0, 5], [2, 8]],
      [0, T('إغراق HTTP وSlowloris وRapid Reset', 'HTTP floods, Slowloris and Rapid Reset'), T('كلّ طلبٍ مشروع', 'Every request is legitimate'), 'v', T('جدار حماية تطبيقات الويب، والمهل، وتحديد المعدّل', 'A web application firewall, timeouts and rate limiting'), [4, 8], [5, 1]],
      [1, T('مسح المنافذ وحصر الخدمات', 'Port scanning and service enumeration'), T('من يسأل يستحق الجواب', 'Whoever asks deserves an answer'), 'c', T('إغلاق المنافذ غير اللازمة، وكشف التسلّل', 'Closing unneeded ports, and intrusion detection'), [4, 9], [1, 9]],
      [1, T('اختطاف الجلسة', 'Session hijacking'), T('من يعرف أرقام التسلسل هو الطرف الأصلي', 'Whoever knows the sequence numbers is the original party'), 'i', T('أرقامٌ مبدئية عشوائية، وTLS', 'Random initial numbers, and TLS'), [5, 7], [10, 1]],
      [1, T('إغراق SYN', 'SYN flood'), T('من بدأ المصافحة سيكملها', 'Whoever starts the handshake will finish it'), 'v', T('تقنية SYN Cookies', 'SYN cookies'), [4, 0], [0, 9]],
      [2, T('انتحال IP', 'IP spoofing'), T('عنوان المصدر صادق', 'The source address is true'), 'a', T('ترشيح الدخول والخروج', 'Ingress and egress filtering'), [10, 5], [1, 10]],
      [2, T('الانعكاس والتضخيم', 'Reflection and amplification'), T('الجواب يذهب إلى من سأل', 'The answer goes to whoever asked'), 'v', T('إغلاق الخدمات المكشوفة، ومنع الانتحال، وتنقية الحركة', 'Closing exposed services, anti-spoofing and traffic scrubbing'), [4, 11], [8, 0]],
      [3, T('إغراق MAC وانتحاله', 'MAC flooding and spoofing'), T('الإطار من صاحب عنوانه', 'The frame comes from the owner of its address'), 'c', T('أمن المنافذ، والمصادقة بالمعيار IEEE 802.1X', 'Port security, and IEEE 802.1X authentication'), [1, 5], [5, 6]],
      [3, T('تسميم ARP', 'ARP poisoning'), T('كلّ ردٍّ صادق، ولو لم يُطلب', 'Every reply is true, even an unrequested one'), 'i', T('الفحص الديناميكي لـARP، والتشفير من طرفٍ إلى طرف', 'Dynamic ARP inspection, and end-to-end encryption'), [4, 2], [1, 2]],
      [3, T('تجويع DHCP وخادمه المزيّف', 'DHCP starvation and the rogue server'), T('من يجيب أولاً هو الخادم الحقيقي', 'Whoever answers first is the real server'), 'v', T('حماية DHCP', 'DHCP snooping'), [4, 0], [6, 4]],
      [4, T('التنصّت', 'Eavesdropping'), T('لا يصل إلى الوسط إلا أهله', 'Only authorized people reach the medium'), 'c', T('التشفير، وضبط الوصول المادي إلى المنافذ والكابلات', 'Encryption, and controlling physical access to ports and cables'), [1, 3], [10, 2]]];
    var POS = [[-62, 14, 90], [-62, 14, 90], [-24, 52], [-62, 14, 90], [14]], AT = []; (function () { var c = [0, 0, 0, 0, 0]; R.forEach(function (r) { var l = r[0]; AT.push([(POS[l][c[l]] - 34) * -a, c[l] % 2 ? 4 : -12, l]); c[l]++; }); })();
    var m = M.mem; if (!m.done) { m.done = {}; m.cur = -1; m.q = 0; m.open = false; }
    var v = { out: [0, 0, 0, 0, 0], pin: [], dim: 0, fall: [1, 1, 1, 1, 1], pop: 0 }; R.forEach(function (r, i) { v.pin[i] = m.done[i] ? 1 : 0; }); if (m.cur >= 0) { v.out[R[m.cur][0]] = 1; v.dim = 1; }

    function z(l) { return (4 - l) * GAP; }
    function pin(S, i) {
      var p = AT[i], g = v.pin[i], sel = i === m.cur, c = M3.mix(C.crimson, '#0F766E', g), up = sel ? 5 : 0;
      S.blob(p[0], p[1], .4, 13, 9, .3);
      S.at(p[0], p[1], 0, function () {
        S.cyl(1.9, 0, 11 + up, { c: M3.mix(c, '#0A1B36', .25) }); S.hit('p' + i);
        S.ball([0, 0, 20.5 + up], 11, { c: c, glow: sel ? 1.55 : 0 }); S.hit();
        S.icon([0, -9, 21.4 + up], 1, function (g2) { g2.fillStyle = '#fff'; g2.strokeStyle = '#fff'; if (g > .5) { g2.lineWidth = 2.6; g2.beginPath(); g2.moveTo(-4.6, .6); g2.lineTo(-1.2, 4); g2.lineTo(5, -3.6); g2.stroke(); } else { g2.font = '800 11.5px ' + M3.FE; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText(String(i + 1), 0, .6); } });
      });
      S.zone('p' + i, [[p[0] - 13, p[1] - 9, 6], [p[0] + 13, p[1] - 9, 36]], { n: i + 1, on: function () { choose(i); }, pressed: sel, label: (i + 1) + '. ' + R[i][1] + T('، طبقة ', ', layer: ') + LAY[R[i][0]][0] + (m.done[i] ? T('، أُنجز', ', done') : '') });
    }
    function draw(S) {
      S.blob(0, -4, -2, W * .66, D * .74, .3);
      for (var l = 4; l >= 0; l--) (function (l) {
        var o = v.out[l], al = v.fall[l] * (1 - v.dim * (1 - o) * .5), c = LAY[l][1], done = R.every(function (r, i) { return r[0] !== l || m.done[i]; });
        S.at(0, -16 * o, z(l) + (1 - v.fall[l]) * 80, function () {
          if (l < 4) S.blob(0, 4, -GAP + TH + 1, W * .5, D * .46, .13 * v.fall[l]);
          S.box(W, D, 0, TH, { c: c, top: M3.mix(c, '#FFFFFF', .8), r: 16, a: al });
          S.front(LAY[l][0], (W / 2 - 58) * a, -D / 2 - .4, TH / 2, 13.4, { c: '#fff', a: al, fit: 96 });
          if (done) S.icon([(-W / 2 + 20) * a, -D / 2 - .4, TH / 2], 1, function (g) { g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 6.6, 0, 7); g.fill(); g.strokeStyle = '#0F766E'; g.lineWidth = 2; g.beginPath(); g.moveTo(-3, .2); g.lineTo(-.8, 2.4); g.lineTo(3.2, -2.4); g.stroke(); }, al);
          S.at(0, 0, TH, function () { R.map(function (r, i) { return i; }).filter(function (i) { return R[i][0] === l; }).sort(function (p, q) { return AT[q][1] - AT[p][1]; }).forEach(function (i) { pin(S, i); }); });
          if (m.cur >= 0 && R[m.cur][0] === l) { var p = AT[m.cur]; S.tag('cur', { at: [p[0], p[1], TH + 40], ay: 1, cls: (m.done[m.cur] ? 'ok' : 'bad') + ' sm mdl-w', html: M.X(R[m.cur][1]) }); }
        });
      })(l);
    }

    var dots = M.dots(12);
    var S = M.stage({ w: 334, h: 384, max: 450, yaw: M.ar ? 12 : -12, el: 15, oy: 344, draw: draw, hit: function (id) { choose(+id.slice(1)); },
      enter: function (S) { if (m.seen) return; m.seen = 1; for (var i = 4; i >= 0; i--) { v.fall[i] = 0; S.to(v.fall, i, 1, 420, { d: (4 - i) * 90, e: 'out' }); } } });
    var card = M.el('div', 'mdl-card'); M.body.appendChild(card);
    M.say('ask', '');
    var row = M.el('div', 'mdl-btns'); M.body.appendChild(row);
    var next = M.btn(H('التهديد التالي', 'Next threat'), 'go', function () { for (var n = 1; n <= 12; n++) { var i = (m.cur + n + 12) % 12; if (!m.done[i]) { choose(i); return; } } }, row);
    var all = M.btn('', '', function () { m.open = !m.open; matrix(); }, row);
    var mx = M.el('div', 'mdl-card'); M.body.appendChild(mx);

    function count() { return R.filter(function (r, i) { return m.done[i]; }).length; }
    function prog() {
      var n = count(), d = []; for (var i = 0; i < 12; i++) d.push(!!m.done[i]);
      dots(d, m.done[m.cur] ? -1 : m.cur, n === 12 ? H('اكتملت الخريطة', 'The map is complete') : H('عالجتَ ' + n + ' من 12', n + ' of 12 handled')); next.hidden = n === 12; var free = m.cur < 0 || m.q > 1; next.className = 'mdl-btn' + (free ? ' go' : ''); next.innerHTML = free ? H('التهديد التالي', 'Next threat') : H('انتقل إلى غيره', 'Go to another one');
    }
    function matrix() {
      mx.hidden = !m.open; all.innerHTML = m.open ? H('أخفِ المصفوفة', 'Hide the matrix') : H('أظهر المصفوفة كاملةً', 'Show the whole matrix'); if (!m.open) return;
      mx.innerHTML = '<h5>' + H('المصفوفة التكاملية', 'The integrative matrix') + '</h5><div class="mdl-mx">' + LAY.map(function (L, l) {
        return '<h6><i style="background:' + L[1] + '"></i>' + M.X(L[0]) + '</h6>' + R.filter(function (r) { return r[0] === l; }).map(function (r) { return '<div><b>' + M.X(r[1]) + '</b><span class="mdl-pill">' + M.X(PIL[r[3]]) + '</span><small>' + H('يستغلّ افتراض: ', 'Assumes: ') + M.X(r[2]) + T('.', '.') + '</small><small>' + H('ويعالجه: ', 'Countered by: ') + M.X(r[4]) + '.</small></div>'; }).join('');
      }).join('') + '</div>';
    }
    function choose(i) {
      m.cur = i; m.q = m.done[i] ? 2 : 0; for (var l = 0; l < 5; l++) S.to(v.out, l, l === R[i][0] ? 1 : 0, 420); S.to(v, 'dim', 1, 420); S.touch(); show();
    }
    function show() {
      prog(); card.hidden = m.cur < 0 || m.q > 1;
      if (m.cur < 0) { M.say('ask', H('المس دبّوساً قرمزياً في المجسّم، أو ابدأ بالتهديد التالي.', 'Touch a crimson pin in the model, or start with the next threat.')); return; }
      var r = R[m.cur];
      if (m.q > 1) {
        M.say('ok', '<p><b>' + M.X(r[1]) + '.</b> ' + H('يستغلّ افتراض أنّ ', 'It exploits the assumption ') + T('«', '“') + M.X(r[2]) + T('»', '”') + H('، ويمسّ ', ', and it harms ') + '<b>' + (M.ar ? M.X(PIL[r[3]]) : M.X(PIL[r[3]].toLowerCase())) + '</b>' + (m.cur === 3 ? H('، تمهيداً لغيرها', ', as a first step towards the others') : '') + H('، ويعالجه: ', '. It is countered by: ') + M.X(r[4]) + '.</p>' + (count() === 12 ? '<p>' + H('اكتملت الخريطة: في كلّ طبقةٍ ثقةٌ لم يُتحقَّق منها، وتدبيرٌ يتحقّق منها.', 'The map is complete: every layer holds a trust that nobody checked, and a countermeasure that checks it.') + '</p>' : ''));
        return;
      }
      var k = m.q === 0 ? 2 : 4, o = r[5 + m.q].slice(); o.splice((m.cur * 7 + m.q) % 3, 0, m.cur);
      card.innerHTML = '<h5>' + (m.cur + 1) + '. ' + M.X(r[1]) + ' <span class="mdl-x">' + T('‹', '›') + '</span> ' + H('طبقة ', '') + M.X(LAY[r[0]][0]) + H('', ' layer') + '</h5><div class="mdl-q"><p>' + (m.q === 0 ? H('أيّ افتراض ثقةٍ يستغلّ؟', 'Which assumption of trust does it exploit?') : H('وأيّ تدبيرٍ يعالجه؟', 'And which countermeasure deals with it?')) + '</p><div class="mdl-opts"></div></div>';
      var box = card.querySelector('.mdl-opts');
      o.forEach(function (j) {
        var b = M.btn(M.X(R[j][k]), '', function () {
          if (j === m.cur) { if (m.q === 0) { m.q = 1; show(); M.say('ok', H('**صحيح.** يفترض النظام أنّ «' + r[2] + '»، ولا يتحقّق.', '**Correct.** The system assumes “' + r[2] + '” and does not check it.')); } else { m.q = 2; m.done[m.cur] = 1; S.to(v.pin, m.cur, 1, 420); show(); } var f = card.hidden ? next : card.querySelector('.mdl-opts button'); if (f && !f.hidden) f.focus({ preventScroll: true }); return; }
          b.classList.add('wrong'); b.disabled = true;
          M.say('bad', m.q === 0 ? H('هذا ما يستغلّه «' + R[j][1] + '». حاول مرّةً أخرى.', 'That is what “' + R[j][1] + '” exploits. Try again.') : H('هذا يعالج «' + R[j][1] + '». حاول مرّةً أخرى.', 'That deals with “' + R[j][1] + '”. Try again.'));
        }, box);
      });
      M.say('info', '');
    }
    show(); matrix();
  },
  notes: function (M) {
    var H = M.H;
    return [[H('من الكتاب', 'From the book'), [
      H('التهديدات الاثنا عشر، وطبقاتها، وافتراضاتها، وأركانها، وتدابيرها: جدول القسم 6.2.', 'The twelve threats with their layers, assumptions, pillars and countermeasures: the table in Section 6.2.')]],
      [H('من اختيار النموذج', 'Chosen for the model'), [
        H('الأسئلة وبدائلها. وكلّ بديلٍ خاطئ جوابٌ صحيح لتهديدٍ آخر في الجدول نفسه.', 'The questions and their options. Every wrong option is the right answer for another threat in the same table.')]]];
  }
};
