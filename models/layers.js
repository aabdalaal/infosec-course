/* طبقات OSI وTCP/IP والتغليف (الفصل 6، القسم 6.1، الشكلان 6.1 و6.2): مكدّسان ورسالةٌ تنزل في أحدهما وتصعد في الآخر */
MODELS.layers = {
  title: 'طبقات OSI وTCP/IP والتغليف', title_en: 'OSI, TCP/IP and encapsulation',
  lead: 'تنزل الرسالة في جهاز المرسِل طبقةً طبقة فتلبس ترويسةً بعد أخرى، ثمّ تخلعها في جهاز المستقبِل. المس أيّ طبقةٍ لترى وظيفتها.',
  lead_en: 'A message goes down the sender\'s device layer by layer, putting on one header after another, and takes them off in the receiver\'s device. Touch any layer to see what it does.',
  make: function (M) {
    var T = M.T, H = M.H, C = M3.C, a = M.ar ? 1 : -1, TH = 18, W = 106, D = 58, SX = 128;
    var G = [0, 0, 0, 1, 2, 3, 3], COL = ['#274B7D', C.teal, '#C98600', '#8C6A2C'];
    var L = [
      [7, T('التطبيق', 'Application'), H('الخدمات التي يطلبها المستخدم، مثل HTTP وDNS وSMTP.', 'The services the user asks for, such as HTTP, DNS and SMTP.')],
      [6, T('التقديم', 'Presentation'), H('تمثيل البيانات وترميزها وضغطها، كصيغ الملفات.', 'Representing, encoding and compressing data, such as file formats.')],
      [5, T('الجلسة', 'Session'), H('فتح الحوار بين التطبيقات وإدارته وإنهاؤه.', 'Opening, managing and closing the dialogue between applications.')],
      [4, T('النقل', 'Transport'), H('الإيصال من طرفٍ إلى طرف، والموثوقية، والمنافذ، مثل TCP وUDP. ووحدتها القطعة أو مخطّط البيانات.', 'End-to-end delivery, reliability and ports, such as TCP and UDP. Its unit is the segment or the datagram.')],
      [3, T('الشبكة', 'Network'), H('العنونة المنطقية والتوجيه بين الشبكات، مثل IPv4 وIPv6. ووحدتها الحزمة.', 'Logical addressing and routing between networks, such as IPv4 and IPv6. Its unit is the packet.')],
      [2, T('وصلة البيانات', 'Data link'), H('التسليم داخل الشبكة المحلية بعناوين MAC، مثل إيثرنت وARP. ووحدتها الإطار.', 'Delivery inside the local network using MAC addresses, such as Ethernet and ARP. Its unit is the frame.')],
      [1, T('الفيزيائية', 'Physical'), H('نقل البتات إشاراتٍ في الوسط: الكابلات والألياف والموجات.', 'Carrying bits as signals over the medium: cables, fibre and radio waves.')]];
    var TG = [T('التطبيق', 'Application'), T('النقل', 'Transport'), T('الإنترنت', 'Internet'), T('الوصول إلى الشبكة', 'Network access')];
    var TGX = [H('تجمع الطبقات 5 و6 و7 من OSI، فالتطبيق نفسه يتولّى التمثيل والجلسة.', 'It brings together OSI layers 5, 6 and 7: the application itself handles representation and sessions.'), H('تقابل الطبقة 4: TCP وUDP.', 'It matches layer 4: TCP and UDP.'), H('تقابل الطبقة 3: IP والتوجيه.', 'It matches layer 3: IP and routing.'), H('تجمع الطبقتين 1 و2: الوصلة والوسط.', 'It brings together layers 1 and 2: the link and the medium.')];
    var UNIT = [T('بيانات', 'Data'), T('قطعة', 'Segment'), T('حزمة', 'Packet'), T('إطار', 'Frame'), T('بتات', 'Bits')];
    var DOWN = { 0: H('يكتب المتصفح طلب HTTP. هذه هي **البيانات**.', 'The browser writes an HTTP request. This is the **data**.'), 1: H('تمثَّل البيانات وتُرمَّز بصيغةٍ يفهمها الطرف الآخر.', 'The data is represented and encoded in a form the other side understands.'), 2: H('يُفتح الحوار بين التطبيقين ويُدار.', 'The dialogue between the two applications is opened and managed.'),
      3: H('تضيف طبقة النقل منفذَي المصدر والوجهة، فتصير البيانات **قطعة**.', 'The transport layer adds the source and destination ports, and the data becomes a **segment**.'), 4: H('تضيف طبقة الشبكة عنوانَي IP، فتصير القطعة **حزمة**.', 'The network layer adds the two IP addresses, and the segment becomes a **packet**.'),
      5: H('تضيف طبقة الوصلة عنوانَي MAC وتذييلاً لكشف الأخطاء، فتصير الحزمة **إطاراً**.', 'The link layer adds the two MAC addresses and a trailer that detects errors, and the packet becomes a **frame**.'), 6: H('تحوّل الطبقة الفيزيائية الإطار إلى إشاراتٍ تعبر الوسط: **بتات**.', 'The physical layer turns the frame into signals that cross the medium: **bits**.') };
    var UP = { 6: H('تعيد الطبقة الفيزيائية الإشارات بتاتٍ فإطاراً.', 'The physical layer turns the signals back into bits, then a frame.'), 5: H('تفحص طبقة الوصلة عنوان MAC والتذييل، ثمّ تنزع ما أضافته نظيرتها.', 'The link layer checks the MAC address and the trailer, then removes what its counterpart added.'), 4: H('تفحص طبقة الشبكة عنوان IP، ثمّ تنزع ترويستها.', 'The network layer checks the IP address, then removes its header.'),
      3: H('تعرف طبقة النقل التطبيق المقصود من المنفذ، ثمّ تنزع ترويستها.', 'The transport layer learns from the port which application is meant, then removes its header.'), 2: H('يستمرّ الحوار بين التطبيقين.', 'The dialogue between the two applications goes on.'), 1: H('تعود البيانات إلى صيغةٍ يقرؤها التطبيق.', 'The data returns to a form the application reads.'), 0: H('يتسلّم خادم الويب الطلب كما كتبه المتصفح: لم تتغيّر **الحمولة** في الطريق.', 'The web server receives the request exactly as the browser wrote it: the **payload** did not change on the way.') };
    var DEV = { sw: [2, T('المبدّل', 'Switch'), H('يصعد المبدّل إلى الطبقة 2: يقرأ عنوان MAC ليعرف من أيّ منفذٍ يُخرج الإطار.', 'The switch goes up to layer 2: it reads the MAC address to know which port the frame leaves by.')], rt: [3, T('الموجّه', 'Router'), H('يصعد الموجّه إلى الطبقة 3: يقرأ عنوان IP ليختار للحزمة طريقها.', 'The router goes up to layer 3: it reads the IP address to choose the packet\'s route.')],
      pf: [4, T('جدار الحماية القائم على تصفية الحزم', 'Packet-filtering firewall'), H('يصعد إلى الطبقة 4: يقرأ ترويستَي الشبكة والنقل، ولا يرى ما في الداخل. فهجومٌ يدخل من منفذٍ مسموحٍ به يمرّ.', 'It goes up to layer 4: it reads the network and transport headers but not what is inside. An attack that comes through an allowed port gets by.')], dpi: [7, T('الفحص العميق للحزم', 'Deep packet inspection'), H('يصعد إلى الطبقة 7: يقرأ الحمولة نفسها. فإن كانت مشفّرةً لم يرَ إلا نصّاً مشفَّراً.', 'It goes up to layer 7: it reads the payload itself. If the payload is encrypted, all it sees is ciphertext.')] };

    var m = M.mem; if (!m.tab) { m.tab = 'trip'; m.net = 'osi'; m.p = 0; m.dev = 'sw'; }
    var v = { g: m.net === 'tcp' ? 1 : 0, px: 0, pz: 0, h4: 0, h3: 0, h2: 0, bits: 0, bx: 0, act: [], dv: [], look: 0, fall: 1 }, play = null, focus = null;
    for (var q = 0; q < 7; q++) { v.act[q] = 0; v.dv[q] = 0; }
    function seq() { return m.net === 'osi' ? [0, 1, 2, 3, 4, 5, 6, 6, 5, 4, 3, 2, 1, 0] : [0, 3, 4, 5, 5, 4, 3, 0]; }
    function zs() { var z = [], cur = 0; for (var i = 6; i >= 0; i--) { z[i] = cur; cur += TH + (i && G[i] === G[i - 1] ? 5 * (1 - v.g) : 5 + 5 * v.g); } return z; }
    var slab = M3.rrect(W, D, 9);

    function stack(S, x, z, o) {
      for (var i = 6; i >= 0; i--) {
        var al = o.al ? o.al[i] : 1; if (al < .02) continue;
        var on = o.act ? v.act[i] : o.mid && i === 7 - DEV[m.dev][0] ? v.look : 0, c = M3.mix(COL[G[i]], '#FFFFFF', on * .16), side = x + (o.mid ? 0 : 0), join = v.g > .5 && i > 0 && G[i] === G[i - 1];
        S.hit(o.mid ? null : 'L' + i);
        S.at(side, -on * 7, z[i] + (1 - al) * 40 + (1 - v.fall) * (7 - i) * 16, function () {
          S.prism(o.mid ? M3.rrect(o.w, D - 12, 8) : slab, 0, TH + (join ? 1 : 0), { c: c, a: al * Math.min(1, v.fall * 1.2), edge: join ? .12 : 1, line: on > .05 && v.g < .5 ? 'rgba(255,255,255,' + on + ')' : null, lw: 1.4 });
          if (!o.mid && v.g < .98) { S.front(L[i][1], a > 0 ? -8 : 8, -D / 2 - .3, TH / 2, 12.2, { c: '#fff', a: 1 - v.g, fit: 80 }); S.front(String(L[i][0]), a > 0 ? W / 2 - 11 : -W / 2 + 11, -D / 2 - .3, TH / 2, 10.5, { c: 'rgba(255,255,255,.75)', a: 1 - v.g }); }
          if (o.mid) S.front(String(L[i][0]), 0, -(D - 12) / 2 - .3, TH / 2, 11, { c: '#fff', a: al });
        });
        S.hit();
      }
      if (!o.mid && v.g > .02) [[0, 2], [3, 3], [4, 4], [5, 6]].forEach(function (r, n) { S.front(TG[n], x, -D / 2 - .5 - v.act[r[0]] * 7, (z[r[0]] + TH + z[r[1]]) / 2, 12.6, { c: '#fff', a: v.g, fit: 96 }); });
    }
    /* طبقات المرسِل أزرارٌ تُبلغ بلوحة المفاتيح، والملتحمة منها زرٌّ واحد */
    function keys(S, x, z) {
      var tcp = m.net === 'tcp';
      for (var i = 0; i < 7; i++) (function (i) {
        if (tcp && i && G[i] === G[i - 1]) return; var j = i; while (tcp && j < 6 && G[j + 1] === G[i]) j++;
        S.zone('L' + i, [[x - W / 2, -D / 2, z[j]], [x + W / 2, -D / 2, z[i] + TH]], { n: i + 1, on: function () { info('L' + i); }, label: tcp ? TG[G[i]] : L[i][0] + ' ' + L[i][1] });
      })(i);
    }
    /* الرسالة قطارٌ من الكتل: الترويسات في مقدّمته، والتذييل في آخره */
    function packet(S, x, z, k) {
      var B = [['ETH', 17, '#8C6A2C', v.h2], ['IP', 17, '#C98600', v.h3], ['TCP', 19, C.teal, v.h4], ['HTTP', 30, '#274B7D', 1], ['', 8, '#8C6A2C', v.h2]], w = 0;
      B.forEach(function (b) { w += (b[1] + 1.6) * b[3]; });
      S.save().move(x, -4, z).scale(k); S.blob(0, 0, -z / k + .5, w * .62, 18, .16);
      var L0 = [], cx = -w / 2; B.forEach(function (b) { var bw = b[1] * b[3], mx = cx + bw / 2; if (b[3] > .05) L0.push([mx, 0, function () { S.at(mx, 0, (1 - b[3]) * 26, function () { S.box(Math.max(2, bw), 24, 0, 22, { c: b[2], r: Math.min(3.4, bw / 2 - .1), a: b[3] }); if (b[0]) S.front(b[0], 0, -12.3, 11, b[0] === 'HTTP' ? 10 : 8.6, { c: '#fff', fit: bw - 3, a: b[3] }); }); }]); cx += (b[1] + 1.6) * b[3]; });
      S.sorted(L0); S.restore();
    }
    function draw(S) {
      var z = zs(), trip = m.tab === 'trip';
      S.blob(0, -4, -15, 216, 88, .28);
      S.box(382, 100, -15, 0, { c: '#D5E1EF', top: '#EDF3FA', r: 24 });
      S.front(T('جهاز المرسِل', 'Sender'), SX * a, -50.4, -7.6, 11.6, { c: '#38567F', fit: 100 }); S.front(T('جهاز المستقبِل', 'Receiver'), -SX * a, -50.4, -7.6, 11.6, { c: '#38567F', fit: 100 });
      /* الوسط */
      S.flat([[(SX - 50) * a, -4, 1.2], [-(SX - 50) * a, -4, 1.2]], { open: true, line: '#A9BCD4', w: 5.5 }); S.flat([[(SX - 50) * a, -4, 1.6], [-(SX - 50) * a, -4, 1.6]], { open: true, line: '#EAF0F8', w: 1.8 });
      S.sorted([[SX * a, 0, function () { S.blob(SX * a, 0, .4, 70, 44, .24); stack(S, SX * a, z, { act: trip && side() > 0 }); }], [-SX * a, 0, function () { S.blob(-SX * a, 0, .4, 70, 44, .24); stack(S, -SX * a, z, { act: trip && side() < 0 }); }], [0, -2, function () { if (trip) trailer(S); else middle(S, z); }]]);
      if (trip) keys(S, SX * a, z);
    }
    function side() { return m.p < seq().length / 2 ? 1 : -1; }
    function trailer(S) {
      var z = zs(), n = v.bits;
      if (n > .02) { for (var i = 0; i < 9; i++) { var t = (i / 9 + v.bx) % 1, x = (62 - 124 * t) * a; S.at(x, -4, 2, function () { S.box(7, 7, 0, 7, { c: i % 3 ? '#8C6A2C' : '#E7D3A6', r: 1.4, a: n }); }); } }
      if (n < .98) { S.save(); packet(S, v.px, v.pz, .98 * (1 - n * .5)); S.restore(); }
      S.tag('unit', { at: [n > .5 ? 0 : v.px, -4, n > .5 ? 20 : v.pz + 30], ay: 1, cls: 'navy sm', html: M.X(UNIT[unit()]) });
    }
    function middle(S, z) {
      S.blob(0, 0, .4, 40, 36, .24); stack(S, 0, z, { mid: 1, w: 56, al: v.dv });
      var top = 7 - DEV[m.dev][0], zt = z[top] + TH;
      S.beam([[(SX - 52) * a, -D / 2 - 3, 8], [34 * a, -D / 2 - 3, 8]], { c: '#5B21B6', w: 2, thin: true, head: true, a: v.look }); S.beam([[-34 * a, -D / 2 - 3, 8], [-(SX - 52) * a, -D / 2 - 3, 8]], { c: '#5B21B6', w: 2, thin: true, head: true, a: v.look });
      S.tag('dev', { at: [0, 0, zt + 12 + (1 - v.look) * 14], ay: 1, cls: 'navy sm' + (m.dev === 'pf' ? ' two dev' : ''), a: v.look, html: M.X(DEV[m.dev][1]) });
    }
    function unit() { var s = seq(), i = s[m.p], snd = side() > 0; if (m.net === 'tcp') return snd ? [0, 0, 0, 1, 2, 3][i] : [0, 0, 0, 0, 1, 2][i]; return snd ? [0, 0, 0, 1, 2, 3, 4][i] : [0, 0, 0, 0, 1, 2, 3][i]; }

    M.seg(T('ما تريد أن تجرّبه', 'What to try'), [['trip', T('رحلة الرسالة', 'The message\'s journey')], ['dev', T('من يقرأ ماذا؟', 'Who reads what?')]], m.tab, function (k) { m.tab = k; stop(); tab(); }, M.bar, 'mdl-tabs');
    var S = M.stage({ w: 404, h: 288, max: 400, yaw: M.ar ? 8 : -8, el: 23, oy: 226, draw: draw, hit: info,
      enter: function (S) { if (m.seen) return; m.seen = 1; v.fall = 0; S.to(v, 'fall', 1, 900, { e: 'out' }); } });
    var pdu = M.el('div', 'mdl-pdu'); pdu.setAttribute('aria-label', T('وحدة البيانات الآن', 'The data unit now')); pdu.setAttribute('role', 'group');
    var P = {}; [['eth', H('ترويسة إيثرنت', 'Ethernet header'), H('عنوانا MAC', 'MAC addresses')], ['ip', H('ترويسة IP', 'IP header'), H('عنوانا IP', 'IP addresses')], ['tcp', H('ترويسة TCP', 'TCP header'), H('المنفذان', 'ports')], ['data', H('الحمولة', 'Payload'), H('طلب HTTP', 'HTTP request')], ['trl', H('التذييل', 'Trailer'), H('كشف الأخطاء', 'error check')]].forEach(function (d) { P[d[0]] = M.el('div', d[0], '<span>' + d[1] + '</span><small>' + d[2] + '</small>'); pdu.appendChild(P[d[0]]); });
    M.body.appendChild(pdu);
    var trip = M.el('div', 'mdl-body'), dev = M.el('div', 'mdl-body'); trip.style.marginTop = dev.style.marginTop = 0; M.body.appendChild(trip); M.body.appendChild(dev);
    var row = M.el('div', 'mdl-btns'); trip.appendChild(row);
    var next = M.btn('', 'go', function () { stop(); if (m.p >= seq().length - 1) m.p = 0; else m.p++; step(); }, row), prev = M.btn(H('السابق', 'Back'), '', function () { stop(); if (m.p > 0) { m.p--; step(); } }, row), auto = M.btn('', '', function () { if (play) { stop(); chrome(); } else run(); }, row);
    M.seg(T('النموذج', 'Model'), [['osi', T('OSI: سبع طبقات', 'OSI: seven layers')], ['tcp', T('TCP/IP: أربع طبقات', 'TCP/IP: four layers')]], m.net, function (k) { stop(); m.net = k; m.p = 0; S.to(v, 'g', k === 'tcp' ? 1 : 0, 700); step(true); M.say('info', k === 'tcp' ? H('التحمت الطبقات 5 و6 و7 في طبقة التطبيق، والطبقتان 1 و2 في الوصول إلى الشبكة. هذا هو النموذج الذي تعمل به الإنترنت.', 'Layers 5, 6 and 7 merged into the application layer, and layers 1 and 2 into network access. This is the model the Internet runs on.') : H('سبع طبقاتٍ مرجعية لوصف الاتصال وتعليمه، لكلٍّ منها وظيفةٌ واحدة.', 'Seven reference layers for describing and teaching communication, each with a single job.')); }, trip);
    M.seg(T('جهازٌ في الطريق', 'A device on the way'), Object.keys(DEV).map(function (k) { return [k, DEV[k][1]]; }), m.dev, function (k) { m.dev = k; device(); }, dev);

    function chrome() {
      var n = seq().length, end = m.p >= n - 1;
      next.innerHTML = end ? H('أعد الرحلة', 'Run it again') : H('الطبقة التالية', 'Next layer'); prev.disabled = m.p === 0; auto.innerHTML = play ? H('أوقف', 'Stop') : H('شغّل الرحلة كلّها', 'Play the whole journey');
    }
    function bar(h2, h3, h4, read) {
      var set = function (k, there, seen) { P[k].className = k + (there ? (seen ? ' on' : ' off') : ' no'); if (there) P[k].removeAttribute('aria-hidden'); else P[k].setAttribute('aria-hidden', 'true'); };
      set('eth', h2, read >= 2); set('trl', h2, read >= 2); set('ip', h3, read >= 3); set('tcp', h4, read >= 4); set('data', true, read >= 7);
    }
    function step(quiet) {
      var s = seq(), i = s[m.p], snd = side() > 0, z = zs(), h4, h3, h2, bits = m.net === 'osi' && snd && i === 6;
      if (snd) { h4 = i >= 3; h3 = i >= 4; h2 = i >= 5; } else { h4 = i > 3; h3 = i > 4; h2 = i > 5; }
      for (var j = 0; j < 7; j++) S.to(v.act, j, (m.net === 'tcp' ? G[j] === G[i] : j === i) ? 1 : 0, 260);
      S.to(v, 'px', (snd ? 9 : -9) * a, 420); S.to(v, 'pz', target(i), 420); S.to(v, 'h4', h4 ? 1 : 0, 420, { d: 120 }); S.to(v, 'h3', h3 ? 1 : 0, 420, { d: 120 }); S.to(v, 'h2', h2 ? 1 : 0, 420, { d: 120 });
      S.to(v, 'bits', bits ? 1 : 0, 340); if (bits) { v.bx = 0; S.to(v, 'bx', 1, 1500, { e: 'lin' }); }
      bar(h2, h3, h4, 9); chrome();
      if (!quiet) M.say(m.p === s.length - 1 ? 'ok' : 'info', '<p><b>' + (m.net === 'tcp' ? M.X(TG[G[i]]) : L[i][0] + ' ' + M.X(L[i][1])) + (snd ? H('، عند المرسِل.', ', at the sender.') : H('، عند المستقبِل.', ', at the receiver.')) + '</b> ' + (snd ? DOWN[i] : UP[i]) + '</p>');
    }
    /* ارتفاع الرسالة عند طبقتها في وضع الطبقات النهائي، لا أثناء التحامها */
    function target(i) { var g = v.g; v.g = m.net === 'tcp' ? 1 : 0; var z = zs(), r = m.net === 'tcp' && i === 0 ? z[1] : z[i]; v.g = g; return Math.max(1, r - 2); }
    function run() { if (m.p >= seq().length - 1) m.p = -1; play = true; tick(); }
    function tick() { if (!play) return; if (m.p >= seq().length - 1) { stop(); chrome(); return; } m.p++; step(); if (M3.reduced()) { play = setTimeout(tick, 1600); } else play = setTimeout(tick, 1750); }
    function stop() { if (play && play !== true) clearTimeout(play); play = null; }
    function info(id) {
      var i = +id.slice(1); if (!(i >= 0)) return; stop(); chrome(); if (m.tab !== 'trip') return;
      M.say('info', m.net === 'tcp' ? '<p><b>' + M.X(TG[G[i]]) + '.</b> ' + TGX[G[i]] + '</p>' : '<p><b>' + L[i][0] + ' ' + M.X(L[i][1]) + '.</b> ' + L[i][2] + '</p>');
    }
    function device() {
      var n = DEV[m.dev][0]; S.halt(); v.look = 0; S.to(v, 'look', 1, 500, { d: 380 });
      for (var j = 0; j < 7; j++) S.to(v.dv, j, 7 - j <= n ? 1 : 0, 320, { d: 7 - j <= n ? (7 - j) * 55 : 0, e: 'back' });
      bar(1, 1, 1, n); M.say('info', '<p>' + DEV[m.dev][2] + '</p>');
    }
    function tab() {
      trip.hidden = m.tab !== 'trip'; dev.hidden = m.tab === 'trip'; var o = M.out; if (o) M.body.appendChild(o);
      if (m.tab === 'trip') step(); else { if (m.net !== 'osi') { v.g = 0; } device(); }
      S.to(v, 'g', m.tab === 'trip' && m.net === 'tcp' ? 1 : 0, 400);
    }
    M.say('info', ''); tab();
  },
  notes: function (M) {
    var H = M.H;
    return [[H('من الكتاب', 'From the book'), [
      H('وظائف الطبقات وأمثلتها ووحداتها، ومقابلة السبع بالأربع: القسم 6.1 والشكل 6.1.', 'The layers\' functions, examples and units, and how the seven map to the four: Section 6.1 and Figure 6.1.'),
      H('ما تضيفه كلّ طبقةٍ وما تنزعه نظيرتها: الشكل 6.2. وما يقرؤه كلّ جهاز: القسمان 6.1 و6.3.', 'What each layer adds and its counterpart removes: Figure 6.2. What each device reads: Sections 6.1 and 6.3.')]],
      [H('من اختيار النموذج', 'Chosen for the model'), [
        H('مثال الرحلة طلب HTTP فوق TCP وإيثرنت. وعمل الطبقتين 5 و6 يتولّاه التطبيق نفسه في الواقع، فلا ترويسة مستقلّة لهما هنا.', 'The example is an HTTP request over TCP and Ethernet. In practice the application itself does the work of layers 5 and 6, so they add no header of their own here.')]]];
  }
};
