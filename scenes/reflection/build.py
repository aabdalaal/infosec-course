#!/usr/bin/env python3
"""سكربت بناء مشهد الانعكاس والتضخيم (الشكل 6.6، القسم 6.2 من «أساسيات أمن المعلومات»).

من الكتاب: نسبة 51 ألف ضعف، والمنفذ 11211، وهجوم GitHub في 28 فبراير 2018 بذروة 1.35 تيرابت في الثانية.
وحجم السؤال (15 بايتاً) والجواب (750 كيلوبايت) من مصدر الكتاب نفسه، وهو منشورات Cloudflare. ويتحقّق السكربت من
الحساب، ومن مطابقة مقياس السعة لشاراته، ومن أنّ كلّ عنوانٍ من نطاقات التوثيق (RFC 5737).
"""
import ipaddress, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, krow, notes

IP = {'V': '198.51.100.8', 'M': '192.0.2.66', 'R1': '203.0.113.53', 'R2': '203.0.113.90'}
Q_B, FACTOR, A_KB = 15, 51200, 750
assert Q_B * FACTOR == A_KB * 1024 == 768000
PEAK = 1.35e12                                   # بت في الثانية، ذروة هجوم GitHub
NEED = PEAK / FACTOR / 1e6                       # ميغابت في الثانية، لو بلغ التضخيم أقصاه
assert round(NEED) == 26
SIZE = 5

D = {
    'id': 'reflect_ch6', 'type': 'scene', 'hub': 'C', 'tint': True,
    'pos': {'C': [200, 190], 'R1': [120, 150], 'R2': [280, 150], 'M': [280, 230], 'V': [120, 230]},
    'hosts': {
        'V': {'name': 'خادم الجامعة', 'name_en': 'University server', 'kind': 'server', 'color': '#059669', 'rows': [['IP', IP['V']]]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C', 'rows': [['IP', IP['M']]]},
        'R1': {'name': 'محلّل DNS مفتوح', 'name_en': 'Open DNS resolver', 'kind': 'server', 'color': '#64748B', 'print': ['DNS', 10.5, 22]},
        'R2': {'name': 'خادم memcached', 'name_en': 'memcached server', 'kind': 'server', 'color': '#64748B', 'print': ['CACHE', 9.5, 34]},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud'},
    },
    'tags': [{'h': 'M', 'cx': 300, 'cy': 302, 'dir': 'up'}, {'h': 'V', 'cx': 100, 'cy': 302, 'dir': 'up'}],
    'plates': [{'id': 't-R1', 'h': 'R1', 'cx': 146, 'cy': 86, 'tx': 122, 'dir': 'down'},
               {'id': 't-R2', 'h': 'R2', 'cx': 290, 'cy': 86, 'tx': 280, 'dir': 'down'},
               {'id': 'pl-q', 'text': 'سعة الوصلة', 'text_en': 'Link load', 'cx': 42, 'cy': 114, 'tx': 45, 'dir': 'down'}],
    'queue': {'size': SIZE, 'pos': [47, 200]},
    'badgePos': {'full': [47, 140]},
    'pills': {
        'amp': {'at': [348, 184], 't': '× 51,200', 'ico': 'up', 'tone': 'red'},
        'scrub': {'at': [206, 234], 't': 'تنقية الحركة', 't_en': 'Scrubbing', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
        'bcp': {'at': [208, 257], 't': 'ترشيح الدخول', 't_en': 'Ingress filtering', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
    },
}
tx(D, 'title', T('الانعكاس والتضخيم', 'Reflection and amplification'))
tx(D, 'lead', T('سؤالٌ صغير بعنوان مصدرٍ مزوّر يعود إلى الضحية جواباً أكبر منه بأضعاف: كيف تستعير مالوري سعة غيرها، ولماذا لا يُصدّ الهجوم عند الضحية وحدها.',
                'A small question with a forged source address comes back to the victim as an answer many times larger: how Mallory borrows other people\'s capacity, and why the attack cannot be stopped at the victim alone.'))


def who(asked, gets, visitors):
    rows = [krow(T('أرسل السؤال', 'sent the question'), list(asked)),
            krow(T('عنوانه في خانة المصدر', 'its address is in the source field'), ['✓', '✗' if asked[1] else None]),
            krow(T('يصله الجواب', 'receives the answer'), list(gets)),
            krow(T('يصل إليه زوّاره', 'its visitors get through'), [visitors, None])]
    k = {'cols': ['V', 'M'], 'rows': rows}
    tx(k, 'h', T('من سأل، ومن يصله الجواب', 'Who asked, and who gets the answer'))
    return tx(k, 'foot', T('«—» لا ينطبق في هذه الخطوة.', '“—” does not apply in this step.'))


def fill(n, base=0): return {'f': n, 'op': '+', 'who': 'M'}


KB = '%d KB' % A_KB
B15 = '%d B' % Q_B
D['steps'] = [
    step(T('الجواب يذهب إلى من سأل', 'The answer goes to whoever asked'),
         T('يسأل خادم الجامعة محلّل DNS سؤالاً قصيراً، فيقرأ المحلّل عنوان المصدر في الحزمة ويرسل الجواب إليه. لا مصافحة قبل السؤال، فالنقل بـ UDP؛ ولا أحد يتحقّق من أنّ العنوان المكتوب هو عنوان السائل.',
           'The university server asks a DNS resolver a short question. The resolver reads the source address in the packet and sends the answer there. There is no handshake first, because the transport is UDP, and no one checks that the address written is the address of whoever asked.'),
         hide=['M', 'R2'], badges=[],
         flows=[{'p': ['V', 'C', 'R1'], 'c': 'green', 'label': 'query', 'd': 0.25, 'rm': 0.2},
                {'p': ['R1', 'C', 'V'], 'c': 'blue', 'label': 'answer', 'd': 2.6, 'rm': 0.5}],
         gauge={'ev': [{'f': 1, 'op': '+', 'who': 'A'}]},
         state=[chip(T('الوصلة', 'The link'), T('فيها متّسع', 'has room'), 'ok'),
                chip(T('عنوان المصدر', 'Source address'), T('صادق', 'true'), 'ok')],
         calc=calc(T('السؤال', 'The question'), [
             row(k=T('المصدر', 'Source'), v=IP['V']), row(k=T('الوجهة', 'Destination'), v=IP['R1']),
             row(k=T('الجواب إلى', 'Answer goes to'), v=IP['V'], hl=True)], '#059669',
             T('يُكتب الجواب إلى ما في خانة المصدر.', 'The answer is addressed to whatever is in the source field.')),
         know=who(['✓', None], ['✓', None], '✓'),
         predict=pred(T('من أين يعرف المحلّل إلى أيّ عنوانٍ يرسل الجواب؟', 'How does the resolver know which address to send the answer to?'),
                      T('من خانة المصدر في الحزمة، ولا يتحقّق منها', 'From the source field of the packet, which it does not check'),
                      T('من المصافحة الثلاثية التي سبقت السؤال', 'From the three-way handshake that came before the question'),
                      T('من مزوّد الخدمة الذي مرّر الحزمة', 'From the service provider that carried the packet'),
                      T('لا مصافحة في UDP، فالمحلّل لم يختبر أنّ العنوان يستقبل الردود، بخلاف TCP في المشهد السابق. وافتراض البروتوكول هنا أنّ «الجواب يذهب إلى من سأل» (جدول القسم 6.2).',
                        'UDP has no handshake, so the resolver has not tested that the address receives replies, unlike TCP in the earlier scene. The assumption here is that "the answer goes to whoever asked" (the table in Section 6.2).'))),
    step(T('الانعكاس: عنوانٌ ليس لها', 'Reflection: an address that is not hers'),
         T('ترسل مالوري السؤال نفسه، لكنّها تكتب في خانة المصدر عنوان خادم الجامعة. يصدّق المحلّل ما كُتب، فيرسل الجواب إلى خادمٍ لم يسأل. وما يراه الخادم حزمٌ من محلّلٍ بريء، لا من مالوري.',
           'Mallory sends the same question but writes the university server\'s address in the source field. The resolver believes what is written and sends the answer to a server that never asked. What the server sees is packets from an innocent resolver, not from Mallory.'),
         hide=['R2'], badges=[],
         flows=[{'p': ['M', 'C', 'R1'], 'c': 'red', 'label': 'query', 'd': 0.25, 'rm': 0.8},
                {'p': ['R1', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 2.6, 'rm': 0.5}],
         gauge={'ev': [fill(1)]},
         state=[chip(T('عنوان المصدر', 'Source address'), T('منتحَل', 'spoofed'), 'bad'),
                chip(T('مالوري', 'Mallory'), T('مختفية خلف المحلّل', 'hidden behind the resolver'), 'warn')],
         calc=calc(T('السؤال المزوّر', 'The forged question'), [
             row(k=T('المرسِلة', 'Actual sender'), v=IP['M']), row(k=T('المصدر المكتوب', 'Source written'), v=IP['V'], hl=True),
             row(k=T('الوجهة', 'Destination'), v=IP['R1']), row(k=T('الجواب إلى', 'Answer goes to'), v=IP['V'], hl=True)], '#B91C1C'),
         know=who(['✗', '+✓'], ['✓', '✗'], '✓'),
         predict=pred(T('فتح مدير الشبكة سجلّ خادم الجامعة. أيّ عنوانٍ يجد مصدراً لهذه الحزم؟', "The network manager opens the university server's log. Which address appears as the source of these packets?"),
                      T('عنوان محلّل DNS', "The DNS resolver's address"),
                      T('عنوان مالوري', "Mallory's address"),
                      T('عنوان خادم الجامعة نفسه', "The university server's own address"),
                      T('الجواب خرج من المحلّل فعلاً، فعنوانه هو المصدر الصادق لهذه الحزم. وعنوان الجامعة كُتب في السؤال لا في الجواب، ولم يصل إلى الجامعة أثرٌ من مالوري. لهذا يصعب تتبّع الهجوم من جهة الضحية.',
                        'The answer really did leave the resolver, so its address is the true source of these packets. The university\'s address was written in the question, not in the answer, and no trace of Mallory reached the university. That is why the attack is hard to trace from the victim\'s side.'))),
    step(T('التضخيم: جوابٌ أكبر من السؤال', 'Amplification: an answer larger than the question'),
         T('تختار مالوري خدمةً تعطي جواباً كبيراً على سؤالٍ صغير. وبلغت النسبة أقصاها في خوادم memcached المكشوفة على المنفذ 11211: سؤالٌ من 15 بايتاً قد يعود جواباً من 750 كيلوبايت، أي 51,200 ضعف.',
           'Mallory picks a service that gives a large answer to a small question. The ratio peaked with memcached servers exposed on port 11211: a 15-byte question can come back as a 750-kilobyte answer, 51,200 times larger.'),
         hide=[], dim=['R1'], badges=['amp'], at={'amp': {'f': 0}},
         flows=[{'p': ['M', 'C', 'R2'], 'c': 'red', 'label': B15, 'd': 0.25, 'rm': 0.5},
                {'p': ['R2', 'C', 'V'], 'c': 'red', 'label': KB, 'd': 2.6, 'big': True, 'rm': 0.8}],
         pulses=[{'h': 'R2', 't': {'f': 0}, 'c': 'red'}],
         gauge={'init': ['M'], 'ev': [fill(1), fill(1)]},
         state=[chip(T('السؤال', 'Question'), T('15 بايتاً', '15 bytes'), 'neu'),
                chip(T('الجواب', 'Answer'), T('750 كيلوبايت', '750 kilobytes'), 'bad')],
         calc=calc(T('نسبة التضخيم', 'The amplification factor'), [
             row(k=T('السؤال', 'Question'), v='15 B'),
             row(k=T('الجواب', 'Answer'), v='15 × 51,200\n= 768,000 B'),
             row(k=T('أي', 'That is'), v='768,000 ÷ 1,024\n= 750 KB', hl=True)], '#B91C1C',
             T('أقصى نسبةٍ قدّرتها Cloudflare عام 2018.', 'The highest ratio estimated by Cloudflare in 2018.')),
         know=who(['✗', '✓'], ['✓', '✗'], '✓'),
         predict=pred(T('ما الذي يجعل خدمةً ما صالحةً لهذا الهجوم؟', 'What makes a service suitable for this attack?'),
                      T('تجيب كلّ سائلٍ عبر UDP، وجوابها أكبر من السؤال', 'It answers anyone over UDP, and its answer is larger than the question'),
                      T('أن تكون مصابةً ببرمجيةٍ خبيثة', 'It is infected with malware'),
                      T('أن تستعمل TCP لتضمن وصول الجواب', 'It uses TCP to make sure the answer arrives'),
                      T('الخوادم هنا بريئة وتعمل كما صُمّمت؛ العيب أنّها مكشوفةٌ لكلّ سائل. ومع TCP لا بدّ من مصافحةٍ مكتملة قبل الجواب، ومنتحِل العنوان لا يستطيع إكمالها.',
                        'The servers here are innocent and work as designed; the flaw is that they are exposed to anyone who asks. With TCP a completed handshake is needed before any answer, and whoever spoofs an address cannot complete it.'))),
    step(T('الكثرة: الوصلة تمتلئ', 'Numbers: the link fills up'),
         T('ترسل مالوري أسئلتها إلى آلاف الخوادم المكشوفة معاً، فتعود الأجوبة كلّها إلى الجامعة. ولا يتعطّل الخادم؛ الذي ينفد هو سعة الوصلة إلى الإنترنت، فلا يجد طلب الزائر المشروع طريقاً إليه.',
           'Mallory sends her questions to thousands of exposed servers at once, and all the answers go to the university. The server does not break; what runs out is the capacity of the Internet link, so a legitimate visitor\'s request finds no way through.'),
         badges=['full'],
         flows=[{'p': ['M', 'C', 'R1'], 'c': 'red', 'label': 'query', 'd': 0.25, 'rm': False},
                {'p': ['M', 'C', 'R2'], 'c': 'red', 'label': 'query', 'd': 0.7, 'rm': 0.5},
                {'p': ['R1', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 2.4, 'big': True, 'rm': False},
                {'p': ['R2', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 2.95, 'big': True, 'rm': False},
                {'p': ['R1', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 3.5, 'big': True, 'rm': False},
                {'p': ['R2', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 4.05, 'big': True, 'rm': 0.8}],
         gauge={'init': ['M'], 'ev': [fill(i) for i in (2, 3, 4, 5)]},
         state=[chip(T('الوصلة', 'The link'), T('ممتلئة', 'full'), 'bad'),
                chip(T('الخاصية المصابة', 'Property hit'), T('التوافر', 'availability'), 'bad')],
         calc=calc(T('هجوم GitHub في 28 فبراير 2018', 'The GitHub attack, 28 February 2018'), [
             row(k=T('الذروة', 'Peak'), v='1.35 Tb/s'),
             row(k=T('ما يكفي المهاجم', 'What an attacker needs'), v='1.35 Tb/s ÷ 51,200\n≈ 26 Mb/s', hl=True)], '#B91C1C',
             T('حسابٌ نظري لو بلغ التضخيم أقصاه في كلّ خادم؛ والواقع أقلّ من ذلك.', 'A theoretical figure, as if every server reached the maximum factor; in practice it is lower.')),
         know=who(['✗', '✓'], ['✓', '✗'], '+✗'),
         predict=pred(T('كيف تملأ مالوري وصلةً أكبر من وصلتها بكثير؟', 'How does Mallory fill a link far larger than her own?'),
                      T('تستعير سعة الخوادم المكشوفة وتضاعفها', "She borrows the exposed servers' capacity and multiplies it"),
                      T('تخترق خادم الجامعة أوّلاً', 'She breaks into the university server first'),
                      T('تستنزف جدول الاتصالات نصف المفتوحة', 'She exhausts the half-open connection table'),
                      T('لا اختراق هنا، ولا جدول يُستنزف: ذاك إغراق SYN في مستوى النقل. أمّا هذا فهجومٌ حجمي في مستوى الشبكة، والمورد المستنزَف سعة الوصلة (جدول القسم 6.2).',
                        'Nothing is broken into here and no table is exhausted: that is the SYN flood, at the transport level. This is a volumetric attack at the network level, and the exhausted resource is link capacity (the table in Section 6.2).'))),
    step(T('جدار الضحية وحده لا يكفي', "The victim's firewall alone is not enough"),
         T('تضع الجامعة أمام خادمها جداراً يُسقط كلّ جوابٍ لم يطلبه الخادم. ينجو الخادم من الحزم، لكنّها قطعت الوصلة كلّها قبل أن تُسقَط، فبقيت الوصلة ممتلئة وبقي الزوّار خارجها.',
           'The university puts a firewall in front of its server that drops every answer the server did not ask for. The server is spared the packets, but they had already crossed the whole link before being dropped, so the link stays full and visitors stay outside.'),
         badges=['full'],
         flows=[{'p': ['R1', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 0.25, 'big': True, 'drop': 0.45, 'rm': False},
                {'p': ['R2', 'C', 'V'], 'c': 'red', 'label': 'answer', 'd': 1.0, 'big': True, 'drop': 0.45, 'rm': 0.66}],
         gauge={'init': ['M'] * SIZE},
         state=[chip(T('الحزم', 'The packets'), T('تُسقَط عند الخادم', 'dropped at the server'), 'ok'),
                chip(T('الوصلة', 'The link'), T('ما زالت ممتلئة', 'still full'), 'bad')],
         calc=calc(T('أين يُسقَط الجواب؟', 'Where is the answer dropped?'), [
             row(k=T('الإنترنت', 'Internet'), x=T('يمرّ', 'passes')),
             row(k=T('وصلة الجامعة', "University's link"), x=T('يمرّ ويشغل السعة', 'passes and uses capacity')),
             row(k=T('جدار الحماية', 'Firewall'), x=T('يُسقَط بعد فوات الأوان', 'dropped, too late'))], '#0F766E'),
         know=who(['✗', '✓'], ['✗', '✗'], '✗'),
         predict=pred(T('تقترح الإدارة جداراً أقوى عند باب الخادم. هل يعيد الزوّار؟', "Management suggests a stronger firewall at the server's door. Will it bring the visitors back?"),
                      T('لا، فالاختناق في الوصلة قبل الجدار', 'No: the bottleneck is the link, before the firewall'),
                      T('نعم، إن كان الجدار أسرع من الهجوم', 'Yes, if the firewall is faster than the attack'),
                      T('نعم، إن حجب عنوان مالوري', "Yes, if it blocks Mallory's address"),
                      T('مهما أسرع الجدار، فالحزم وصلته بعد أن شغلت السعة. وعنوان مالوري لا يظهر في أيّ حزمةٍ تصل إلى الجامعة. فلا بدّ من التصرّف قبل الوصلة.',
                        'However fast the firewall is, packets reach it after they have used up the capacity. And Mallory\'s address appears in no packet that reaches the university. Something has to act before the link.'))),
    step(T('الامتصاص قبل الوصلة', 'Absorbing it before the link'),
         T('تستعين الجامعة بمزوّد خدمتها أو بخدمةٍ سحابية سعتها أكبر من الهجوم. تمرّ الحركة أوّلاً بمركز تنقية يُسقط الأجوبة التي لم يطلبها أحد، ولا يصل إلى الوصلة إلا طلبات الزوّار.',
           'The university turns to its provider or to a cloud service with more capacity than the attack. Traffic first passes through a scrubbing centre that drops the answers no one asked for, and only visitors\' requests reach the link.'),
         badges=['scrub'],
         flows=[{'p': ['R1', 'C'], 'c': 'red', 'label': 'answer', 'd': 0.25, 'big': True, 'drop': 0.6, 'rm': False},
                {'p': ['R2', 'C'], 'c': 'red', 'label': 'answer', 'd': 0.25, 'big': True, 'drop': 0.6, 'rm': False},
                {'p': ['C', 'V'], 'c': 'blue', 'label': 'HTTPS', 'd': 1.8, 'lk': True, 'rm': 0.8}],
         gauge={'ev': [{'f': 2, 'op': '+', 'who': 'A'}]},
         state=[chip(T('الوصلة', 'The link'), T('فيها متّسع', 'has room'), 'ok'),
                chip(T('الهجوم', 'The attack'), T('مستمرّ، ولا يصل', 'continues, but does not arrive'), 'warn')],
         calc=calc(T('أين يُسقَط الجواب؟', 'Where is the answer dropped?'), [
             row(k=T('مركز التنقية', 'Scrubbing centre'), x=T('يُسقَط هنا، قبل الوصلة', 'dropped here, before the link')),
             row(k=T('وصلة الجامعة', "University's link"), x=T('طلبات الزوّار وحدها', "visitors' requests only"))], '#0F766E',
             T('هكذا حوّلت GitHub حركتها إلى شبكة Akamai أثناء الهجوم.', 'This is how GitHub moved its traffic to Akamai\'s network during the attack.')),
         know=who(['✗', '✓'], ['✗', '✗'], '+✓'),
         predict=pred(T('توقّف وصول الهجوم إلى الجامعة. فهل عولج أصله؟', 'The attack no longer reaches the university. Has its root been cured?'),
                      T('لا، فما زال الانتحال ممكناً والخوادم مكشوفة', 'No: spoofing is still possible and the servers are still exposed'),
                      T('نعم، فقد كُشف عنوان مالوري', "Yes: Mallory's address has been uncovered"),
                      T('نعم، فالخوادم العاكسة أُغلقت', 'Yes: the reflecting servers have been shut'),
                      T('التنقية تحمي ضحيةً واحدة ما دامت مشتركةً فيها، وتستطيع مالوري أن توجّه الأجوبة نفسها إلى غيرها. أمّا الأصل فأمران: عنوانٌ منتحَل يغادر شبكته، وخادمٌ يجيب كلّ سائل.',
                        'Scrubbing protects one victim for as long as it subscribes, and Mallory can aim the same answers at someone else. The root is twofold: a spoofed address leaving its network, and a server that answers anyone.'))),
    step(T('العلاج عند المنبع', 'The cure at the source'),
         T('يطبّق مزوّد خدمة مالوري ترشيح الدخول: يُسقط كلّ حزمةٍ تأتي من شبكة عميله بعنوانٍ لا ينتمي إليها، فلا يخرج السؤال المزوّر أصلاً. ويغلق أصحاب الخوادم خدماتهم المكشوفة، فلا تجيب إلا من يحقّ له أن يسأل.',
           "Mallory's provider applies ingress filtering: it drops every packet that comes from a customer's network with an address that does not belong there, so the forged question never gets out. And the owners of the servers close their exposed services, so that they answer only those entitled to ask."),
         badges=['bcp'],
         flows=[{'p': ['M', 'C'], 'c': 'red', 'label': 'query', 'd': 0.25, 'drop': 0.57, 'rm': False},
                {'p': ['C', 'V'], 'c': 'blue', 'label': 'HTTPS', 'd': 1.8, 'lk': True, 'rm': 0.8}],
         gauge={'ev': [{'f': 1, 'op': '+', 'who': 'A'}]},
         state=[chip(T('السؤال المزوّر', 'The forged question'), T('لا يغادر شبكته', 'does not leave its network'), 'ok'),
                chip(T('الخوادم', 'The servers'), T('مغلقة أمام الغرباء', 'closed to strangers'), 'ok')],
         calc=calc(T('فحص المزوّد', "The provider's check"), [
             row(k=T('شبكة العميل', "Customer's network"), v='192.0.2.0/24'),
             row(k=T('المصدر المكتوب', 'Source written'), v=IP['V'], hl=True),
             row(k=T('الحكم', 'Verdict'), x=T('لا ينتمي إليها: يُسقَط', 'does not belong: dropped'))], '#0F766E',
             T('توصي به الممارسة الفضلى BCP 38 منذ 2000.', 'Recommended by Best Current Practice BCP 38 since 2000.')),
         know=who(['✗', '✓'], ['✗', '✗'], '✓'),
         predict=pred(T('ترشيح الدخول يوقف الهجوم في منبعه. فلماذا ما زالت هذه الهجمات قائمة؟', 'Ingress filtering stops the attack at its source. So why do these attacks still happen?'),
                      T('لأنّ من يطبّقه يحمي غيره، ولم يطبّقه الجميع', 'Because whoever applies it protects others, and not everyone has'),
                      T('لأنّه لا يعمل مع UDP', 'Because it does not work with UDP'),
                      T('لأنّ الضحية هي التي يجب أن تفعّله', 'Because it is the victim who must enable it'),
                      T('يفحص الترشيح عنوان IP أيّاً كان بروتوكول النقل، وموضعه شبكة المصدر لا الضحية. فكلفته على مزوّدٍ وفائدته لغيره، وتكفي المهاجمَ شبكةٌ واحدة لا تطبّقه. ولهذا يحتاج الدفاع الطبقات كلّها معاً.',
                        'The filter checks the IP address whatever the transport protocol, and its place is the source network, not the victim. Its cost falls on one provider and its benefit goes to others, and an attacker needs only one network that does not apply it. That is why the defence needs all the layers together.'))),
]
D['steps'][4]['def'] = ['V']
D['steps'][6]['def'] = ['R1', 'R2']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('نسبة 51 ألف ضعف والمنفذ 11211 وهجوم GitHub من نصّ القسم 6.2. وحجم السؤال 15 بايتاً والجواب 750 كيلوبايت والنسبة الدقيقة 51,200 من منشورات Cloudflare عام 2018، وهي مصدر الكتاب نفسه.',
          'The factor of 51 thousand, port 11211 and the GitHub attack come from Section 6.2. The 15-byte question, the 750-kilobyte answer and the exact factor of 51,200 come from Cloudflare\'s 2018 publications, the book\'s own source.'),
        T('رقم 26 ميغابت في الثانية حسابٌ من المشهد لا واقعة: ذروة الهجوم مقسومةً على أقصى تضخيم. ولم يُنشر ما أرسله المهاجم فعلاً.',
          'The figure of 26 megabits per second is the scene\'s own calculation, not a reported fact: the peak divided by the maximum factor. What the attacker actually sent was not published.'),
        T('في المشهد خادمان يمثّلان آلافاً، ومقياس السعة خمس خانات للتوضيح. ونسبة التضخيم في محلّلات DNS أقلّ بكثير منها في memcached.',
          'Two servers stand for thousands, and the capacity gauge has five slots for illustration. The amplification factor of DNS resolvers is far lower than that of memcached.'),
        T('لا يصل الجواب الكبير في حزمةٍ واحدة، بل في مئات الحزم؛ ويعرضه الرسم مكعّباً واحداً كبيراً. والعناوين كلّها من النطاقات المحجوزة للتوثيق (RFC 5737).',
          'The large answer does not arrive in one packet but in hundreds; the drawing shows it as one large cube. All addresses come from the ranges reserved for documentation (RFC 5737).'),
        T('أصل المشكلة في الخوادم العاكسة ضبطٌ خاطئ لا برمجيةٌ خبيثة: خدمةٌ داخلية تُركت مكشوفةً على الإنترنت.',
          'The problem with the reflecting servers is misconfiguration, not malware: an internal service left exposed to the Internet.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('يقابل المشهد الشكل 6.6 في القسم 6.2، وصفّ الانعكاس والتضخيم في جدول التهديدات بحسب الطبقات: الافتراض «الجواب يذهب إلى من سأل»، والخاصية التوافر. وتقابل الخطوات الثلاث الأخيرة علاجات الكتاب: مزوّد الخدمة أو الخدمة السحابية، ومنع الانتحال، وإغلاق المكشوف.',
          'The scene corresponds to Figure 6.6 in Section 6.2 and to the reflection and amplification row of the threats-by-layer table: the assumption "the answer goes to whoever asked" and the property availability. The last three steps match the book\'s remedies: the provider or cloud service, preventing spoofing, and closing what is exposed.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('إغراق SYN والانعكاس كلاهما حجب خدمة بعناوين منتحلة، ويختلفان في المورد: جدول الحالة هناك، وسعة الوصلة هنا. ولهذا لا ينفع SYN Cookies في هذا المشهد.',
          'The SYN flood and reflection are both denial of service with spoofed addresses, and they differ in the resource: the state table there, link capacity here. That is why SYN Cookies are no help in this scene.'),
        T('وتواقيع DNSSEC تكبّر أجوبة DNS، فتجعلها أنسب للتضخيم؛ وهي مفاضلةٌ بين السلامة والتوافر يذكرها الفصل.',
          'DNSSEC signatures enlarge DNS answers and so make them better suited to amplification, a trade-off between integrity and availability that the chapter mentions.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: الانعكاس والتضخيم، وحجب الخدمة الموزّع، وانتحال IP، وترشيح الدخول، والتوافر. و«هجوم الانعكاس» في المسرد مفهومٌ آخر من الفصل 7: عكس تحدّي الضحية إليها في المصادقة.',
          'In the glossary: الانعكاس والتضخيم (reflection and amplification), حجب الخدمة الموزّع (distributed denial of service), انتحال IP (IP spoofing), ترشيح الدخول (ingress filtering) and التوافر (availability). The glossary\'s هجوم الانعكاس (reflection attack) is a different idea, from Chapter 7: turning the victim\'s own challenge back on it during authentication.'),
        T('محلّل DNS المفتوح وتنقية الحركة ليسا في المسرد؛ والصيغتان من نصّ الكتاب.',
          'Open DNS resolver (محلّل DNS المفتوح) and traffic scrubbing (تنقية الحركة) are not in the glossary; the Arabic wording comes from the book text.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)hping|nmap|scapy|tcpdump|booter|stresser', r'\bstats\b', r'\bANY\b'])
for i, st in enumerate(D['steps']):
    g = st['gauge']; n = len(g.get('init', [])) + len(g.get('ev', []))
    assert n <= SIZE and ('full' in st['badges']) == (n == SIZE), (i, n)
    assert all(e['f'] < len(st['flows']) for e in g.get('ev', []))
    # الزوّار لا يصلون ما دامت الوصلة ممتلئة، ويصلون فيما عداه
    assert (st['know']['rows'][3]['c'][0].lstrip('+') == '✗') == (n == SIZE), i
doc = [ipaddress.ip_network(n) for n in ('192.0.2.0/24', '198.51.100.0/24', '203.0.113.0/24')]
assert ipaddress.ip_address(IP['M']) in doc[0] and ipaddress.ip_address(IP['V']) not in doc[0]
for s in common.strings(D):
    for m in re.findall(r'\b\d{1,3}(?:\.\d{1,3}){2,3}(?:/\d+)?', s): assert m in list(IP.values()) + ['192.0.2.0/24'], ('عنوان غير معروف', m, s)
    for m in re.findall(r'\d+,\d{3}', s): assert m in ('51,200', '768,000', '1,024'), ('رقم غير محسوب', m, s)
common.write_page(HERE, 'الانعكاس والتضخيم — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'الانعكاس والتضخيم · الشكل 6.6', 'Reflection and amplification · Fig. 6.6')])
print('مشهد الانعكاس والتضخيم: %d خطوات، والأرقام والعناوين والسعة سليمة. كُتبت الملفّات في %s' % (len(D['steps']), HERE))
