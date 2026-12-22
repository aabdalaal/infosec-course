#!/usr/bin/env python3
"""سكربت بناء مشهد مفاتيح المرور والتصيّد بالوسيط (الشكل 7.5، القسم 7.2 من «أساسيات أمن المعلومات»).

النطاقان من الكتاب: university.example الحقيقي، وunivers1ty-login.example المزيّف. ويتحقّق السكربت من أنّ كلّ نطاقٍ
يظهر كاملاً ومطابقاً، ومن أنّ المفتاح الخاص لا تحمله رسالة ولا يملكه غير صاحبته، ومن أنّ التوقيع لا يصدر للمزيّف.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, krow, notes

REAL, FAKE = 'university.example', 'univers1ty-login.example'
assert REAL != FAKE and not FAKE.endswith('.' + REAL)
FAKE2 = FAKE.replace('-', '-\n')          # سطران في البطاقة الضيّقة

D = {
    'id': 'passkey_ch7', 'type': 'scene', 'hub': 'C', 'tint': True,
    'pos': {'C': [200, 190], 'A': [280, 150], 'P': [340, 174], 'V': [120, 150], 'F': [120, 230], 'M': [280, 230]},
    'hosts': {
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB'},
        'P': {'name': 'هاتف أليس', 'name_en': "Alice's phone", 'kind': 'phone', 'via': 'A', 'color': '#2563EB'},
        'V': {'name': 'بوابة الجامعة', 'name_en': 'University portal', 'kind': 'server', 'color': '#059669', 'rows': [['WEB', REAL]]},
        'F': {'name': 'موقعٌ مزيّف', 'name_en': 'Fake site', 'kind': 'server', 'color': '#B91C1C', 'rows': [['WEB', FAKE]]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C'},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud'},
    },
    'tags': [{'h': 'V', 'cx': 102, 'cy': 74, 'dir': 'down'}, {'h': 'F', 'cx': 122, 'cy': 304, 'dir': 'up'}],
    'plates': [{'id': 't-A', 'h': 'A', 'cx': 286, 'cy': 76, 'tx': 281, 'dir': 'down'},
               {'id': 't-M', 'h': 'M', 'cx': 290, 'cy': 264, 'tx': 281, 'dir': 'up'}],
    'badgePos': {'okA': [226, 116]},
    'pills': {
        'sess': {'at': [351, 210], 't': 'معها الجلسة', 't_en': 'has session', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'priv': {'at': [350, 120], 't': 'المفتاح هنا', 't_en': 'key stays', 'ltr': False, 'ico': 'lock', 'tone': 'amber'},
        'nokey': {'at': [350, 120], 't': 'لا مفتاح له', 't_en': 'no key for it', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
    },
}
tx(D, 'title', T('مفاتيح المرور والتصيّد', 'Passkeys and phishing'))
tx(D, 'lead', T('موقعٌ مزيّف يقف في المنتصف ويمرّر كلّ ما تكتبه أليس، حتى الرمز المؤقّت. لماذا ينجح أمام كلمة المرور ورمزها، ولماذا يعجز أمام مفتاح المرور وإن انخدعت أليس.',
                'A fake site stands in the middle and passes on everything Alice types, even the one-time code. Why it succeeds against a password and its code, and why it fails against a passkey even when Alice is fooled.'))


def have(rows):
    """rows: (تسمية، [أليس، البوابة، مالوري])"""
    k = {'cols': ['A', 'V', 'M'], 'rows': [krow(n, c) for n, c in rows]}
    tx(k, 'h', T('من يملك ماذا', 'Who holds what'))
    return tx(k, 'foot', T('من يملك الجلسة لا تُطلب منه كلمة مرور ولا مفتاح.', 'Whoever holds the session is asked for neither password nor key.'))


PW, SESS = T('كلمة المرور والرمز', 'password and code'), T('جلسة أليس', "Alice's session")
PRIV, PUB = T('المفتاح الخاص', 'private key'), T('المفتاح العام', 'public key')

D['steps'] = [
    step(T('موقعٌ يشبه الموقع', 'A site that looks like the site'),
         T('تصل إلى أليس رسالةٌ عاجلة فيها رابط، فتفتح صفحةً تطابق بوابة الجامعة في كلّ شيء إلا الاسم: %s بدل %s. تكتب كلمة مرورها، ثمّ الرمز المؤقّت من تطبيقها، كما تفعل كلّ يوم.' % (FAKE, REAL),
           'An urgent message brings Alice a link, and she opens a page that matches the university portal in everything but the name: %s instead of %s. She types her password, then the one-time code from her app, as she does every day.' % (FAKE, REAL)),
         hide=['P'], dim=['V'], badges=[],
         flows=[{'p': ['A', 'C', 'F'], 'c': 'blue', 'label': 'password', 'd': 0.25, 'rm': 0.5},
                {'p': ['A', 'C', 'F'], 'c': 'blue', 'label': 'code', 'd': 1.7, 'rm': 0.85}],
         state=[chip(T('الصفحة', 'The page'), T('مطابقة في الشكل', 'identical in looks'), 'warn'),
                chip(T('النطاق', 'The domain'), T('مختلف', 'different'), 'bad')],
         calc=calc(T('الفرق الوحيد', 'The only difference'), [
             row(k=T('الحقيقي', 'Real'), v=REAL), row(k=T('المفتوح', 'Opened'), v=FAKE2, hl=True)], '#B91C1C',
             T('الرقم 1 مكان الحرف i، وكلمةٌ زائدة.', 'The digit 1 in place of the letter i, and an extra word.')),
         know=have([(PW, ['✓', '✗', '+✓']), (SESS, ['✗', '✗', '✗'])]),
         predict=pred(T('يظهر القفل في شريط العنوان، والاتصال مشفّر. على ماذا يدلّ ذلك؟', 'The padlock shows in the address bar and the connection is encrypted. What does that tell Alice?'),
                      T('أنّها متّصلة بصاحب هذا النطاق، أيّاً كان', 'That she is connected to whoever owns this domain'),
                      T('أنّها في موقع الجامعة', 'That she is on the university site'),
                      T('أنّ الموقع آمنٌ ولا يسرق ما تكتبه', 'That the site is safe and will not steal what she types'),
                      T('تشهد الشهادة أنّ المفتاح لصاحب النطاق المكتوب، ومالوري تملك نطاقها المزيّف فتأخذ له شهادةً صحيحة (القسم 5.8). فالقفل يحمي الطريق، ولا يقول من في آخره.',
                        'A certificate attests that the key belongs to the owner of the domain shown, and Mallory owns her fake domain, so she gets a valid certificate for it (Section 5.8). The padlock protects the road; it does not say who stands at the end of it.'))),
    step(T('التمرير في ثوانٍ', 'Relayed in seconds'),
         T('لا يخزّن الموقع المزيّف ما كتبته أليس لوقتٍ لاحق، بل يمرّره إلى البوابة الحقيقية فوراً، والرمز ما زال صالحاً. تقبله البوابة وتفتح جلسة، فيحتفظ بها الوسيط. دخلت مالوري باسم أليس، والعامل الثاني عمل كما صُمّم.',
           'The fake site does not store what Alice typed for later; it passes it straight on to the real portal while the code is still valid. The portal accepts and opens a session, which the middleman keeps. Mallory is in as Alice, and the second factor worked just as designed.'),
         hide=['P'], dim=['A'], badges=['sess'], at={'sess': {'f': 2}},
         flows=[{'p': ['F', 'C', 'V'], 'c': 'red', 'label': 'password + code', 'd': 0.25, 'rm': 0.5},
                {'p': ['V', 'C', 'F'], 'c': 'green', 'label': 'session', 'd': 2.6, 'rm': False},
                {'p': ['F', 'C', 'M'], 'c': 'red', 'label': 'session', 'd': 4.9, 'rm': False}],
         state=[chip(T('العامل الثاني', 'The second factor'), T('مُرِّر كما هو', 'relayed as it is'), 'bad'),
                chip(T('الجلسة', 'The session'), T('عند مالوري', 'with Mallory'), 'bad')],
         calc=calc(T('هل يصدّ التصيّد بالوسيط؟', 'Does it stop a phishing middleman?'), [
             row(k=T('رسالة نصية', 'Text message'), x=T('لا، يُمرَّر رمزها', 'no, its code is relayed')),
             row(k=T('تطبيق TOTP', 'TOTP app'), x=T('لا، يُمرَّر رمزه', 'no, its code is relayed')),
             row(k=T('إشعارٌ بمطابقة الأرقام', 'Push with number matching'), x=T('لا، يصدّ الإرهاق وحده', 'no, it stops fatigue only'))], '#B91C1C'),
         know=have([(PW, ['✓', '+✓', '✓']), (SESS, ['✗', '✓', '+✓'])]),
         predict=pred(T('ينتهي الرمز المؤقّت بعد ثوانٍ قليلة. فلماذا لم يحمِ أليس؟', 'The one-time code expires within seconds. Why did it not protect Alice?'),
                      T('لأنّ التمرير آليّ يسبق انتهاءه، والجلسة تبقى بعده', 'Because the relay is automatic and beats the expiry, and the session outlives it'),
                      T('لأنّ مالوري خمّنت الرمز التالي', 'Because Mallory guessed the next code'),
                      T('لأنّ تطبيق أليس مخترَق', "Because Alice's app is compromised"),
                      T('يصدّ الرمزُ كلمةَ مرورٍ سُرقت أمس، لا وسيطاً حاضراً الآن. وعلّته أنّ الرمز لا يعرف لمن يُكتب: إنسانٌ يقرؤه ويكتبه في أيّ صفحةٍ أمامه.',
                        'A code stops a password stolen yesterday, not a middleman present right now. Its weakness is that it does not know whom it is being typed for: a person reads it and types it into whatever page is in front of them.'))),
    step(T('مفتاحٌ لموقعٍ واحد', 'A key for one site'),
         T('تسجّل أليس مفتاح مرور في البوابة الحقيقية. يولّد هاتفها زوج مفاتيح خاصّاً بالنطاق %s وحده، فيحتفظ بالمفتاح الخاص ويرسل العام. ولا يبقى عند الجامعة سرٌّ يُسرق من قاعدة بياناتها.' % REAL,
           'Alice registers a passkey with the real portal. Her phone generates a key pair for the domain %s alone, keeps the private key and sends the public one. The university is left with no secret that could be stolen from its database.' % REAL),
         hide=['F', 'M'], badges=['priv'],
         flows=[{'p': ['P', 'A', 'C', 'V'], 'c': 'blue', 'label': 'public key', 'd': 0.9, 'rm': 0.63}],
         pulses=[{'h': 'P', 't': 0.05, 'c': 'amber'}],
         state=[chip(T('المفتاح الخاص', 'Private key'), T('في الهاتف', 'on the phone'), 'ok'),
                chip(T('عند الجامعة', 'At the university'), T('مفتاحٌ عام فقط', 'only a public key'), 'ok')],
         calc=calc(T('ما يحفظه كلّ طرف', 'What each side stores'), [
             row(k=T('الهاتف', 'Phone'), x=T('المفتاح الخاص، ومعه اسم النطاق', 'the private key, with the domain name')),
             row(k=T('النطاق', 'Domain'), v=REAL, hl=True),
             row(k=T('البوابة', 'Portal'), x=T('المفتاح العام', 'the public key'))], '#2563EB'),
         know=have([(PRIV, ['+✓', '✗', '✗']), (PUB, ['✓', '+✓', '✗']), (SESS, ['✗', '✗', '✗'])]),
         predict=pred(T('سُرقت قاعدة بيانات البوابة بعد التسجيل. ماذا يستطيع السارق أن يفعل بما فيها من مفاتيح المرور؟', "The portal's database is stolen after registration. What can the thief do with the passkey data in it?"),
                      T('لا شيء، فالمفتاح العام يتحقّق ولا يوقّع', 'Nothing: a public key verifies but does not sign'),
                      T('يدخل بها إلى الحسابات كلّها', 'Log in to every account with it'),
                      T('يخمّن منها المفاتيح الخاصة خارج الشبكة', 'Guess the private keys from it offline'),
                      T('هذا فرقٌ جوهري عن كلمات المرور: اختزالها المسروق يُخمَّن خارج الشبكة، أمّا المفتاح العام فلا يُستخرج منه الخاص عملياً (الفصل 5).',
                        'This is a fundamental difference from passwords: a stolen hash can be guessed offline, whereas the private key cannot in practice be derived from the public one (Chapter 5).'))),
    step(T('تحدٍّ وتوقيع', 'A challenge and a signature'),
         T('عند الدخول ترسل البوابة تحدّياً جديداً. يضيف إليه المتصفّح نطاق الموقع الذي طلبه، ويطلب الهاتف بصمة أليس ليفتح المفتاح، ثمّ يوقّع. تتحقّق البوابة من التوقيع بالمفتاح العام، فتدخل أليس دون أن تكتب شيئاً.',
           'At login the portal sends a new challenge. The browser adds the domain of the site that asked, the phone asks for Alice\'s fingerprint to unlock the key, and then it signs. The portal checks the signature with the public key, and Alice is in without typing anything.'),
         hide=['F', 'M'], badges=['priv', 'okA'], okAt=1,
         flows=[{'p': ['V', 'C', 'A', 'P'], 'c': 'green', 'label': 'challenge', 'd': 0.25, 'rm': 0.12},
                {'p': ['P', 'A', 'C', 'V'], 'c': 'blue', 'label': 'signature', 'd': 3.7, 'sg': True, 'rm': 0.63}],
         pulses=[{'h': 'P', 't': {'f': 0}, 'c': 'amber'}],
         state=[chip(T('البصمة', 'Fingerprint'), T('لا تغادر الهاتف', 'never leaves the phone'), 'ok'),
                chip(T('التوقيع', 'Signature'), T('لهذا الموقع وهذه المرّة', 'for this site and this time'), 'ok')],
         calc=calc(T('ما يوقّعه الهاتف', 'What the phone signs'), [
             row(k=T('التحدّي', 'Challenge'), x=T('جديدٌ في كلّ دخول', 'new at every login')),
             row(k=T('النطاق', 'Domain'), v=REAL, hl=True),
             row(k=T('من كتبه؟', 'Written by'), x=T('المتصفّح، لا الموقع ولا أليس', 'the browser, not the site or Alice'))], '#059669'),
         know=have([(PRIV, ['✓', '✗', '✗']), (PUB, ['✓', '✓', '✗']), (SESS, ['+✓', '+✓', '✗'])]),
         predict=pred(T('التقط متنصّتٌ التوقيع كاملاً. لماذا لا ينفعه غداً؟', 'An eavesdropper captures the whole signature. Why is it no use tomorrow?'),
                      T('لأنّ البوابة سترسل تحدّياً آخر، والتوقيع لا يصلح إلا لتحدّيه', 'Because the portal will send another challenge, and a signature fits only its own'),
                      T('لأنّ التوقيع يحمل بصمة أليس فيُكشف', "Because the signature carries Alice's fingerprint and would be noticed"),
                      T('لأنّ المفتاح العام يتغيّر كلّ يوم', 'Because the public key changes every day'),
                      T('هذا هو التحدّي والاستجابة (الشكل 7.3): قيمةٌ جديدة في كلّ مرّة تجعل المسجَّل بلا قيمة. أمّا البصمة فتفتح المفتاح داخل الهاتف ولا تدخل في التوقيع.',
                        'This is challenge and response (Figure 7.3): a new value each time makes a recording worthless. The fingerprint unlocks the key inside the phone and is not part of the signature.'))),
    step(T('الوسيط يعود، والهاتف لا يوقّع', 'The middleman returns, and the phone does not sign'),
         T('تنخدع أليس مرّةً أخرى وتفتح الموقع المزيّف. يأخذ الوسيط تحدّياً حقيقياً من البوابة ويمرّره إليها. لكنّ المتصفّح يعطي الهاتف اسم النطاق المفتوح فعلاً، %s، فلا يجد الهاتف مفتاحاً له. لا توقيع، ولا جلسة.' % FAKE,
           'Alice is fooled again and opens the fake site. The middleman takes a genuine challenge from the portal and relays it to her. But the browser gives the phone the domain that is actually open, %s, and the phone finds no key for it. No signature, no session.' % FAKE),
         badges=['nokey'], at={'nokey': {'f': 1}},
         flows=[{'p': ['V', 'C', 'F'], 'c': 'green', 'label': 'challenge', 'd': 0.25, 'rm': 0.12},
                {'p': ['F', 'C', 'A', 'P'], 'c': 'red', 'label': 'challenge', 'd': 2.6, 'drop': 0.5, 'rm': 0.42}],
         state=[chip(T('أليس', 'Alice'), T('انخدعت', 'was fooled'), 'warn'),
                chip(T('الهاتف', 'The phone'), T('لم ينخدع', 'was not'), 'ok')],
         calc=calc(T('بحث الهاتف عن مفتاح', 'The phone looks for a key'), [
             row(k=T('النطاق الطالب', 'Asking domain'), v=FAKE2, hl=True),
             row(k=T('المفتاح المحفوظ', 'Key stored for'), v=REAL),
             row(k=T('النتيجة', 'Result'), x=T('لا تطابق، فلا توقيع', 'no match, so no signature'))], '#0F766E'),
         know=have([(PRIV, ['✓', '✗', '✗']), (PUB, ['✓', '✓', '✗']), (SESS, ['✗', '✗', '+✗'])]),
         predict=pred(T('لماذا لا يكتب الموقع المزيّف النطاق الحقيقي في الطلب ليخدع الهاتف؟', 'Why does the fake site not simply write the real domain in the request to fool the phone?'),
                      T('لأنّ المتصفّح يأخذ النطاق من العنوان المفتوح ولا يصدّق الصفحة', 'Because the browser takes the domain from the open address and does not believe the page'),
                      T('لأنّ الهاتف يسأل أليس إن كان الموقع صحيحاً', 'Because the phone asks Alice whether the site is right'),
                      T('لأنّ البوابة تحجب عنوان مالوري', "Because the portal blocks Mallory's address"),
                      T('يرفض المتصفّح طلب مفتاحٍ لنطاقٍ لا يخصّ الصفحة، ويكتب النطاق الفعلي في البيانات الموقَّعة. وهذا هو ربط الأصل: لم يعد الأمان متوقّفاً على أن تنتبه أليس إلى حرف.',
                        'The browser refuses a request for a key belonging to a domain that is not the page\'s own, and writes the actual domain into the signed data. This is origin binding: safety no longer depends on Alice noticing a letter.'))),
    step(T('ما لا يحميه المفتاح', 'What the key does not protect'),
         T('يحمي المفتاح الدخول ولا يحمي ما بعده. فإن أصيب حاسوب أليس ببرمجيةٍ خبيثة، سُرقت منه الجلسة المفتوحة وتجاوزت مالوري المفتاح كلّه. وكذلك إن أقنعت مكتب الدعم بأنّها أليس فأعاد تعيين الحساب.',
           'The key protects the login, not what comes after it. If Alice\'s computer is infected with malware, the open session is stolen from it and Mallory bypasses the key altogether. The same happens if she convinces the help desk that she is Alice and has the account reset.'),
         hide=['F'], badges=['priv', 'sess'], at={'sess': {'f': 0}},
         flows=[{'p': ['A', 'C', 'M'], 'c': 'red', 'label': 'session', 'd': 0.25, 'rm': 0.5},
                {'p': ['M', 'C', 'V'], 'c': 'red', 'label': 'session', 'd': 2.6, 'rm': 0.85}],
         state=[chip(T('المفتاح', 'The key'), T('لم يُسرق', 'was not stolen'), 'ok'),
                chip(T('الجلسة', 'The session'), T('سُرقت بعد الدخول', 'stolen after login'), 'bad')],
         calc=calc(T('طبقاتٌ تكمل المفتاح', 'Layers that complete the key'), [
             row(k=T('الجلسة', 'Session'), x=T('عمرٌ قصير، وإعادة تحقّق قبل العمليات الحسّاسة', 'a short life, and a fresh check before sensitive actions')),
             row(k=T('الجهاز', 'Device'), x=T('تحديثٌ وحمايةٌ من البرمجيات الخبيثة', 'updates and malware protection')),
             row(k=T('مكتب الدعم', 'Help desk'), x=T('تحقّقٌ صارم قبل إعادة التعيين', 'strict verification before a reset'))], '#0F766E'),
         know=have([(PRIV, ['✓', '✗', '✗']), (PUB, ['✓', '✓', '✗']), (SESS, ['✓', '✓', '+✓'])]),
         predict=pred(T('أبقت الجامعة كلمة المرور والرسالة النصية بديلاً لمن نسي هاتفه. ما أثر ذلك؟', 'The university kept password plus text message as a fallback for anyone who forgets their phone. What is the effect?'),
                      T('يعود التصيّد من البديل، فالحماية بقدر أضعف طريق', 'Phishing returns through the fallback: protection is only as good as the weakest path'),
                      T('لا أثر، ما دام المفتاح مفعَّلاً', 'None, as long as the passkey is enabled'),
                      T('يضعف المفتاح الخاص نفسه', 'The private key itself becomes weaker'),
                      T('يعرض الموقع المزيّف على الضحية البديل بدل المفتاح، ثمّ يمرّر ما تكتبه كما في الخطوة الثانية. فالبديل السليم مفتاح مرورٍ ثانٍ على جهازٍ آخر، أو استعادةٌ بتحقّقٍ صارم.',
                        'The fake site offers the victim the fallback instead of the key, then relays what she types as in step 2. The sound fallback is a second passkey on another device, or a recovery with strict verification.'))),
]
D['steps'][2]['def'] = ['P']
D['steps'][3]['def'] = ['P', 'V']
D['steps'][4]['def'] = ['P']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('النطاقان %s و%s من مثال القسم 7.2، وأحكام العوامل الثانية من جدوله. ونطاق .example محجوزٌ للأمثلة فلا يخصّ أحداً.' % (REAL, FAKE),
          'The domains %s and %s come from the example in Section 7.2, and the verdicts on second factors from its table. The .example domain is reserved for examples and belongs to no one.' % (REAL, FAKE)),
        T('رُسم الهاتف مُصادِقاً، وقد يكون مفتاح أمان أو الحاسوب نفسه. ويجري الحوار بين الموقع والمُصادِق من خلال المتصفّح في حاسوب أليس، ولذلك تمرّ الرسائل بها.',
          'The authenticator is drawn as a phone; it could equally be a security key or the computer itself. The site and the authenticator talk through the browser on Alice\'s computer, which is why the messages pass through her.'),
        T('تتعدّد الصفحات والطلبات في الواقع بين الموقع المزيّف والبوابة؛ وجمعها المشهد في رسالةٍ أو اثنتين.',
          'In reality many pages and requests pass between the fake site and the portal; the scene gathers them into one or two messages.'),
        T('أثر البديل الضعيف في سؤال الخطوة الأخيرة، وعمر الجلسة القصير، إضافتان من المشهد توافقان نصّ القسمين 7.6 و7.7.',
          'The effect of a weak fallback in the last question, and the short session life, are the scene\'s additions, in keeping with Sections 7.6 and 7.7.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('يقابل المشهد الشكل 7.5 والقسم 7.2: التصيّد بالوسيط، وجدول العوامل الثانية، والتسجيل، والدخول، وربط الأصل. وتقابل خطوته الأخيرة قول الكتاب إنّ المفتاح يحمي الدخول ولا يحمي ما بعده.',
          'The scene corresponds to Figure 7.5 and Section 7.2: phishing through a middleman, the table of second factors, registration, login and origin binding. Its last step matches the book\'s remark that the key protects the login and not what follows.'),
        T('ويقابل سؤال تمارين الفصل عن العامل الذي يصدّ الإرهاق والوسيط معاً.', 'It also matches the exercise that asks which factor stops both fatigue and the middleman.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('هذا وسيطٌ رابع في المشاهد: في تبادل المفاتيح، وفي مصافحة TLS، وفي الشبكة المحلية، وهنا في اسم الموقع. وفي كلّ مرّة يوقفه ربط ما يُرسَل بهوية من يستقبله.',
          'This is the fourth middleman in the scenes: in key exchange, in the TLS handshake, on the local network, and here in the name of the site. Each time, what stops it is tying what is sent to the identity of whoever receives it.'),
        T('وفي مشهد Kerberos مفتاحٌ مشترك يعرفه المركز فيُسرق منه؛ وهنا لا يعرف الخادم سرّاً أصلاً.',
          'In the Kerberos scene a shared key is known to the centre and can be stolen from it; here the server knows no secret at all.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: مفتاح المرور (Passkey)، والمصادقة المقاومة للتصيّد، والتحدّي والاستجابة، ومطابقة الأرقام، والمفتاح العام، واختطاف الجلسة.',
          'In the glossary: مفتاح المرور (passkey), المصادقة المقاومة للتصيّد (phishing-resistant authentication), التحدّي والاستجابة (challenge–response), مطابقة الأرقام (number matching), المفتاح العام (public key) and اختطاف الجلسة (session hijacking).'),
        T('ربط الأصل (Origin Binding) والتصيّد بالوسيط بصيغتيهما في نصّ القسم 7.2.', 'ربط الأصل (origin binding) and التصيّد بالوسيط (phishing through a middleman) follow the wording of Section 7.2.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)evilginx|modlishka|gophish'])
S = D['steps']
cell = lambda st, name, col: next((r['c'][['A', 'V', 'M'].index(col)] for r in st['know']['rows'] if r['k'] == name['ar']), None)
for i, st in enumerate(S):
    assert not any('private' in f['label'] for f in st['flows']), i
    for f in st['flows']:                                  # لا توقيع يذهب إلى الموقع المزيّف
        assert not (f['label'] == 'signature' and 'F' in f['p']), i
    if cell(st, PRIV, 'A'): assert cell(st, PRIV, 'V') == cell(st, PRIV, 'M') == '✗', i
    assert ('sess' in st['badges']) == ((cell(st, SESS, 'M') or '').lstrip('+') == '✓'), i
for s in common.strings(D):
    for m in re.findall(r'[a-z0-9-]+\.example', s.replace('\n', '')): assert m in (REAL, FAKE), (m, s)
common.write_page(HERE, 'مفاتيح المرور والتصيّد — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'مفاتيح المرور · الشكل 7.5', 'Passkeys · Fig. 7.5')])
print('مشهد مفاتيح المرور: %d خطوات، والنطاقان والمفاتيح سليمة. كُتبت الملفّات في %s' % (len(S), HERE))
