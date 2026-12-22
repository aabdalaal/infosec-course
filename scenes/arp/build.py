#!/usr/bin/env python3
"""سكربت بناء مشهد تسميم ARP (الشكل 6.5، القسم 6.2 من «أساسيات أمن المعلومات»).

عنوان البوابة 192.168.10.1 من مثال القسم 6.1، وعنوان MAC 00:1A:2B:3C:4D:5E هو المثال الذي يضربه الكتاب
لعنوان MAC وجُعل للبوابة؛ وبقية العناوين من اختيار المشهد. ويتحقّق السكربت من أنّ كلّ عنوانٍ في النصوص
والبطاقات كاملٌ ومطابقٌ لصاحبه، ثمّ يكتب ملفّ البيانات وصفحة المراجعة.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, cell, krow, notes

IP = {'A': '192.168.10.23', 'G': '192.168.10.1', 'M': '192.168.10.66'}
MAC = {'A': '3C:52:82:17:A4:C1', 'G': '00:1A:2B:3C:4D:5E', 'M': '9E:6B:1D:F0:22:7A'}
# عنوان مالوري مُدارٌ محلياً (البتّ الثاني في البايت الأوّل)، كالعناوين التي تُضبط برمجياً؛ والأوّلان عالميّان
assert int(MAC['M'][:2], 16) & 2 and not int(MAC['A'][:2], 16) & 2 and not int(MAC['G'][:2], 16) & 2
assert all(not int(m[:2], 16) & 1 for m in MAC.values())          # لا عنوان بثّ جماعي
gip, aip, mmac, gmac, amac = IP['G'], IP['A'], MAC['M'], MAC['G'], MAC['A']

D = {
    'id': 'arp_ch6', 'type': 'scene', 'hub': 'S', 'tint': True,
    'pos': {'S': [200, 190], 'A': [280, 150], 'M': [120, 150], 'G': [120, 230], 'C': [40, 270]},
    'hosts': {
        'S': {'name': 'المبدّل', 'name_en': 'Switch', 'kind': 'switch'},
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB',
              'rows': [['IP', aip], ['MAC', amac]]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C',
              'rows': [['IP', IP['M']], ['MAC', mmac]]},
        'G': {'name': 'البوابة الافتراضية', 'name_en': 'Default gateway', 'kind': 'router', 'color': '#059669',
              'rows': [['IP', gip], ['MAC', gmac]]},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud', 'via': 'G'},
    },
    'tags': [{'h': 'A', 'cx': 300, 'cy': 72, 'dir': 'down'}, {'h': 'M', 'cx': 100, 'cy': 72, 'dir': 'down'},
             {'h': 'G', 'cx': 175, 'cy': 302, 'dir': 'up'}],
    'pills': {
        'cA_ok': {'at': [330, 195], 't': 'ذاكرتها سليمة', 't_en': 'cache is clean', 'ltr': False, 'ico': 'ok', 'tone': 'green'},
        'cA_bad': {'at': [330, 195], 't': 'ذاكرتها مسمومة', 't_en': 'cache is poisoned', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'cG_ok': {'at': [250, 252], 't': 'ذاكرة البوابة سليمة', 't_en': "gateway's cache is clean", 'ltr': False, 'ico': 'ok', 'tone': 'green'},
        'cG_bad': {'at': [250, 252], 't': 'ذاكرة البوابة مسمومة', 't_en': "gateway's cache is poisoned", 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'read': {'at': [200, 122], 't': 'تقرأ وتعدّل', 't_en': 'reads, alters', 'ltr': False, 'ico': 'eye', 'tone': 'red'},
        'dai': {'at': [272, 228], 't': 'الفحص الديناميكي لـARP', 't_en': 'Dynamic ARP Inspection', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
    },
}
tx(D, 'title', T('تسميم ARP', 'ARP poisoning'))
tx(D, 'lead', T('سؤالٌ يسمعه الجميع وجوابٌ لا يتحقّق منه أحد: كيف تصير مالوري وسيطاً في الشبكة المحلية بردّين مزوّرين، وكيف يصدّها المبدّل المُدار.',
                'A question everyone hears and an answer no one checks: how Mallory becomes a middleman on the local network with two forged replies, and how a managed switch stops her.'))


def know(cache_a, cache_g, via_m, reads=None):
    rows = [krow(T('ذاكرة ARP سليمة', 'clean ARP cache'), [cache_a, cache_g, None]),
            krow(T('تمرّ به حركة أليس', "Alice's traffic passes through"), [None, None, via_m])]
    if reads is not None: rows.append(krow(T('يقرأ محتوى HTTPS', 'reads HTTPS content'), [None, None, reads]))
    return {'cols': ['A', 'G', 'M'], 'rows': rows}


cache = lambda ip, mac: '%s →\n%s' % (ip, mac)
isat = lambda ip, mac: '%s is-at\n%s' % (ip, mac)

D['steps'] = [
    step(T('سؤالٌ يسمعه الجميع', 'A question everyone hears'),
         T('تريد أليس أن تخرج إلى الإنترنت، فعليها أن تعرف عنوان MAC للبوابة الافتراضية %s. فيبثّ جهازها سؤالاً يسمعه الجميع، ومنهم مالوري: «من صاحب العنوان %s؟». تجيب البوابة بعنوانها %s، فيحفظه جهاز أليس في ذاكرة ARP المؤقتة، دون أن يتحقّق من أنّ البوابة هي التي أجابت.' % (gip, gip, gmac),
           'Alice wants to reach the Internet, so she needs the MAC address of the default gateway %s. Her device broadcasts a question that everyone hears, Mallory included: "Who has %s?" The gateway answers with its address %s, and Alice\'s device stores it in its ARP cache without checking that it was the gateway that answered.' % (gip, gip, gmac)),
         badges=['cA_ok', 'cG_ok'], at={'cA_ok': {'f': 2}},
         flows=[{'p': ['A', 'S', 'G'], 'c': 'blue', 'label': 'who-has', 'd': 0.25, 'rm': 0.5},
                {'p': ['A', 'S', 'M'], 'c': 'blue', 'label': 'who-has', 'd': 0.25, 'faint': True, 'rm': False},
                {'p': ['G', 'S', 'A'], 'c': 'green', 'label': 'is-at', 'd': 2.6, 'rm': 0.3}],
         pulses=[{'h': 'A', 't': {'f': 2}, 'c': 'green'}],
         state=[chip(T('ARP', 'ARP'), T('لا يتحقّق من الجواب', 'does not check the answer'), 'warn'),
                chip(T('ذاكرة أليس', "Alice's cache"), T('سليمة', 'clean'), 'ok')],
         calc=calc(T('سؤالٌ وجواب', 'Question and answer'), [
             row(who='A', x=T('تبثّ: من صاحب %s؟' % gip, 'broadcasts: who has %s?' % gip)),
             row(k=T('جواب البوابة', 'Gateway replies'), v=isat(gip, gmac)),
             row(k=T('ذاكرة أليس', "Alice's cache"), v=cache(gip, gmac), hl=True)], '#2563EB'),
         know=know('+✓', '✓', '✗'),
         predict=common.pred(T('هل يتحقّق جهاز أليس من أنّ الجواب جاء من البوابة فعلاً؟', "Does Alice's device check that the answer really came from the gateway?"),
                             T('لا، يقبل الجواب كما وصله، بل يقبل ردوداً لم يسأل عنها', 'No: it accepts the answer as it arrives, and even replies it never asked for'),
                             T('نعم، يطابق عنوان IP في الجواب بما سأل عنه', 'Yes: it matches the IP address in the answer with what it asked'),
                             T('نعم، فالمبدّل يتحقّق من كلّ ردّ', 'Yes: the switch checks every reply'),
                             T('لا يتحقّق ARP من صدق الجواب (القسم 6.1)، فمطابقة عنوان IP لا تثبت شيئاً، إذ يكتب المجيب ما يشاء. والمبدّل العادي يوصل الإطارات ولا يفحص ما فيها؛ يفعل ذلك المبدّل المُدار، كما في الخطوة الرابعة.',
                               'ARP does not check that an answer is true (Section 6.1), so a matching IP address proves nothing: the responder writes whatever it likes. An ordinary switch delivers frames without inspecting them; a managed switch does, as step 4 shows.'))),
    step(T('ردّان لم يطلبهما أحد', 'Two replies no one asked for'),
         T('لأنّ الجهاز يقبل ردود ARP دون أن يسأل ودون أن يتحقّق، ترسل مالوري ردّين مزوّرين: إلى أليس أنّ %s عند عنوانها %s، وإلى البوابة أنّ %s عند عنوانها أيضاً. فيحدّث الجهازان ذاكرتيهما دون أن يلاحظا شيئاً.' % (gip, mmac, aip),
           'Because devices accept ARP replies without asking and without checking, Mallory sends two forged replies: to Alice, that %s is at her address %s, and to the gateway, that %s is at her address too. Both devices update their caches without noticing anything.' % (gip, mmac, aip)),
         badges=['cA_bad', 'cG_bad'], at={'cA_bad': {'f': 0}, 'cG_bad': {'f': 1}},
         flows=[{'p': ['M', 'S', 'A'], 'c': 'red', 'label': 'is-at', 'd': 0.25, 'rm': 0.66},
                {'p': ['M', 'S', 'G'], 'c': 'red', 'label': 'is-at', 'd': 1.2, 'rm': 0.66}],
         pulses=[{'h': 'M', 't': 0.1, 'c': 'red'}, {'h': 'A', 't': {'f': 0}, 'c': 'red'}, {'h': 'G', 't': {'f': 1}, 'c': 'red'}],
         state=[chip(T('الردّان', 'The replies'), T('لم يطلبهما أحد', 'unrequested'), 'bad'),
                chip(T('الذاكرتان', 'Both caches'), T('مسمومتان', 'poisoned'), 'bad')],
         calc=calc(T('الردّان المزوّران', 'The forged replies'), [
             row(k=T('إلى أليس', 'To Alice'), v=isat(gip, mmac), hl=True),
             row(k=T('إلى البوابة', 'To the gateway'), v=isat(aip, mmac), hl=True)], '#B91C1C',
             T('لم يسأل أحدٌ هذين الردّين، ولا يتحقّق منهما أحد.', 'No one asked for these replies, and no one checks them.')),
         know=know('+✗', '+✗', '✗'),
         predict=pred(T('لم تسأل أليس هذه المرّة. ماذا يفعل جهازها بالردّ؟', 'Alice did not ask this time. What does her device do with the reply?'),
                      T('يقبله ويحدّث ذاكرته', 'Accepts it and updates its cache'),
                      T('يتجاهله لأنّه لم يسأل', 'Ignores it, because it never asked'),
                      T('يسأل البوابة ليتأكّد منه', 'Asks the gateway to confirm it'),
                      T('هذا هو الافتراض الذي يستغلّه الهجوم: «كلّ ردٍّ صادق، ولو لم يُطلب» (جدول القسم 6.2). ولا يسأل الجهاز أحداً ليتأكّد، فليس في البروتوكول ما يتحقّق به.',
                        'This is the assumption the attack exploits: "every reply is true, even an unrequested one" (the table in Section 6.2). The device asks no one to confirm, because the protocol has nothing to check with.'))),
    step(T('وسيطٌ لا يُرى', 'An invisible middleman'),
         T('ترسل أليس طلبها إلى البوابة كالمعتاد، لكنّ عنوان MAC الذي يكتبه جهازها في الإطار صار عنوان مالوري، فيوصله المبدّل إليها. تقرأ مالوري الطلب، وقد تعدّله، ثمّ تمرّره إلى البوابة، وتفعل المثل بالجواب العائد. يعمل الاتصال كما كان، ولا يشعر الطرفان أنّ بينهما وسيطاً.',
           "Alice sends her request to the gateway as usual, but the MAC address her device writes in the frame is now Mallory's, so the switch delivers it to her. Mallory reads the request, may alter it, then passes it to the gateway, and does the same with the reply. The connection works as before, and neither side senses a middleman."),
         badges=['cA_bad', 'cG_bad', 'read'], at={'read': {'f': 0}},
         flows=[{'p': ['A', 'S', 'M'], 'c': 'blue', 'label': 'HTTP', 'd': 0.25, 'rm': 0.42},
                {'p': ['M', 'S', 'G', 'C'], 'c': 'red', 'label': 'HTTP', 'd': 2.6, 'rm': 0.45}],
         pulses=[{'h': 'M', 't': {'f': 0}, 'c': 'red'}],
         state=[chip(T('السلامة والسريّة', 'Integrity and confidentiality'), T('مكشوفتان لمالوري', 'exposed to Mallory'), 'bad'),
                chip(T('الاتصال', 'The connection'), T('يعمل كالمعتاد', 'works as usual'), 'warn')],
         calc=calc(T('ذاكرتان مسمومتان', 'Two poisoned caches'), [
             row(k=T('ذاكرة أليس', "Alice's cache"), v=cache(gip, mmac), hl=True),
             row(k=T('ذاكرة البوابة', "Gateway's cache"), v=cache(aip, mmac), hl=True)], '#B91C1C',
             T('تمرّ الحركة في الاتجاهين بمالوري، فتقرؤها أو تعدّلها ثمّ تمرّرها.', 'Traffic in both directions passes through Mallory, who reads or alters it, then passes it on.')),
         know=know('✗', '✗', '+✓', '✗'),
         predict=pred(T('تفتح أليس موقعاً عبر HTTPS والتسميم قائم. ماذا ترى مالوري؟', 'Alice opens a site over HTTPS while the poisoning is in place. What does Mallory see?'),
                      T('العناوين والمنافذ وتوقيت الاتصال، لا المحتوى المشفّر', 'Addresses, ports and timing, not the encrypted content'),
                      T('كلّ ما تكتبه أليس، فالتشفير لا ينفع مع الوسيط', 'Everything Alice types: encryption is no use against a middleman'),
                      T('لا شيء، فالمبدّل لا يوصل إليها إلا ما يخصّها', 'Nothing: the switch only delivers what is addressed to her'),
                      T('الوسيط الذي لا يملك المفاتيح يمرّر ما لا يفهمه، ولهذا يبقى التشفير من طرف إلى طرف الضمانة الأخيرة، ما لم تتجاوز أليس تحذير الشهادة (القسم 5.8). أمّا المبدّل فيوصل إليها الإطار لأنّه صار «يخصّها»: عنوان الوجهة فيه عنوانها.',
                        'A middleman without the keys passes on what it cannot understand, which is why end-to-end encryption remains the last guarantee, unless Alice clicks through a certificate warning (Section 5.8). The switch does deliver the frame to Mallory, because it is now addressed to her: its destination is her MAC address.'))),
    step(T('الفحص الديناميكي لـARP', 'Dynamic ARP Inspection'),
         T('يصدّ المبدّل المُدار هذا الهجوم بالفحص الديناميكي لـARP. فحماية DHCP تحفظ جدولاً بمن أخذ أيّ عنوان وعلى أيّ منفذ، والفحص يقارن كلّ ردّ ARP بذلك الجدول. وردّ مالوري يقول إنّ %s عند عنوانها، والجدول يخالفه، فيُسقطه المبدّل عند منفذها قبل أن يصل إلى أحد.' % gip,
           "A managed switch stops this attack with Dynamic ARP Inspection. DHCP snooping keeps a table of who took which address on which port, and the inspection compares every ARP reply with that table. Mallory's reply says %s is at her address; the table disagrees, so the switch drops it at her port before it reaches anyone." % gip),
         defs=None, badges=['cA_ok', 'cG_ok', 'dai'],
         flows=[{'p': ['M', 'S'], 'c': 'red', 'label': 'is-at', 'd': 0.25, 'drop': 0.62, 'rm': 0.9}],
         pulses=[{'h': 'S', 't': {'f': 0}, 'c': 'teal'}],
         state=[chip(T('الردّ المزوّر', 'The forged reply'), T('يُسقَط عند المنفذ', 'dropped at the port'), 'ok'),
                chip(T('الذاكرتان', 'Both caches'), T('سليمتان', 'clean'), 'ok')],
         calc=calc(T('جدول حماية DHCP في المبدّل', "The switch's DHCP snooping table"), [
             row(k=T('أليس', 'Alice'), v='%s\n%s' % (aip, amac)),
             row(k=T('مالوري', 'Mallory'), v='%s\n%s' % (IP['M'], mmac)),
             row(k=T('الردّ المزوّر', 'The forged reply'), x=T('يقول إنّ %s عند %s، والجدول يخالفه: يُسقَط' % (gip, mmac), 'claims %s is at %s; the table disagrees: dropped' % (gip, mmac)))], '#0F766E',
             T('عنوان البوابة الثابت يُضاف إلى الفحص بقائمةٍ تُضبط يدوياً، لأنّه لم يأتِ من DHCP.', "The gateway's static address is added to the inspection by a manually configured list, since it did not come from DHCP.")),
         know=know('✓', '✓', '✗', '✗'),
         predict=pred(T('كيف يعرف المبدّل أنّ الردّ مزوّر؟', 'How does the switch know the reply is forged?'),
                      T('يقارنه بجدول حماية DHCP: العنوان المُدّعى لا يطابق ما سُجّل', 'It compares it with the DHCP snooping table: the claimed address does not match the record'),
                      T('لأنّ الردّ لم يُسبَق بسؤال', 'Because no question came before the reply'),
                      T('من توقيعٍ رقميّ يحمله كلّ ردّ ARP', 'From a digital signature every ARP reply carries'),
                      T('لا توقيع في ARP، والردود غير المطلوبة مشروعةٌ في البروتوكول نفسه، فلا يُحكم بها على الردّ. ما يحكم هو الجدول الذي بنته حماية DHCP من العناوين التي وزّعها الخادم الحقيقي (القسم 6.2).',
                        'ARP has no signatures, and unrequested replies are legitimate in the protocol itself, so they cannot be the test. The test is the table that DHCP snooping built from the addresses the real server handed out (Section 6.2).'))),
    step(T('الطريق المباشر', 'The direct path'),
         T('تبقى ذاكرتا أليس والبوابة سليمتين، فتمضي الحركة مباشرةً من أليس إلى البوابة ثمّ إلى الإنترنت، ولا يصل إلى مالوري منها شيء. وفوق ذلك تبقى الضمانة الأخيرة: الاتصال عبر HTTPS مشفّرٌ من طرف إلى طرف، فلو نجح التسميم في شبكةٍ بلا مبدّلٍ مُدار لمرّرت مالوري ما لا تفهمه.',
           "Alice's and the gateway's caches stay clean, so traffic goes straight from Alice to the gateway and on to the Internet, and none of it reaches Mallory. On top of that the last guarantee remains: the HTTPS connection is encrypted end to end, so had the poisoning succeeded on a network without a managed switch, Mallory would pass on what she cannot understand."),
         dim=['M'], badges=['cA_ok', 'cG_ok', 'dai'],
         flows=[{'p': ['A', 'S', 'G', 'C'], 'c': 'blue', 'label': 'HTTPS', 'd': 0.25, 'lk': True, 'rm': 0.45},
                {'p': ['C', 'G', 'S', 'A'], 'c': 'green', 'label': 'HTTPS', 'd': 3.6, 'lk': True, 'rm': 0.7}],
         state=[chip(T('الحركة', 'Traffic'), T('مباشرةً إلى البوابة', 'straight to the gateway'), 'ok'),
                chip(T('HTTPS', 'HTTPS'), T('الضمانة الأخيرة', 'the last guarantee'), 'ok')],
         calc=calc(T('ذاكرتان سليمتان', 'Two clean caches'), [
             row(k=T('ذاكرة أليس', "Alice's cache"), v=cache(gip, gmac)),
             row(k=T('ذاكرة البوابة', "Gateway's cache"), v=cache(aip, amac)),
             row(k=T('الطبقة الأخيرة', 'The last layer'), x=T('تشفير الطرف إلى الطرف', 'end-to-end encryption'))], '#047857'),
         know=know('✓', '✓', '✗', '✗'),
         predict=pred(T('في شبكةٍ بلا مبدّلٍ مُدار، ما الذي يحمي محتوى اتصال أليس رغم التسميم؟', "On a network without a managed switch, what protects the content of Alice's connection despite the poisoning?"),
                      T('التشفير من طرف إلى طرف، فالوسيط يمرّر ما لا يفهمه', 'End-to-end encryption: the middleman passes on what it cannot understand'),
                      T('عنوان MAC العشوائي في جهازها', 'The random MAC address on her device'),
                      T('جدار الحماية في البوابة', 'The firewall in the gateway'),
                      T('العنوان العشوائي يحمي الخصوصية ولا يمنع التسميم، وجدار الحماية في البوابة لا يرى ما يجري داخل الشبكة المحلية قبل أن يصلها. ويبقى التشفير الضمانة الأخيرة، كما يختم القسم 6.2 حديثه عن هذه الهجمات.',
                        'A random address protects privacy but does not prevent poisoning, and a firewall in the gateway cannot see what happens inside the local network before traffic reaches it. Encryption remains the last guarantee, as Section 6.2 concludes on these attacks.'))),
]
# حماية المبدّل في الخطوة الرابعة والخامسة: طبقةٌ لونية على المبدّل (مفتاح def بمصفوفة)
for i in (3, 4):
    D['steps'][i].pop('defs', None); D['steps'][i]['def'] = ['S']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('عنوان البوابة %s من مثال القسم 6.1، وعنوان MAC %s هو المثال الذي يضربه الكتاب لعنوان MAC، وجُعل هنا للبوابة. وبقية العناوين من اختيار المشهد.' % (gip, gmac),
          'The gateway address %s comes from the example in Section 6.1, and the MAC address %s is the book\'s example of a MAC address, given here to the gateway. The other addresses are the scene\'s own choice.' % (gip, gmac)),
        T('عنوان مالوري %s من العناوين المُدارة محلياً، التي تُضبط برمجياً كما تفعل الهواتف حين تختار عنواناً عشوائياً لكلّ شبكة؛ فلا يكشف شكله شيئاً.' % mmac,
          "Mallory's address %s is a locally administered one, set in software just as phones pick a random address for each network, so its form reveals nothing." % mmac),
        T('يكرّر المهاجم الردّين المزوّرين على فتراتٍ قصيرة، لأنّ مدخلات ذاكرة ARP تنتهي صلاحيتها وقد يصحّحها جوابٌ صادق. ويعرض المشهد إرسالهما مرّةً واحدة.',
          'An attacker repeats the forged replies at short intervals, because ARP cache entries expire and a genuine answer may correct them. The scene shows them sent once.'),
        T('في الخطوة الرابعة يُسقط المبدّل الردّين كليهما؛ ويعرض الرسم واحداً منهما.',
          'In step 4 the switch drops both forged replies; the drawing shows one of them.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('يقابل المشهد الشكل 6.5 في القسم 6.2، وصفّ تسميم ARP في جدول التهديدات بحسب الطبقات: الافتراض «كلّ ردٍّ صادق، ولو لم يُطلب»، والخاصية السلامة، والتدبير الفحص الديناميكي لـARP والتشفير من طرف إلى طرف.',
          'The scene corresponds to Figure 6.5 in Section 6.2 and to the ARP poisoning row of the threats-by-layer table: the assumption "every reply is true, even an unrequested one", the property integrity, and the countermeasures Dynamic ARP Inspection and end-to-end encryption.'),
        T('ويقابل الجزء الثالث من النشاط 6.2، الذي يُجرى في المختبر المعزول وحده، والخطوة الثالثة في مثال «رحلة طلب صفحة ويب عبر الطبقات» في القسم 6.1.',
          'It also matches the third part of Activity 6.2, done only in the isolated lab, and step 3 of the "journey of a web request through the layers" example in Section 6.1.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('يعرض مشهدا Diffie–Hellman ومصافحة TLS هجوم الوسيط بعد أن يصل المهاجم إلى منتصف الطريق؛ وهذا المشهد يبيّن كيف يصل إليه أصلاً في الشبكة المحلية.',
          'The Diffie–Hellman and TLS handshake scenes show the man-in-the-middle attack once the attacker is in the path; this scene shows how she gets there on a local network.'),
        T('وهو تطبيقٌ للنقطة المحورية في القسم 6.1: «الجار ليس موثوقاً لأنه جار». ويعرض الفصل 3 هجوم الوسيط عامّةً (الشكل 3.3)، ويعرض القسم 6.4 انعدام الثقة.',
          'It applies the key point of Section 6.1, that a neighbour is not trusted just for being a neighbour. Chapter 3 covers the man-in-the-middle attack in general (Figure 3.3), and Section 6.4 covers zero trust.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: بروتوكول تحليل العناوين (ARP)، وتسميم ARP، وعنوان MAC، والمبدّل، والموجّه، والبوابة الافتراضية، وبروتوكول التهيئة الديناميكية للمضيف (DHCP)، وأمن المنافذ، والتنصّت النشط، وتشفير الطرف إلى الطرف.',
          'In the glossary: بروتوكول تحليل العناوين (ARP), تسميم ARP (ARP poisoning), عنوان MAC (MAC address), المبدّل (switch), الموجّه (router), البوابة الافتراضية (default gateway), بروتوكول التهيئة الديناميكية للمضيف (DHCP), أمن المنافذ (port security), التنصّت النشط (active sniffing) and تشفير الطرف إلى الطرف (end-to-end encryption).'),
        T('الفحص الديناميكي لـARP (Dynamic ARP Inspection) وحماية DHCP (DHCP Snooping) وذاكرة ARP المؤقتة (ARP Cache) ليست في المسرد؛ والمقابلات من نصّ الكتاب في القسمين 6.1 و6.2.',
          'Dynamic ARP Inspection, DHCP snooping and ARP cache are not in the glossary; the Arabic terms come from the book text in Sections 6.1 and 6.2.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)bettercap|ettercap|arpspoof', r'\barp -a\b'])
# كلّ عنوانٍ يظهر كاملاً، وكلّ عنوان MAC يطابق أحد الأجهزة الثلاثة
for s in common.strings(D):
    for m in re.findall(r'\b[0-9A-F]{2}(?::[0-9A-F]{2}){1,}\b', s): assert m in MAC.values(), ('MAC غير معروف أو مقتطع', m, s)
    for m in re.findall(r'\b\d{1,3}(?:\.\d{1,3}){2,3}\b', s): assert m in IP.values(), ('IP غير معروف أو مقتطع', m, s)
# ما يقوله كلّ ردّ مزوّر يطابق المشهد: عنوان البوابة أو أليس مقروناً بعنوان مالوري
assert isat(gip, mmac) in common.strings(D) and isat(aip, mmac) in common.strings(D)
common.write_page(HERE, 'تسميم ARP — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'تسميم ARP · الشكل 6.5', 'ARP poisoning · Fig. 6.5')])
print('مشهد تسميم ARP: %d خطوات، والعناوين والبنية سليمة. كُتبت الملفّات في %s' % (len(D['steps']), HERE))
