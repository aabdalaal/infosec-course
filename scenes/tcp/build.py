#!/usr/bin/env python3
"""سكربت بناء مشهد المصافحة الثلاثية وإغراق SYN (الشكل 6.3، القسمان 6.1 و6.2 من «أساسيات أمن المعلومات»).

الأرقام التسلسلية رمزية (x وy) كما في الكتاب، والرمز c لرقم SYN Cookies من اختيار المشهد. والعناوين من النطاقات
المحجوزة للتوثيق (RFC 5737). ويتحقّق السكربت من اتّساق Seq وAck عبر الخطوات، ومن حساب الجدول، ومن اكتمال كلّ عنوان.
"""
import ipaddress, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, notes

SIZE = 5
IP = {'A': '192.0.2.23', 'S': '198.51.100.8', 'M': '192.0.2.66'}
PORT = {'A': '51514', 'S': '443'}
EP = {k: '%s:%s' % (IP[k], PORT[k]) for k in PORT}
FAKE = ['203.0.113.7:40112', '203.0.113.41:52230', '203.0.113.88:33871', '203.0.113.60:47005', '203.0.113.93:60418']
assert len(FAKE) == SIZE
DOC = [ipaddress.ip_network(n) for n in ('192.0.2.0/24', '198.51.100.0/24', '203.0.113.0/24')]

D = {
    'id': 'tcp_ch6', 'type': 'scene', 'hub': 'C', 'tint': True,
    'pos': {'C': [200, 190], 'A': [280, 150], 'M': [280, 230], 'S': [120, 230]},
    'hosts': {
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB',
              'rows': [['IP', IP['A']], ['PORT', PORT['A']]]},
        'S': {'name': 'خادم الجامعة', 'name_en': 'University server', 'kind': 'server', 'color': '#059669',
              'rows': [['IP', IP['S']], ['PORT', PORT['S']]]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C',
              'rows': [['IP', IP['M']]]},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud'},
    },
    'tags': [{'h': 'A', 'cx': 300, 'cy': 60, 'dir': 'down'}, {'h': 'M', 'cx': 300, 'cy': 302, 'dir': 'up'},
             {'h': 'S', 'cx': 100, 'cy': 302, 'dir': 'up'}],
    'plates': [{'id': 'pl-q', 'text': 'اتصالات نصف مفتوحة', 'text_en': 'Half-open connections', 'cx': 76, 'cy': 99, 'tx': 52, 'dir': 'down'}],
    'queue': {'size': SIZE, 'pos': [52, 200]},
    'badgePos': {'clock': [52, 133], 'full': [52, 139], 'noack': [200, 138], 'okA': [322, 118],
                 'cookie': [122, 130, 126, 'down', 10], 'pulse': [120, 224]},
    'words': {'cookies': 'SYN Cookies', 'cookie': 'SYN Cookies',
              'queue': 'جدول الاتصالات نصف المفتوحة', 'queue_en': 'Half-open connection table'},
}
tx(D, 'title', T('المصافحة الثلاثية وإغراق SYN', 'The three-way handshake and the SYN flood'))
tx(D, 'lead', T('ثلاث رسائل تفتح اتصال TCP، وبين الثانية والثالثة يحجز الخادم موضعاً وينتظر. كيف تستنزف مالوري هذا الانتظار، وكيف يستغني الخادم عنه.',
                'Three messages open a TCP connection, and between the second and the third the server reserves a slot and waits. How Mallory exhausts that wait, and how the server learns to do without it.'))


def seg(src, dst, flags, seq, ack, hl, note=None, **kw):
    g = {'src': src, 'dst': dst, 'flags': flags, 'seq': seq, 'ack': ack, 'hl': hl}
    if note: tx(g, 'note', note)
    g.update(kw); return g


def fake(i): return tx({'ep': FAKE[i], 'spoof': True}, 'name', T('عنوان منتحَل', 'Spoofed address'))


def qrow(who, ep, s, t=None):
    r = tx({'who': who, 'ep': ep}, 's', s)
    if t: r['t'] = t
    return r


def table(rows, note, extra=None, init=None, ev=None):
    q = tx({'rows': rows}, 'note', note)
    if extra: q['extra'] = extra
    if init: q['init'] = init
    if ev: q['ev'] = ev
    return q


WAIT = T('ينتظر ACK', 'pending')
flood_rows = [qrow('M', e, WAIT) for e in FAKE]

D['steps'] = [
    step(T('SYN: طلب فتح اتصال', 'SYN: a request to connect'),
         T('تريد أليس أن تفتح موقع الجامعة، فيرسل جهازها قطعة TCP فيها علَم SYN ورقم تسلسل مبدئي عشوائي x. لم يُفتح اتصالٌ بعد، ولم يحجز الخادم شيئاً.',
           'Alice wants to open the university website, so her device sends a TCP segment with the SYN flag set and a random initial sequence number x. No connection is open yet, and the server has reserved nothing.'),
         hide=['M'], badges=[],
         flows=[{'p': ['A', 'C', 'S'], 'c': 'blue', 'label': 'SYN', 'd': 0.25, 'rm': 0.5}],
         state=[chip(T('الاتصال', 'Connection'), T('مطلوب', 'requested'), 'neu'),
                chip(T('الجدول', 'The table'), T('فارغ', 'empty'), 'ok')],
         seg=seg('A', 'S', ['SYN'], 'x', None, ['SYN', 'seq'], T('x رقمٌ عشوائي يختاره جهاز أليس', "x is a random number chosen by Alice's device")),
         queue=table([], T('لا اتصال ينتظر', 'nothing is waiting')),
         predict=pred(T('لماذا يكون رقم التسلسل المبدئي x عشوائياً، ولا يبدأ من الصفر؟', 'Why is the initial sequence number x random rather than starting from zero?'),
                      T('لئلّا يخمّنه مهاجم فيحقن في الاتصال حزماً يقبلها الطرف الآخر', 'So that an attacker cannot guess it and inject packets the other side would accept'),
                      T('ليخفي عنوان أليس عن الخادم', "To hide Alice's address from the server"),
                      T('ليشفّر محتوى الاتصال', 'To encrypt the content of the connection'),
                      T('يقبل كلّ طرف ما يوافق الأرقام التي ينتظرها، فالرقم المتوقَّع بابٌ للحقن (القسم 6.1). ولا يخفي الرقم عنواناً ولا يشفّر شيئاً؛ فالتشفير عمل TLS، ويأتي بعد هذه المصافحة.',
                        'Each side accepts what fits the numbers it expects, so a predictable number opens the door to injection (Section 6.1). The number hides no address and encrypts nothing: encryption is the job of TLS, which comes after this handshake.'))),
    step(T('SYN-ACK: موضعٌ محجوز', 'SYN-ACK: a reserved slot'),
         T('يردّ الخادم بـ SYN-ACK: يرسل رقمه المبدئي y، ويقرّ بالرقم x+1. ومنذ هذه اللحظة يحجز موضعاً في جدول الاتصالات نصف المفتوحة، وينتظر أن تكمل أليس. إنه يدفع ثمن اتصالٍ لم يكتمل.',
           'The server replies with SYN-ACK: it sends its own initial number y and acknowledges x+1. From this moment it holds a slot in the table of half-open connections and waits for Alice to finish. It is paying for a connection that is not complete.'),
         hide=['M'], badges=['clock'],
         flows=[{'p': ['S', 'C', 'A'], 'c': 'green', 'label': 'SYN-ACK', 'd': 0.25, 'rm': 0.5}],
         pulses=[{'h': 'S', 't': 0.1, 'c': 'green'}],
         state=[chip(T('الاتصال', 'Connection'), T('نصف مفتوح', 'half-open'), 'warn'),
                chip(T('الخادم', 'The server'), T('حجز وينتظر', 'has reserved, and waits'), 'warn')],
         seg=seg('S', 'A', ['SYN', 'ACK'], 'y', 'x+1', ['SYN', 'ACK', 'seq', 'ack']),
         queue=table([qrow('A', EP['A'], WAIT)], T('موضعٌ محجوز لأليس', 'one slot held for Alice'), init=['A']),
         predict=pred(T('انقطعت شبكة أليس قبل أن ترسل ACK. ماذا يحدث للموضع المحجوز؟', "Alice's network drops before she sends the ACK. What happens to the reserved slot?"),
                      T('يبقى محجوزاً حتى تنتهي مهلته', 'It stays reserved until it times out'),
                      T('يُحرَّر فوراً، لأنّ الخادم يعلم بالانقطاع', 'It is freed at once, because the server knows about the outage'),
                      T('يُفتح الاتصال على أيّ حال', 'The connection opens anyway'),
                      T('لا يعلم الخادم سبب الصمت، فينتظر ويعيد إرسال SYN-ACK حتى تنتهي المهلة. وهذا الانتظار معقولٌ مع عميلٍ صادق، وهو نفسه ما تستغلّه مالوري في الخطوة الرابعة.',
                        'The server cannot tell why there is silence, so it waits and resends the SYN-ACK until the timeout. That wait is reasonable with an honest client, and it is exactly what Mallory exploits in step 4.'))),
    step(T('ACK: اتصالٌ مفتوح', 'ACK: the connection is open'),
         T('تقرّ أليس بالرقم y+1، فتكتمل المصافحة ويُفتح الاتصال. ويخرج اتصالها من جدول الاتصالات نصف المفتوحة، فيعود الموضع متاحاً لغيرها، وتبدأ البيانات في الاتجاهين.',
           'Alice acknowledges y+1, the handshake is complete and the connection opens. Her entry leaves the half-open table, the slot becomes available to others, and data flows in both directions.'),
         hide=['M'], badges=['okA'], okAt=0,
         flows=[{'p': ['A', 'C', 'S'], 'c': 'blue', 'label': 'ACK', 'd': 0.25, 'rm': 0.5}],
         state=[chip(T('الاتصال', 'Connection'), T('مفتوح', 'open'), 'ok'),
                chip(T('الموضع', 'The slot'), T('تحرّر', 'freed'), 'ok')],
         seg=seg('A', 'S', ['ACK'], 'x+1', 'y+1', ['ACK', 'ack']),
         queue=table([], T('عاد الموضع متاحاً', 'the slot is available again'),
                     extra=[qrow('A', EP['A'], T('اتصالٌ مفتوح', 'open'), 'ok')], init=['A'], ev=[{'f': 0, 'op': '-', 'who': 'A'}]),
         predict=pred(T('ماذا يثبت للخادم أنّ أليس أقرّت بالرقم y+1؟', 'What does it prove to the server that Alice acknowledged y+1?'),
                      T('أنّها تسلّمت ردّه على العنوان الذي أرسلت منه', 'That she received its reply at the address she sent from'),
                      T('أنّها أليس فعلاً، لا شخصٌ آخر', 'That she really is Alice and not someone else'),
                      T('أنّ محتوى الاتصال مشفّر', 'That the content of the connection is encrypted'),
                      T('لا يعرف y إلا من وصله SYN-ACK، فالإقرار دليلٌ على أنّ العنوان يستقبل الردود. وليس إثباتاً لهوية صاحبه ولا تشفيراً، فهما عمل TLS. وعلى هذا الدليل وحده يعتمد الدفاع في الخطوتين الأخيرتين.',
                        'Only someone who received the SYN-ACK knows y, so the acknowledgement shows that the address receives replies. It does not prove who is behind it, nor does it encrypt: both are the job of TLS. The defence in the last two steps rests on this evidence alone.'))),
    step(T('سيلٌ بلا إقرار', 'A flood with no ACK'),
         T('ترسل مالوري سيلاً من حزم SYN، كلٌّ منها بعنوان مصدرٍ منتحَل. يحجز الخادم لكلٍّ منها موضعاً ويرسل SYN-ACK إلى عنوانٍ لم يطلب شيئاً ولا يردّ. فلا يعود ACK، ولا يتحرّر موضع، حتى يمتلئ الجدول.',
           'Mallory sends a stream of SYN packets, each with a spoofed source address. For each one the server reserves a slot and sends a SYN-ACK to an address that asked for nothing and does not answer. No ACK returns and no slot is freed, until the table is full.'),
         dim=['A'], badges=['full', 'noack'],
         flows=[{'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 0.25, 'rm': 0.5},
                {'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 0.95, 'rm': 0.8},
                {'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 1.65, 'rm': False},
                {'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 2.35, 'rm': False},
                {'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 3.05, 'rm': False},
                {'p': ['S', 'C'], 'c': 'green', 'label': 'SYN-ACK', 'd': 5.4, 'rm': False}],
         cables={'S': 'red'},
         state=[chip(T('الجدول', 'The table'), T('ممتلئ', 'full'), 'bad'),
                chip(T('التوافر', 'Availability'), T('مهدَّد', 'at risk'), 'bad')],
         seg=seg(fake(0), 'S', ['SYN'], 'x', None, ['src', 'SYN'], T('كتبت مالوري في كلّ حزمة عنواناً ليس لها', 'Mallory wrote an address that is not hers in every packet'), by='M'),
         queue=table(flood_rows, T('لا موضع متاحاً', 'no slot available'), ev=[{'f': i, 'op': '+', 'who': 'M'} for i in range(SIZE)]),
         predict=pred(T('لماذا تنتحل مالوري عناوين غيرها بدل أن ترسل من عنوانها؟', 'Why does Mallory spoof other addresses instead of sending from her own?'),
                      T('ليذهب SYN-ACK إلى من لا يكمل، ويصعب حجب المصدر', 'So the SYN-ACKs go to addresses that never finish, and the source is hard to block'),
                      T('لأنّ الخادم يرفض أكثر من SYN من العنوان الواحد', 'Because the server refuses more than one SYN from the same address'),
                      T('لتقرأ ردود الخادم المرسلة إلى تلك العناوين', "To read the server's replies to those addresses"),
                      T('يفترض TCP أنّ من بدأ المصافحة سيكملها، ويفترض IP أنّ عنوان المصدر صادق (جدول القسم 6.2)، والهجوم يجمع الثغرتين. ولا ترى مالوري الردود، فهي تذهب إلى أصحاب العناوين، وهي لا تحتاجها أصلاً.',
                        'TCP assumes that whoever starts the handshake will finish it, and IP assumes the source address is true (the table in Section 6.2); the attack combines the two. Mallory never sees the replies, which go to the owners of the addresses, and she does not need them.'))),
    step(T('أليس لا تجد موضعاً', 'No slot for Alice'),
         T('تطلب أليس موقع الجامعة كالمعتاد، ويصل طلبها إلى الخادم سليماً، لكنّ الجدول ممتلئٌ باتصالاتٍ لن تكتمل، فيُسقط الخادم حزمتها. لم تُخترق بياناتٌ ولم تتغيّر؛ المصاب هو التوافر.',
           'Alice requests the university website as usual and her request reaches the server intact, but the table is full of connections that will never complete, so the server drops her packet. No data was stolen or altered; what has been hit is availability.'),
         dim=['M'], badges=['full'],
         flows=[{'p': ['A', 'C', 'S'], 'c': 'blue', 'label': 'SYN', 'd': 0.25, 'drop': 0.5, 'rm': 0.66}],
         state=[chip(T('طلب أليس', "Alice's request"), T('أُسقط', 'dropped'), 'bad'),
                chip(T('الخاصية المصابة', 'Property hit'), T('التوافر', 'availability'), 'bad')],
         seg=seg('A', 'S', ['SYN'], 'x', None, ['SYN'], T('طلبٌ مشروع لا يجد موضعاً', 'a legitimate request with no slot')),
         queue=table(flood_rows, T('لا موضع لأليس', 'no slot for Alice'),
                     extra=[qrow('A', EP['A'], T('أُسقط', 'dropped'), 'bad')], init=['M'] * SIZE),
         predict=pred(T('خطّ الإنترنت في الجامعة شبه فارغ، ومعالج الخادم غير مشغول. فلماذا لا تتّصل أليس؟', "The university's Internet link is nearly idle and the server's processor is not busy. So why can't Alice connect?"),
                      T('لأنّ المورد المستنزَف جدول الحالة، لا السعة ولا المعالج', 'Because the exhausted resource is the state table, not bandwidth or processor'),
                      T('لأنّ مالوري تعترض حزم أليس', "Because Mallory intercepts Alice's packets"),
                      T('لأنّ الخادم حجب عنوان أليس', "Because the server has blocked Alice's address"),
                      T('هذا هو النوع الذي يستنزف جداول الحالة في الخوادم وجدران الحماية (القسم 6.2). تكفيه حزمٌ صغيرة، بخلاف الهجمات التي تملأ الخطّ. ولا تحتاج مالوري أن ترى حزم أليس.',
                        'This is the type that exhausts state tables in servers and firewalls (Section 6.2). Small packets are enough, unlike attacks that fill the link. Mallory does not need to see Alice\'s packets.'))),
    step(T('SYN Cookies: لا حجز قبل الإقرار', 'SYN Cookies: no reservation before the ACK'),
         T('يغيّر الخادم قاعدته: لا يحجز شيئاً عند وصول SYN. يحسب من معلومات الاتصال ومن سرٍّ عنده رقماً c، ويرسله رقمَ تسلسلٍ في SYN-ACK، ثمّ ينسى الأمر. يستمرّ سيل مالوري، ولا يجد ما يستنزفه.',
           'The server changes its rule: it reserves nothing when a SYN arrives. From the connection details and a secret of its own it computes a number c, sends it as the sequence number of the SYN-ACK, and then forgets the matter. Mallory\'s flood continues and finds nothing to exhaust.'),
         dim=['A'], badges=['cookie'],
         flows=[{'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 0.25, 'pulse': True, 'rm': 0.5},
                {'p': ['M', 'C', 'S'], 'c': 'red', 'label': 'SYN', 'd': 1.0, 'pulse': True, 'rm': False},
                {'p': ['S', 'C'], 'c': 'teal', 'label': 'SYN-ACK', 'ck': True, 'd': 3.3, 'rm': 0.2}],
         cables={'S': 'teal'},
         state=[chip(T('الجدول', 'The table'), T('فارغ رغم السيل', 'empty despite the flood'), 'ok'),
                chip(T('الخادم', 'The server'), T('لا يحجز', 'reserves nothing'), 'ok')],
         seg=seg('S', fake(0), ['SYN', 'ACK'], 'c', 'x+1', ['seq'], T('c محسوبٌ من العناوين والمنافذ وعدّاد زمن وسرّ الخادم', "c is computed from the addresses, the ports, a time counter and the server's secret"), cookie=True),
         queue=table([], T('لا شيء يُستنزف', 'nothing to exhaust'),
                     extra=[qrow('M', FAKE[0], T('بلا حجز', 'no slot'), 'ck'), qrow('M', FAKE[1], T('بلا حجز', 'no slot'), 'ck')]),
         predict=pred(T('إن لم يحفظ الخادم شيئاً، فكيف يتابع الاتصال حين يعود ACK من عميلٍ صادق؟', 'If the server stores nothing, how does it continue when an ACK returns from an honest client?'),
                      T('يعود الرقم إليه في ACK، فيعيد حسابه ويطابقه', 'The number comes back in the ACK, so it recomputes and compares it'),
                      T('يسأل العميل أن يبدأ المصافحة من جديد', 'It asks the client to start the handshake again'),
                      T('يقرأ ملفّ تعريف الارتباط الذي حفظه المتصفّح', 'It reads the cookie file saved by the browser'),
                      T('وُضعت المعلومات في الرقم نفسه، فيحملها العميل عنه ويعيدها. ولا صلة لهذه التقنية بملفّات تعريف الارتباط في المتصفّح: هذه في طبقة النقل، وتلك في طبقة التطبيق.',
                        'The information was placed in the number itself, so the client carries it and brings it back. The technique has nothing to do with browser cookies: this one lives in the transport layer, those in the application layer.'))),
    step(T('أليس تكمل، والسيل لا يكمل', 'Alice completes; the flood does not'),
         T('يتلقّى جهاز أليس SYN-ACK كأيّ مصافحة، ويقرّ بالرقم c+1. يطرح الخادم واحداً، ويعيد الحساب بسرّه، فيتطابق الرقمان، وعندئذٍ فقط يخصّص موارد للاتصال ويفتحه. أمّا العناوين المنتحلة فلا تقرّ بشيء، فلا تكلّفه موضعاً.',
           "Alice's device receives the SYN-ACK as in any handshake and acknowledges c+1. The server subtracts one, recomputes with its secret, finds that the numbers match, and only then allocates resources and opens the connection. The spoofed addresses acknowledge nothing, so they cost it no slot."),
         dim=['M'], badges=['cookie', 'okA'], okAt=1,
         flows=[{'p': ['S', 'C', 'A'], 'c': 'teal', 'label': 'SYN-ACK', 'ck': True, 'd': 0.25, 'rm': 0.61},
                {'p': ['A', 'C', 'S'], 'c': 'blue', 'label': 'ACK', 'd': 2.6, 'pulse': True, 'rm': 0.8}],
         state=[chip(T('اتصال أليس', "Alice's connection"), T('مفتوح', 'open'), 'ok'),
                chip(T('التوافر', 'Availability'), T('محفوظ', 'preserved'), 'ok')],
         seg=seg('A', 'S', ['ACK'], 'x+1', 'c+1', ['ACK', 'ack'], T('يطرح الخادم 1 ويطابق c بحسابه', 'the server subtracts 1 and checks c against its own computation')),
         queue=table([], T('لم يُحجز شيء قبل الإقرار', 'nothing was reserved before the ACK'),
                     extra=[qrow('A', EP['A'], T('اتصالٌ مفتوح', 'open'), 'ok'), qrow('M', FAKE[0], T('بلا إقرار', 'no ACK'), 'ck')]),
         predict=pred(T('ترسل مالوري ACK مباشرةً برقمٍ من عندها، دون أن يصلها SYN-ACK. ماذا يحدث؟', 'Mallory sends an ACK directly with a number of her own, without having received a SYN-ACK. What happens?'),
                      T('لا يتطابق الرقم مع حساب الخادم، فلا يفتح شيئاً', "The number does not match the server's computation, so nothing opens"),
                      T('يفتح الخادم الاتصال، فالإقرار وصل', 'The server opens the connection, since an ACK arrived'),
                      T('يمتلئ جدول الاتصالات نصف المفتوحة من جديد', 'The half-open table fills up again'),
                      T('يدخل سرّ الخادم في حساب c، فلا يستطيع من لم يصله الرقم أن يخمّنه عملياً. لكنّ التقنية تحمي جدول الحالة وحده: فسيلٌ يملأ خطّ الإنترنت نفسه يحتاج دفاعاً آخر قبل أن يصل إلى الجامعة (القسم 6.2).',
                        "The server's secret goes into computing c, so someone who never received the number cannot in practice guess it. But the technique protects only the state table: a flood that fills the Internet link itself needs another defence, before it reaches the university (Section 6.2)."))),
]
for i in (5, 6): D['steps'][i]['def'] = True

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('الرقمان x وy رمزان كما في القسم 6.1، والرمز c لرقم SYN Cookies من اختيار المشهد. والعناوين كلّها من النطاقات المحجوزة للتوثيق (RFC 5737)، فلا تخصّ أحداً، والمنافذ من اختيار المشهد عدا 443.',
          'The numbers x and y are symbols, as in Section 6.1; the symbol c for the SYN Cookies number is the scene\'s choice. All addresses come from the ranges reserved for documentation (RFC 5737), so they belong to no one, and the ports are the scene\'s choice except 443.'),
        T('جُعل الجدول خمسة مواضع ليُرى امتلاؤه؛ وهو في الخوادم أكبر من ذلك بكثير، والسيل أكبر بقدره.',
          'The table has five slots so that you can see it fill; on real servers it is far larger, and so is the flood.'),
        T('في الخطوة الرابعة يردّ الخادم على كلّ حزمة SYN؛ ويعرض الرسم ردّاً واحداً. ويختار المهاجم عناوين لا تردّ، لأنّ جهازاً حيّاً يصله SYN-ACK لم يطلبه يجيب بـ RST فيتحرّر الموضع.',
          'In step 4 the server answers every SYN; the drawing shows one reply. The attacker picks addresses that do not respond, because a live host that receives an unrequested SYN-ACK answers with RST, which frees the slot.'),
        T('يختلف سلوك الأنظمة عند امتلاء الجدول: منها ما يُسقط الطلب الجديد كما في المشهد، ومنها ما يُخرج أقدم اتصالٍ نصف مفتوح ليحلّ الجديد محلّه (RFC 4987).',
          'Systems differ when the table is full: some drop the new request, as in the scene, and others evict the oldest half-open entry to make room (RFC 4987).'),
        T('لتقنية SYN Cookies ثمن: لا يتّسع الرقم لكلّ خيارات TCP التي يطلبها العميل، فتضيع بعضها. ولهذا تُفعَّل عادةً حين يشتدّ الضغط لا في كلّ وقت (RFC 4987).',
          'SYN Cookies come at a price: the number has no room for all the TCP options the client asks for, so some are lost. That is why they are usually switched on under pressure rather than all the time (RFC 4987).'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('تقابل الخطوات الثلاث الأولى الشكل 6.3 والقسم 6.1. وتقابل البقية فقرة إغراق SYN في القسم 6.2، وصفّه في جدول التهديدات بحسب الطبقات: الافتراض «من بدأ المصافحة سيكملها»، والخاصية التوافر، والتدبير تقنية SYN Cookies.',
          'The first three steps correspond to Figure 6.3 and Section 6.1. The rest correspond to the SYN flood paragraph in Section 6.2 and its row in the threats-by-layer table: the assumption "whoever starts the handshake will finish it", the property availability, and the countermeasure SYN Cookies.'),
        T('ويذكر القسم 6.2 تحديد المعدّل تدبيراً آخر، ويعالج ترشيحُ الدخول والخروج أصل المشكلة، وهو انتحال عنوان المصدر.',
          'Section 6.2 also names rate limiting as a countermeasure, and ingress and egress filtering tackles the root of the problem, which is source address spoofing.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('في مشهد تسميم ARP صدّق الجهاز ردّاً لم يطلبه، وهنا انتظر الخادم من لن يكمل. كلاهما افتراض حسن نيّة صار ثغرة، وهذه فكرة القسم 6.2 الناظمة.',
          'In the ARP poisoning scene a device believed a reply it never asked for; here a server waits for someone who will never finish. Both are assumptions of good faith turned into vulnerabilities, the guiding idea of Section 6.2.'),
        T('وبعد أن يُفتح اتصال TCP تبدأ مصافحة TLS التي يعرضها مشهد الفصل 5، وهي التي تثبت هوية الخادم وتشفّر المحتوى.',
          'Once the TCP connection is open, the TLS handshake shown in the Chapter 5 scene begins; that is what proves the server\'s identity and encrypts the content.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: المصافحة الثلاثية، وإغراق SYN، وانتحال IP، وحجب الخدمة، والتوافر، والقطعة، وترشيح الدخول، وترشيح الخروج.',
          'In the glossary: المصافحة الثلاثية (three-way handshake), إغراق SYN (SYN flood), انتحال IP (IP spoofing), حجب الخدمة (denial of service), التوافر (availability), القطعة (segment), ترشيح الدخول (ingress filtering) and ترشيح الخروج (egress filtering).'),
        T('تقنية SYN Cookies وجدول الاتصالات نصف المفتوحة ورقم التسلسل (Sequence Number) ليست في المسرد؛ والصيغ من نصّ الكتاب في القسمين 6.1 و6.2.',
          'SYN Cookies, the half-open connection table and رقم التسلسل (sequence number) are not in the glossary; the Arabic wording comes from the book text in Sections 6.1 and 6.2.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)hping|nmap|scapy|metasploit|\bLOIC\b', 'كوكيز', 'أنصاف'])
S = D['steps']
# المصافحة: كلّ إقرارٍ يزيد واحداً على رقم الطرف الآخر، في الحالة العادية ومع SYN Cookies
assert S[1]['seg']['ack'] == S[0]['seg']['seq'] + '+1' and S[2]['seg']['ack'] == S[1]['seg']['seq'] + '+1' and S[2]['seg']['seq'] == S[1]['seg']['ack']
assert S[6]['seg']['ack'] == S[5]['seg']['seq'] + '+1' and S[6]['seg']['seq'] == S[5]['seg']['ack']
# الجدول: يطابق ما يرسمه الطابور في نهاية الدورة ما تعرضه البطاقة في كلّ خطوة
for i, st in enumerate(S):
    q = st['queue']; n = len(q.get('init', []))
    for e in q.get('ev', []): n += 1 if e['op'] == '+' else -1
    assert n == len(q['rows']) <= SIZE, (i, n)
    assert ('full' in st['badges']) == (n == SIZE), (i, 'full')
# العناوين: كاملة، معروفة، ومن نطاقات التوثيق
known = set(IP.values()) | {f.split(':')[0] for f in FAKE}
for s in common.strings(D):
    for m in re.findall(r'\b\d{1,3}(?:\.\d{1,3}){2,3}\b', s):
        assert m in known and any(ipaddress.ip_address(m) in n for n in DOC), ('عنوان غير معروف', m, s)
common.write_page(HERE, 'المصافحة الثلاثية وإغراق SYN — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'المصافحة وإغراق SYN · الشكل 6.3', 'Handshake and SYN flood · Fig. 6.3')])
print('مشهد المصافحة وإغراق SYN: %d خطوات، والأرقام والجدول والعناوين سليمة. كُتبت الملفّات في %s' % (len(S), HERE))
