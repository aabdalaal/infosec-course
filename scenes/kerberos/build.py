#!/usr/bin/env python3
"""سكربت بناء مشهد تذاكر Kerberos (الشكل 7.6، القسم 7.3 من «أساسيات أمن المعلومات»).

الخطوات الستّ في البروتوكول موزّعةٌ على خطوات المشهد الثلاث الأولى، رسالتان في كلٍّ منها. والأوقات من اختيار المشهد،
وحدّ الخمس دقائق من الكتاب. ويتحقّق السكربت من حساب الأوقات، ومن أنّ جدول المفاتيح لا يعطي طرفاً ما لا يملكه.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, krow, notes

STAMP, NOW3, NOW4, LIMIT = '09:00', '09:01', '09:20', 5
mins = lambda t: int(t[:2]) * 60 + int(t[3:])
D3, D4 = mins(NOW3) - mins(STAMP), mins(NOW4) - mins(STAMP)
assert D3 == 1 <= LIMIT < D4 == 20

D = {
    'id': 'kerb_ch7', 'type': 'scene', 'hub': 'S', 'tint': True,
    'pos': {'S': [200, 190], 'A': [280, 150], 'K': [120, 150], 'F': [120, 230], 'M': [280, 230]},
    'hosts': {
        'S': {'name': 'المبدّل', 'name_en': 'Switch', 'kind': 'switch'},
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB'},
        'K': {'name': 'مركز توزيع المفاتيح', 'name_en': 'Key distribution centre', 'kind': 'server', 'color': '#B45309', 'print': ['KDC', 10.5, 22]},
        'F': {'name': 'خادم الملفات', 'name_en': 'File server', 'kind': 'server', 'color': '#059669', 'print': ['FILES', 9.5, 32]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C'},
    },
    'plates': [{'id': 't-A', 'h': 'A', 'cx': 290, 'cy': 76, 'tx': 281, 'dir': 'down'},
               {'id': 't-K', 'h': 'K', 'cx': 130, 'cy': 86, 'tx': 121, 'dir': 'down'},
               {'id': 't-F', 'h': 'F', 'cx': 112, 'cy': 268, 'tx': 119, 'dir': 'up'},
               {'id': 't-M', 'h': 'M', 'cx': 284, 'cy': 264, 'tx': 281, 'dir': 'up'}],
    'badgePos': {'okA': [324, 118]},
    'pills': {
        'pw': {'at': [340, 186], 't': 'كلمة المرور هنا', 't_en': 'password stays', 'ltr': False, 'ico': 'lock', 'tone': 'amber'},
        'as': {'at': [44, 134], 't': 'AS', 'ico': 'key', 'tone': 'gold'},
        'tgs': {'at': [44, 134], 't': 'TGS', 'ico': 'key', 'tone': 'gold'},
        'late': {'at': [206, 236], 't': 'ختمٌ قديم', 't_en': 'old stamp', 'ltr': False, 'ico': 'x', 'tone': 'teal'},
        'gold': {'at': [350, 190], 't': 'تذكرة ذهبية', 't_en': 'golden ticket', 'ltr': False, 'ico': 'key', 'tone': 'red'},
        'any': {'at': [206, 236], 't': 'بأيّ اسم', 't_en': 'as anyone', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'new': {'at': [42, 134], 't': 'مفتاحٌ جديد', 't_en': 'new key', 'ltr': False, 'ico': 'key', 'tone': 'teal'},
    },
}
tx(D, 'title', T('تذاكر Kerberos', 'Kerberos tickets'))
tx(D, 'lead', T('كلمة مرورٍ تُكتب مرّةً في الصباح، ولا تعبر الشبكة أبداً. كيف تُثبت أليس هويتها لكلّ خدمة بتذاكر لا تستطيع قراءتها، ولماذا يصير مفتاحٌ واحد أثمن ما في الشبكة.',
                'A password typed once in the morning that never crosses the network. How Alice proves her identity to every service with tickets she cannot read, and why a single key becomes the most valuable thing on the network.'))

KEYS = {'A': T('مفتاح أليس، من كلمة مرورها', "Alice's key, from her password"), 'K': T('مفتاح المركز', "the centre's key"),
        'F': T('مفتاح خادم الملفات', "the file server's key"), 'SK': T('مفتاح الجلسة مع المركز', 'session key with the centre'),
        'SF': T('مفتاح الجلسة مع خادم الملفات', 'session key with the file server')}
# من يملك كلّ مفتاحٍ في الأصل: المركز يشترك مع كلّ مستخدمٍ وخدمة، والجلستان تُوزَّعان في خطوتيهما
OWN = {'A': 'AK', 'K': 'K', 'F': 'KF', 'SK': 'AK', 'SF': 'AKF'}


def keys(cols, names, new=(), stolen=(), none=()):
    rows = []
    for n in names:
        c = []
        for col in cols:
            if (n, col) in none: c.append(None); continue
            has = col in OWN[n] or (n, col) in stolen
            c.append(('+' if (n, col) in new else '') + ('✓' if has else '✗'))
        rows.append(krow(KEYS[n], c))
    k = {'cols': cols, 'rows': rows}
    tx(k, 'h', T('من يملك أيّ مفتاح', 'Who holds which key'))
    if none: return tx(k, 'foot', T('«—» لم يصله بعد.', '“—” has not reached it yet.'))
    return tx(k, 'foot', T('من يملك مفتاحاً يقرأ ما شُفّر به، ويصنع مثله.', 'Whoever holds a key can read what it encrypted, and make more of it.'))


D['steps'] = [
    step(T('كلمة المرور لا تغادر الجهاز', 'The password never leaves the device'),
         T('تكتب أليس كلمة مرورها في حاسوبها صباحاً، فيرسل إلى خادم المصادقة (AS) اسمها وحده. يردّ المركز بمفتاح جلسةٍ مشفّرٍ بمفتاحٍ مشتقٍّ من كلمة مرورها، ومعه تذكرة منح التذاكر (TGT)، وهي مشفّرةٌ بمفتاح المركز نفسه فلا تستطيع أليس قراءتها.',
           'Alice types her password on her computer in the morning, and it sends only her name to the Authentication Server (AS). The centre replies with a session key encrypted under a key derived from her password, together with a ticket-granting ticket (TGT) encrypted under the centre\'s own key, so Alice cannot read it.'),
         hide=['M'], dim=['F'], badges=['pw', 'as'],
         flows=[{'p': ['A', 'S', 'K'], 'c': 'blue', 'label': 'name', 'd': 0.25, 'rm': 0.85},
                {'p': ['K', 'S', 'A'], 'c': 'gold', 'label': 'TGT', 'd': 2.7, 'lk': True, 'rm': 0.5}],
         pulses=[{'h': 'A', 't': {'f': 1}, 'c': 'amber'}],
         state=[chip(T('كلمة المرور', 'The password'), T('لم تعبر الشبكة', 'did not cross the network'), 'ok'),
                chip(T('أليس', 'Alice'), T('معها TGT', 'holds a TGT'), 'ok')],
         calc=calc(T('ردّ المركز', "The centre's reply"), [
             row(k=T('مفتاح الجلسة', 'Session key'), x=T('مشفّرٌ بمفتاح أليس', "encrypted under Alice's key")),
             row(k=T('التذكرة TGT', 'The TGT'), x=T('مشفّرةٌ بمفتاح المركز', "encrypted under the centre's key")),
             row(k=T('كلمة مرورٍ خاطئة', 'Wrong password'), x=T('لا يُفكّ الردّ، فيفشل الدخول', 'the reply cannot be decrypted, so login fails'))], '#B45309'),
         know=keys(['A', 'K', 'F'], ['A', 'K', 'F', 'SK'], new=[('SK', 'A'), ('SK', 'K')]),
         predict=pred(T('كيف يتأكّد المركز من كلمة مرور أليس وهي لم ترسلها؟', "How does the centre make sure of Alice's password if she never sent it?"),
                      T('لا يفكّ ردّه إلا من يعرفها', 'Only someone who knows it can decrypt the reply'),
                      T('يرسلها حاسوبها مختزَلة بدل نصّها', 'Her computer sends a hash of it instead of the text'),
                      T('يسأل خادم الملفات عنها', 'It asks the file server about it'),
                      T('يشترك المركز مع أليس في مفتاحٍ مشتقٍّ من كلمة مرورها، فيشفّر به الردّ. ومن لا يعرف الكلمة لا يستخرج مفتاح الجلسة، فلا تنفعه التذكرة. ولو أُرسل الاختزال لصار هو نفسه سرّاً يُلتقط.',
                        'The centre shares with Alice a key derived from her password and encrypts the reply with it. Whoever does not know the password cannot extract the session key, so the ticket is of no use. Had a hash been sent, it would itself have become a secret to capture.'))),
    step(T('تذكرةٌ لكلّ خدمة', 'A ticket for each service'),
         T('تريد أليس خادم الملفات، فلا يُطلب منها كلمة مرور. يرسل حاسوبها TGT إلى خادم منح التذاكر (TGS)، ومعها مُوثِّقٌ فيه ختمٌ زمني مشفّر بمفتاح الجلسة. يتحقّق الخادم منهما، ويصدر تذكرةً لخادم الملفات وحده، مشفّرةً بمفتاح ذلك الخادم.',
           'Alice wants the file server, and no password is asked for. Her computer sends the TGT to the Ticket Granting Server (TGS) with an authenticator holding a timestamp encrypted under the session key. The server checks both and issues a ticket for the file server alone, encrypted under that server\'s key.'),
         hide=['M'], dim=['F'], badges=['tgs'],
         flows=[{'p': ['A', 'S', 'K'], 'c': 'blue', 'label': 'TGT + stamp', 'd': 0.25, 'lk': True, 'rm': False},
                {'p': ['K', 'S', 'A'], 'c': 'gold', 'label': 'ticket', 'd': 2.7, 'lk': True, 'rm': 0.5}],
         pulses=[{'h': 'K', 't': {'f': 0}, 'c': 'gold'}],
         state=[chip(T('كلمة المرور', 'The password'), T('لم تُطلب ثانيةً', 'not asked for again'), 'ok'),
                chip(T('التذكرة الجديدة', 'The new ticket'), T('لخادم الملفات وحده', 'for the file server only'), 'ok')],
         calc=calc(T('ما يفحصه خادم منح التذاكر', 'What the Ticket Granting Server checks'), [
             row(k=T('التذكرة TGT', 'The TGT'), x=T('تُفكّ بمفتاح المركز', "decrypts under the centre's key")),
             row(k=T('المُوثِّق', 'Authenticator'), x=T('يُفكّ بمفتاح الجلسة، وختمه حديث', 'decrypts under the session key, with a fresh stamp')),
             row(k=T('النتيجة', 'Result'), x=T('تذكرة خدمة، ومفتاح جلسةٍ جديد', 'a service ticket and a new session key'))], '#B45309'),
         know=keys(['A', 'K', 'F'], ['A', 'K', 'F', 'SK', 'SF'], new=[('SF', 'A'), ('SF', 'K')], none=[('SF', 'F')]),
         predict=pred(T('لماذا لا تكفي التذكرة وحدها، فيُطلب معها مُوثِّق؟', 'Why is the ticket not enough on its own, so that an authenticator is required?'),
                      T('لأنّ التذكرة تُلتقط من الشبكة، والمُوثِّق يثبت حيازة مفتاح الجلسة', 'Because a ticket can be captured from the network; the authenticator proves possession of the session key'),
                      T('لأنّ التذكرة غير مشفّرة', 'Because the ticket is not encrypted'),
                      T('لأنّ المُوثِّق يحمل كلمة المرور', 'Because the authenticator carries the password'),
                      T('التذكرة مشفّرة، لكنّ من يلتقطها يستطيع أن يرسلها كما هي. أمّا المُوثِّق فيُصنع في كلّ مرّة بمفتاح الجلسة، ولا يملكه إلا من فكّ ردّ المركز بكلمة مروره.',
                        'The ticket is encrypted, but whoever captures it can send it on unchanged. The authenticator is made afresh each time with the session key, which only someone who decrypted the centre\'s reply with their password holds.'))),
    step(T('خادم الملفات لا يسأل أحداً', 'The file server asks no one'),
         T('تقدّم أليس التذكرة ومُوثِّقاً جديداً إلى خادم الملفات. يفكّ التذكرة بمفتاحه، فيجد فيها اسم أليس ومفتاح الجلسة، ويتحقّق بها من الختم الزمني، ثمّ يمنح الوصول. لم يسأل المركز، ولم يرَ كلمة مرور. ويستطيع أن يثبت هويته لأليس في المقابل.',
           'Alice presents the ticket and a new authenticator to the file server. It decrypts the ticket with its own key, finds Alice\'s name and the session key inside, uses it to check the timestamp, and grants access. It did not ask the centre and never saw a password. It can prove its own identity to Alice in return.'),
         hide=['M'], dim=['K'], badges=['okA'], okAt=1,
         flows=[{'p': ['A', 'S', 'F'], 'c': 'blue', 'label': 'ticket + stamp', 'd': 0.25, 'lk': True, 'rm': 0.5},
                {'p': ['F', 'S', 'A'], 'c': 'green', 'label': 'OK', 'd': 2.8, 'lk': True, 'rm': False}],
         pulses=[{'h': 'F', 't': {'f': 0}, 'c': 'green'}],
         state=[chip(T('الوصول', 'Access'), T('مُنح', 'granted'), 'ok'),
                chip(T('المصادقة', 'Authentication'), T('متبادلة إن طُلبت', 'mutual if requested'), 'ok')],
         calc=calc(T('فحص الختم الزمني', 'Checking the timestamp'), [
             row(k=T('ختم المُوثِّق', 'Stamp'), v=STAMP), row(k=T('ساعة الخادم', 'Server clock'), v=NOW3),
             row(k=T('الفرق', 'Difference'), v='%d ≤ %d min' % (D3, LIMIT), hl=True),
             row(k=T('الحكم', 'Verdict'), x=T('مقبول', 'accepted'))], '#059669'),
         know=keys(['A', 'K', 'F'], ['A', 'K', 'F', 'SK', 'SF'], new=[('SF', 'F')]),
         predict=pred(T('كيف وثق خادم الملفات بتذكرةٍ جاءته من أليس، دون أن يسأل المركز؟', 'How did the file server trust a ticket handed over by Alice without asking the centre?'),
                      T('فُكّت بمفتاحه الذي لا يعرفه إلا هو والمركز', 'It decrypted under its own key, known only to it and the centre'),
                      T('لأنّ أليس وقّعتها بمفتاحها الخاص', 'Because Alice signed it with her private key'),
                      T('لأنّها وصلت من داخل شبكة الجامعة', 'Because it came from inside the university network'),
                      T('لا مفتاح عامّاً هنا ولا توقيع، بل سرٌّ مشترك بين الخادم والمركز. فما فُكّ به لا بدّ أنّ المركز صنعه، ولا تستطيع أليس أن تغيّر فيه شيئاً. أمّا الموقع في الشبكة فلا يثبت هوية.',
                        'There is no public key or signature here, only a secret shared between the server and the centre. Whatever decrypts under it must have been made by the centre, and Alice cannot alter it. Being on the network proves no one\'s identity.'))),
    step(T('تذكرةٌ ملتقَطة وختمٌ قديم', 'A captured ticket with an old stamp'),
         T('التقطت مالوري من الشبكة تذكرة أليس ومُوثِّقها، وأعادت إرسالهما بعد عشرين دقيقة. التذكرة صحيحة، لكنّ الختم الزمني قديم، فيرفضه الخادم. ولا تستطيع مالوري أن تصنع ختماً جديداً، لأنّها لا تملك مفتاح الجلسة.',
           'Mallory captured Alice\'s ticket and authenticator from the network and resends them twenty minutes later. The ticket is valid, but the timestamp is old, so the server rejects it. Mallory cannot make a new stamp, because she does not hold the session key.'),
         dim=['A', 'K'], badges=['late'], at={'late': {'f': 0}},
         flows=[{'p': ['M', 'S', 'F'], 'c': 'red', 'label': 'ticket + stamp', 'd': 0.25, 'lk': True, 'drop': 0.5, 'rm': 0.66}],
         state=[chip(T('إعادة التشغيل', 'The replay'), T('مرفوضة', 'rejected'), 'ok'),
                chip(T('الشرط', 'The condition'), T('ساعاتٌ متقاربة', 'clocks in step'), 'warn')],
         calc=calc(T('فحص الختم الزمني', 'Checking the timestamp'), [
             row(k=T('ختم المُوثِّق', 'Stamp'), v=STAMP), row(k=T('ساعة الخادم', 'Server clock'), v=NOW4),
             row(k=T('الفرق', 'Difference'), v='%d > %d min' % (D4, LIMIT), hl=True),
             row(k=T('الحكم', 'Verdict'), x=T('مرفوض', 'rejected'))], '#B91C1C'),
         know=keys(['K', 'F', 'M'], ['A', 'K', 'F', 'SF']),
         predict=pred(T('تأخّرت ساعة حاسوب أليس عشر دقائق. ماذا يحدث حين تطلب ملفّاتها؟', "Alice's computer clock is ten minutes slow. What happens when she asks for her files?"),
                      T('يُرفض طلبها وهي صاحبة الحقّ', 'Her request is rejected although she is entitled'),
                      T('لا شيء، فالتذكرة صحيحة', 'Nothing: the ticket is valid'),
                      T('يصحّح الخادم ساعتها', "The server corrects her clock"),
                      T('الدفاع بالوقت يشترط ساعاتٍ متقاربة: فالختم الذي يتأخّر أكثر من خمس دقائق يبدو للخادم معاداً، أيّاً كان مرسله. ولهذا تُضبط ساعات الأجهزة من مصدرٍ واحد.',
                        'Defending with time requires clocks that agree: a stamp more than five minutes late looks replayed to the server, whoever sent it. That is why devices set their clocks from a single source.'))),
    step(T('التذكرة الذهبية', 'The golden ticket'),
         T('ثمن هذا التصميم تركيز الثقة في المركز. فإن سُرق مفتاحه، صنعت مالوري TGT بنفسها، بأيّ اسمٍ تشاء. يفكّها المركز بمفتاحه فتُفتح، فيظنّ أنّه أصدرها، ويعطيها تذكرةً لأيّ خدمة. لا كلمة مرورٍ هنا تُخمَّن، ولا حسابٌ يُخترق.',
           'The price of this design is that trust is concentrated in the centre. If its key is stolen, Mallory makes a TGT herself, in any name she likes. The centre decrypts it with its key, it opens, so the centre believes it issued it, and gives her a ticket for any service. There is no password to guess here and no account to break into.'),
         dim=['A'], badges=['gold', 'any'], at={'any': {'f': 2}},
         flows=[{'p': ['M', 'S', 'K'], 'c': 'red', 'label': 'TGT', 'd': 0.25, 'lk': True, 'rm': 0.5},
                {'p': ['K', 'S', 'M'], 'c': 'gold', 'label': 'ticket', 'd': 2.7, 'lk': True, 'rm': False},
                {'p': ['M', 'S', 'F'], 'c': 'red', 'label': 'ticket', 'd': 5.1, 'lk': True, 'rm': 0.85}],
         pulses=[{'h': 'M', 't': 0.05, 'c': 'red'}],
         state=[chip(T('مفتاح المركز', "The centre's key"), T('مسروق', 'stolen'), 'bad'),
                chip(T('المركز', 'The centre'), T('يصدّق ما لم يُصدره', 'believes what it never issued'), 'bad')],
         calc=calc(T('أثر كلّ مفتاحٍ إن سُرق', 'What each stolen key opens'), [
             row(k=T('مفتاح أليس', "Alice's key"), x=T('حساب أليس', "Alice's account")),
             row(k=T('مفتاح خادم الملفات', "File server's key"), x=T('خادم الملفات', 'the file server')),
             row(k=T('مفتاح المركز', "Center's key"), x=T('كلّ حساب، وكلّ خدمة', 'every account and every service'))], '#B91C1C'),
         know=keys(['K', 'F', 'M'], ['A', 'K', 'F'], new=[('K', 'M')], stolen=[('K', 'M')]),
         predict=pred(T('غيّرت أليس كلمة مرورها فور اكتشاف الاختراق. هل يوقف ذلك تذكرةً ذهبية صُنعت باسمها؟', 'Alice changes her password as soon as the breach is found. Does that stop a golden ticket made in her name?'),
                      T('لا، فالتذكرة مشفّرةٌ بمفتاح المركز لا بمفتاحها', "No: the ticket is encrypted under the centre's key, not hers"),
                      T('نعم، فقد تغيّر مفتاحها', 'Yes: her key has changed'),
                      T('نعم، بعد خمس دقائق', 'Yes, after five minutes'),
                      T('لا يدخل مفتاح أليس في صنع TGT المزوّرة ولا في فحصها. وحدّ الدقائق الخمس للختم الزمني لا لعمر التذكرة، ومن يصنع التذكرة يكتب لها العمر الذي يريد. فالعلاج في مفتاح المركز نفسه.',
                        'Alice\'s key plays no part in making or checking the forged TGT. The five-minute limit is for the timestamp, not the life of the ticket, and whoever makes a ticket writes the lifetime they like. The remedy lies in the centre\'s own key.'))),
    step(T('مفتاحٌ جديد للمركز', 'A new key for the centre'),
         T('يغيّر المسؤولون مفتاح المركز مرّتين متتاليتين، فيخرج المفتاح المسروق من ذاكرته. تعيد مالوري تقديم تذكرتها، فلا تُفكّ، فتُرفض. وتبطل معها تذاكر أليس أيضاً، فتكتب كلمة مرورها من جديد وتأخذ تذكرةً بالمفتاح الجديد.',
           'The administrators change the centre\'s key twice in a row, so the stolen key drops out of its history. Mallory presents her ticket again; it does not decrypt, and it is refused. Alice\'s tickets are void too, so she types her password again and receives a ticket under the new key.'),
         dim=['F'], badges=['new', 'okA'], okAt=2,
         flows=[{'p': ['M', 'S', 'K'], 'c': 'red', 'label': 'TGT', 'd': 0.25, 'lk': True, 'drop': 0.45, 'rm': False},
                {'p': ['A', 'S', 'K'], 'c': 'blue', 'label': 'name', 'd': 2.2, 'rm': False},
                {'p': ['K', 'S', 'A'], 'c': 'gold', 'label': 'TGT', 'd': 4.6, 'lk': True, 'rm': 0.55}],
         state=[chip(T('التذكرة الذهبية', 'The golden ticket'), T('لا تُفكّ', 'does not decrypt'), 'ok'),
                chip(T('المركز', 'The centre'), T('أوّل ما يُحمى', 'the first thing to protect'), 'warn')],
         calc=calc(T('حماية المركز', 'Protecting the centre'), [
             row(k=T('خادمٌ معزول', 'Isolated server'), x=T('لا يدخله إلا مديروه، ولا يؤدّي عملاً آخر', 'only its administrators log in, and it does nothing else')),
             row(k=T('تغيير مفتاحه', 'Changing its key'), x=T('دورياً، ومرّتين عند الاشتباه', 'periodically, and twice on suspicion')),
             row(k=T('المراقبة', 'Monitoring'), x=T('تذاكر لم يُصدرها المركز', 'tickets the centre never issued'))], '#0F766E'),
         know=keys(['K', 'F', 'M'], ['A', 'K', 'F'], new=[('K', 'K'), ('K', 'M')]),
         predict=pred(T('يشبه المركز هنا مزوّد الهوية في الدخول الموحّد. ما الدرس المشترك؟', 'The centre here resembles the identity provider in single sign-on. What is the shared lesson?'),
                      T('يقلّ احتمال الاختراق ويكبر أثره إن وقع', 'A breach becomes less likely, and its impact larger if it happens'),
                      T('يزول خطر كلمات المرور نهائياً', 'The risk of passwords disappears altogether'),
                      T('لا حاجة إلى مراقبة الخدمات بعده', 'Services no longer need monitoring'),
                      T('يلغي التركيز عشرات كلمات المرور المتفرّقة، ويجعل نقطةً واحدة تستحقّ أشدّ حماية (القسم 7.3). ولا يزول خطر كلمة المرور: فمن عرف كلمة أليس دخل باسمها.',
                        'Centralising removes dozens of scattered passwords and creates one point that deserves the strongest protection (Section 7.3). The password risk does not vanish: whoever knows Alice\'s password logs in as her.'))),
]
D['steps'][5]['def'] = ['K']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('الخطوات الستّ في الكتاب موزّعةٌ على خطوات المشهد الثلاث الأولى، رسالتان في كلٍّ منها. والأوقات من اختيار المشهد، وحدّ الدقائق الخمس هو الإعداد الافتراضي في Active Directory كما في الكتاب.',
          'The book\'s six steps are spread over the first three steps of the scene, two messages in each. The clock times are the scene\'s own choice; the five-minute limit is the Active Directory default, as in the book.'),
        T('خادم المصادقة وخادم منح التذاكر دوران في مركزٍ واحد، ولذلك رُسم جهازٌ واحد تتغيّر الشارة بجانبه.',
          'The Authentication Server and the Ticket Granting Server are two roles of one centre, so one device is drawn and the badge beside it changes.'),
        T('في الشبكات الحديثة يرسل الحاسوب مع اسم أليس ختماً زمنياً مشفّراً بمفتاحها، فلا يجيب المركز كلّ من يذكر اسماً. ولم يعرضه المشهد، كما لم يفصّله الكتاب.',
          'On modern networks the computer also sends, with Alice\'s name, a timestamp encrypted under her key, so the centre does not answer everyone who mentions a name. The scene leaves this out, as the book does.'),
        T('لو أعادت مالوري الإرسال خلال الدقائق الخمس لوجب أن يتذكّر الخادم المُوثِّقات التي رآها ليرفض المكرّر منها؛ فالختم الزمني يضيّق النافذة ولا يغلقها وحده.',
          'Had Mallory resent it within the five minutes, the server would need to remember the authenticators it has seen in order to refuse duplicates; the timestamp narrows the window but does not close it alone.'),
        T('تغيير مفتاح المركز مرّتين توصيةٌ من Microsoft وCISA، لأنّ حسابه في Active Directory (krbtgt) يحتفظ بآخر كلمتَي مرور. وهو إضافةٌ من المشهد إلى نصّ القسم. ويُجرى بخطّةٍ تمهل المفتاح الأوّل حتى ينتشر، ولا يُغني عن إخراج المهاجم من الشبكة أوّلاً.',
          'Changing the centre\'s key twice is recommended by Microsoft and CISA, because its account in Active Directory (krbtgt) keeps the last two passwords. It is the scene\'s addition to the section. It is done to a plan that lets the first change spread, and it does not replace evicting the attacker first.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('يقابل المشهد الشكل 7.6 وفقرات Kerberos في القسم 7.3: الخطوات الستّ، والأختام الزمنية، والتذكرة الذهبية. ويشرح القسم نفسه Kerberoasting وترك تشفير RC4، ولم يعرضهما المشهد.',
          'The scene corresponds to Figure 7.6 and the Kerberos passages of Section 7.3: the six steps, the timestamps and the golden ticket. The same section explains Kerberoasting and the retirement of RC4, which the scene does not show.'),
        T('وفكرة مركز توزيع المفاتيح من القسم 5.7.', 'The idea of a key distribution centre comes from Section 5.7.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('حلّ مشهد Diffie–Hellman مشكلة الاتفاق على سرٍّ بلا لقاء بالمفتاح العام، وتحلّها هذه الشبكة بطرفٍ ثالثٍ موثوق. ولكلٍّ ثمنه: شهاداتٌ هناك، ومركزٌ يُحرس هنا.',
          'The Diffie–Hellman scene solved the problem of agreeing on a secret without meeting by using public keys; this network solves it with a trusted third party. Each has its price: certificates there, a centre to guard here.'),
        T('وفي مشهد تسميم ARP صارت مالوري وسيطاً في الشبكة المحلية؛ وهنا لا تنفعها مشاهدة الحركة، لأنّ ما يمرّ تذاكر مشفّرة وأختامٌ تنتهي.',
          'In the ARP poisoning scene Mallory became a middleman on the local network; here watching the traffic does her no good, because what passes is encrypted tickets and stamps that expire.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: خادم المصادقة (AS)، وخادم منح التذاكر (TGS)، وتذكرة منح التذاكر (TGT)، والتذكرة الذهبية، وهجوم إعادة التشغيل. ويرد فيه Kerberos بصيغة «بروتوكول كيربيروس» ويوصى بإبقائه لاتينياً، وهو ما في المشهد.',
          'In the glossary: خادم المصادقة (Authentication Server, AS), خادم منح التذاكر (Ticket Granting Server, TGS), تذكرة منح التذاكر (ticket-granting ticket, TGT), التذكرة الذهبية (golden ticket) and هجوم إعادة التشغيل (replay attack). It lists Kerberos as بروتوكول كيربيروس and recommends keeping the name in Latin letters, as the scene does.'),
        T('المُوثِّق (Authenticator) هنا رسالةٌ فيها ختمٌ زمني؛ وفي المسرد «المصادِق» للكلمة الإنجليزية نفسها بمعنى آخر، هو الجهاز الذي يحرس منفذ الشبكة في IEEE 802.1X (الفصل 6).',
          'The authenticator (المُوثِّق) here is a message holding a timestamp; the glossary\'s المصادِق renders the same English word in another sense, the device that guards a network port in IEEE 802.1X (Chapter 6).'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)mimikatz|rubeus|impacket|dcsync'])
S = D['steps']
hold = lambda st, name, col: (lambda k: str(next(r for r in k['rows'] if r['k'] == KEYS[name]['ar'])['c'][k['cols'].index(col)] or '—').lstrip('+'))(st['know'])
for i, st in enumerate(S):
    # مفتاح المركز عند مالوري في خطوة السرقة وحدها، ولا يملكه غير المركز فيما عداها
    for c in st['know']['cols']:
        assert hold(st, 'K', c) == ('✓' if c == 'K' or (i == 4 and c == 'M') else '✗'), (i, c)
    # لا رسالة تحمل كلمة المرور
    assert not any(re.search('pass|pwd', f['label']) for f in st['flows']), i
times = set(re.findall(r'\b\d\d:\d\d\b', ' '.join(common.strings(D))))
assert times == {STAMP, NOW3, NOW4}, times
common.write_page(HERE, 'تذاكر Kerberos — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'تذاكر Kerberos · الشكل 7.6', 'Kerberos tickets · Fig. 7.6')])
print('مشهد تذاكر Kerberos: %d خطوات، والأوقات وجدول المفاتيح سليمة. كُتبت الملفّات في %s' % (len(S), HERE))
