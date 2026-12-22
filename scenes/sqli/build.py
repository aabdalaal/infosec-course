#!/usr/bin/env python3
"""سكربت بناء مشهد حقن SQL (الشكل 8.2، القسمان 8.2 و8.8 من «أساسيات أمن المعلومات»).

المثال مثال الكتاب: صفحة دخول بوابة الطلبة، والمعرّف w1234567، وجدول students. ولا يكتب المشهد حمولة الحقن، بل يصف
ما تفعله ببنية الاستعلام؛ ويرفض السكربت أيّ نصٍّ فيه حمولةٌ جاهزة. ويتحقّق من مطابقة صفوف النتيجة لما تقوله الخطوة.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, krow, notes

SIZE = 5
SID = 'w1234567'
D = {
    'id': 'sqli_ch8', 'type': 'scene', 'hub': 'W', 'tint': True,
    'pos': {'W': [200, 190], 'A': [280, 150], 'M': [280, 230], 'D': [120, 230]},
    'hosts': {
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB', 'rows': [['ID', SID]]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C'},
        'W': {'name': 'بوابة الطلبة', 'name_en': 'Student portal', 'kind': 'server', 'color': '#475569', 'print': ['APP', 10.5, 22]},
        'D': {'name': 'قاعدة البيانات', 'name_en': 'Database', 'kind': 'db', 'color': '#059669'},
    },
    'tags': [{'h': 'A', 'cx': 300, 'cy': 64, 'dir': 'down'}],
    'plates': [{'id': 't-M', 'h': 'M', 'cx': 284, 'cy': 264, 'tx': 281, 'dir': 'up'},
               {'id': 't-D', 'h': 'D', 'cx': 116, 'cy': 268, 'tx': 119, 'dir': 'up'},
               {'id': 't-W', 'h': 'W', 'cx': 192, 'cy': 126, 'tx': 200, 'dir': 'down'},
               {'id': 'pl-q', 'text': 'صفوف النتيجة', 'text_en': 'Rows returned', 'cx': 60, 'cy': 106, 'tx': 52, 'dir': 'down'}],
    'queue': {'size': SIZE, 'pos': [52, 200]},
    'badgePos': {'full': [52, 139], 'okA': [324, 118]},
    'words': {'full': 'كلّ الصفوف', 'full_en': 'ALL ROWS'},
    'pills': {
        'code': {'at': [201, 234], 't': 'صار شيفرة', 't_en': 'now code', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'data': {'at': [201, 234], 't': 'بقي بيانات', 't_en': 'stays data', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
        'waf': {'at': [214, 234], 't': 'WAF', 'ico': 'eye', 'tone': 'amber'},
        'in': {'at': [350, 204], 't': 'دخلت', 't_en': 'logged in', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'out': {'at': [350, 204], 't': 'لم تدخل', 't_en': 'no entry', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
    },
}
tx(D, 'title', T('حقن SQL', 'SQL injection'))
tx(D, 'lead', T('حقلٌ في صفحة دخول، ومدخلٌ يصير جزءاً من الأمر. كيف تدخل مالوري بلا كلمة مرور، ولماذا يكفي سطرٌ واحد في الشيفرة ليُبطل الهجوم من أصله.',
                'A field on a login page, and an input that becomes part of the command. How Mallory gets in without a password, and why one line of code is enough to defeat the attack at its root.'))


def who(changes, needs, sees):
    return {'cols': ['A', 'M'], 'rows': [
        krow(T('يغيّر بنية الاستعلام', 'changes the structure of the query'), changes),
        krow(T('يحتاج كلمة مرور صحيحة', 'needs a correct password'), needs),
        krow(T('يرى صفوف غيره', "sees other people's rows"), sees)]}


def K(changes, needs, sees):
    k = who(changes, needs, sees)
    tx(k, 'h', T('ما يستطيعه كلّ مستخدم', 'What each user can do'))
    return tx(k, 'foot', T('«—» لا ينطبق في هذه الخطوة.', '“—” does not apply in this step.'))


def rows_at(t0, who_, n): return [{'t': round(t0 + .18 * i, 2), 'op': '+', 'who': who_} for i in range(n)]


QUERY = "SELECT *\nFROM students\nWHERE id = '…'\nAND pwd_hash = '…'"
D['steps'] = [
    step(T('دخولٌ عادي: صفٌّ واحد', 'A normal login: one row'),
         T('تكتب أليس معرّفها وكلمة مرورها في بوابة الطلبة. يلصق التطبيق ما كتبته في نصّ الاستعلام، ويسأل قاعدة البيانات عن طالبٍ يحمل هذا المعرّف وهذا الاختزال معاً. يتطابق صفٌّ واحد، فتدخل أليس إلى حسابها.',
           'Alice types her ID and password into the student portal. The application pastes what she typed into the text of the query and asks the database for a student with both this ID and this password hash. One row matches, and Alice enters her account.'),
         hide=['M'], badges=['okA'], okAt=2,
         flows=[{'p': ['A', 'W'], 'c': 'blue', 'label': 'HTTP', 'd': 0.25, 'rm': 0.72},
                {'p': ['W', 'D'], 'c': 'slate', 'label': 'SQL', 'd': 1.6, 'rm': 0.62},
                {'p': ['D', 'W', 'A'], 'c': 'green', 'label': '1 row', 'd': 3.1, 'rm': False}],
         gauge={'ev': [{'f': 1, 'op': '+', 'who': 'A'}]},
         state=[chip(T('المدخل', 'The input'), T('قيمة', 'a value'), 'ok'),
                chip(T('النتيجة', 'The result'), T('صفٌّ واحد', 'one row'), 'ok')],
         calc=calc(T('الاستعلام الذي يبنيه التطبيق', 'The query the application builds'), [
             row(k=T('الاستعلام', 'Query'), v=QUERY),
             row(k=T('المعرّف', 'ID'), v=SID, hl=True)], '#475569',
             T('يوضع ما يكتبه المستخدم بين علامتَي اقتباس في نصّ الاستعلام.', 'What the user types goes between quotation marks in the query text.')),
         know=K(['✗', None], ['✓', None], ['✗', None]),
         predict=pred(T('أين الخلل في طريقة بناء هذا الاستعلام، وإن عمل كما ينبغي؟', 'Where is the flaw in the way this query is built, even though it works?'),
                      T('يختلط كلام المستخدم بكلام المطوّر في نصٍّ واحد', "The user's words and the developer's words are mixed in one text"),
                      T('كلمة المرور تُخزَّن مختزَلة', 'The password is stored as a hash'),
                      T('الاتصال بين أليس والبوابة مشفّر', 'The connection between Alice and the portal is encrypted'),
                      T('تتلقّى قاعدة البيانات نصّاً واحداً، ولا تعرف أيّ جزءٍ منه كتبه المطوّر وأيّه كتبه المستخدم. أمّا الاختزال والتشفير فتدبيران سليمان، لكنّهما لا يمسّان هذا الخلل: فالتشفير يحمي المدخل في الطريق ولا يجعله موثوقاً.',
                        'The database receives a single text and cannot tell which part the developer wrote and which the user wrote. Hashing and encryption are sound measures, but they do not touch this flaw: encryption protects the input in transit, it does not make it trustworthy.'))),
    step(T('المدخل يصير شيفرة', 'The input becomes code'),
         T('تكتب مالوري في حقل المعرّف نصّاً لا يشبه معرّفاً. يبدأ بفاصلةٍ عليا تغلق القيمة قبل أوانها، فيخرج ما بعدها من البيانات ويصير جزءاً من الأمر نفسه: شرطٌ صادق دائماً، ثمّ علامة تعليقٍ تُسقط بقية السطر.',
           'Mallory types into the ID field a text that looks nothing like an ID. It starts with a quotation mark that closes the value too early, so what follows leaves the data and becomes part of the command itself: a condition that is always true, then a comment mark that discards the rest of the line.'),
         dim=['A'], badges=['code'], at={'code': {'f': 0}},
         flows=[{'p': ['M', 'W'], 'c': 'red', 'label': 'HTTP', 'd': 0.25, 'rm': 0.72},
                {'p': ['W', 'D'], 'c': 'red', 'label': 'SQL', 'd': 2.0, 'rm': 0.62}],
         pulses=[{'h': 'W', 't': {'f': 0}, 'c': 'red'}],
         gauge={},
         state=[chip(T('المدخل', 'The input'), T('شيفرة', 'code'), 'bad'),
                chip(T('بنية الاستعلام', 'Query structure'), T('تغيّرت', 'changed'), 'bad')],
         calc=calc(T('ما صار إليه الاستعلام', 'What the query has become'), [
             row(k=T('القيمة', 'The value'), x=T('أُغلقت قبل أوانها', 'closed too early')),
             row(k=T('الشرط', 'The condition'), x=T('صادقٌ دائماً', 'always true')),
             row(k=T('كلمة المرور', 'The password'), x=T('صار شرطها تعليقاً يُهمَل', 'its condition is now an ignored comment'))], '#B91C1C',
             T('لم تتغيّر قيمةٌ في الاستعلام، بل تغيّرت بنيته.', 'No value in the query changed; its structure did.')),
         know=K(['✗', '+✓'], ['✓', '+✗'], ['✗', None]),
         predict=pred(T('تعبر الحزمة حدّ الثقة إلى البوابة. لماذا لم يلاحظ التطبيق شيئاً؟', 'The packet crosses the trust boundary into the portal. Why did the application notice nothing?'),
                      T('لأنّه لصق المدخل دون أن يفحصه أو يفصله', 'Because it pasted the input without checking or separating it'),
                      T('لأنّ الطلب وصل عبر HTTPS', 'Because the request arrived over HTTPS'),
                      T('لأنّ مالوري خمّنت كلمة مرورٍ صحيحة', 'Because Mallory guessed a correct password'),
                      T('كلّ ما يعبر من المتصفّح يملكه المستخدم، فيجب أن يُعامَل على أنّه غير موثوق (القسم 8.1). والاستعلام الذي وصل إلى قاعدة البيانات سليم الصياغة، فنفّذته كما تنفّذ غيره؛ ولم تحتج مالوري إلى كلمة مرور أصلاً.',
                        'Everything that comes from the browser belongs to the user, so it must be treated as untrusted (Section 8.1). The query that reached the database was well formed, so it ran like any other; Mallory never needed a password.'))),
    step(T('كلّ الصفوف', 'Every row'),
         T('تفحص قاعدة البيانات الجدول صفّاً صفّاً، والشرط صادقٌ في كلٍّ منها، فتعيد الصفوف جميعاً. يتوقّع التطبيق صفّاً واحداً، فيأخذ أوّل صفٍّ ويفتح لمالوري حساب صاحبه. لم تكسر تشفيراً ولم تسرق كلمة مرور.',
           'The database checks the table row by row, the condition is true for each one, and it returns them all. The application expects a single row, so it takes the first and opens that person\'s account to Mallory. She broke no encryption and stole no password.'),
         dim=['A'], badges=['full', 'in'], at={'in': {'f': 0}},
         flows=[{'p': ['D', 'W', 'M'], 'c': 'red', 'label': 'all rows', 'd': 1.4, 'rm': 0.42}],
         pulses=[{'h': 'D', 't': 0.1, 'c': 'red'}],
         gauge={'ev': rows_at(.3, 'M', SIZE)},
         state=[chip(T('النتيجة', 'The result'), T('كلّ الصفوف', 'every row'), 'bad'),
                chip(T('السريّة', 'Confidentiality'), T('مكسورة', 'broken'), 'bad')],
         calc=calc(T('ما يحدّد مدى الضرر', 'What decides the extent of the damage'), [
             row(k=T('قراءة', 'Read'), x=T('الجداول التي يصل إليها حساب التطبيق', "every table the application's account can reach")),
             row(k=T('تعديل وحذف', 'Alter, delete'), x=T('إن ملك الحساب ذلك', 'if the account is allowed to')),
             row(k=T('TalkTalk عام 2015', 'TalkTalk, 2015'), x=T('بيانات 156,959 عميلاً', 'data of 156,959 customers'))], '#B91C1C'),
         know=K(['✗', '✓'], ['✓', '✗'], ['✗', '+✓']),
         predict=pred(T('ما الذي يحدّد ما تستطيع مالوري أن تفعله بعد نجاح الحقن؟', 'What determines what Mallory can do once the injection works?'),
                      T('صلاحيات حساب قاعدة البيانات الذي يعمل به التطبيق', 'The privileges of the database account the application uses'),
                      T('صلاحيات الطالب صاحب أوّل صفّ', 'The privileges of the student in the first row'),
                      T('قوّة كلمة مرور أليس', "The strength of Alice's password"),
                      T('ينفّذ الاستعلامَ حسابُ التطبيق لا حساب الطالب، فإن مُنح أكثر من حاجته ورثت مالوري الزيادة كلّها. ومن هنا يأتي الامتياز الأدنى طبقةً مساندة في الخطوة الأخيرة.',
                        'The query runs under the application\'s account, not the student\'s, so if that account was given more than it needs, Mallory inherits all the excess. That is why least privilege appears as a supporting layer in the last step.'))),
    step(T('جدارٌ يعرف الأشكال', 'A firewall that knows shapes'),
         T('تضع الجامعة أمام البوابة جدار حماية تطبيقات الويب (WAF)، فيتعرّف على شكل المحاولة المعروف ويُسقطها. فتعيد مالوري إرسال المضمون نفسه بترميزٍ مختلف، فيمرّ. الجدار يعرف أشكال الهجمات، ولا يعرف أنّ في الشيفرة خللاً.',
           'The university places a web application firewall (WAF) in front of the portal. It recognises the known shape of the attempt and drops it. Mallory sends the same content in a different encoding, and it passes. The firewall knows the shapes of attacks; it does not know that the code has a flaw.'),
         dim=['A'], badges=['waf', 'full', 'in'], at={'in': {'f': 2}},
         flows=[{'p': ['M', 'W'], 'c': 'red', 'label': 'HTTP', 'd': 0.25, 'drop': 0.56, 'rm': False},
                {'p': ['M', 'W'], 'c': 'red', 'label': 'HTTP', 'd': 2.0, 'rm': 0.78},
                {'p': ['W', 'D'], 'c': 'red', 'label': 'SQL', 'd': 3.4, 'rm': 0.62}],
         gauge={'ev': rows_at(4.75, 'M', SIZE)}, period=6.6,
         state=[chip(T('المحاولة الأولى', 'First attempt'), T('أُسقطت', 'dropped'), 'ok'),
                chip(T('الثانية بترميزٍ آخر', 'Second, re-encoded'), T('مرّت', 'passed'), 'bad')],
         calc=calc(T('ما يفيد فيه الجدار', 'What the firewall is good for'), [
             row(k=T('الأشكال المعروفة', 'Known shapes'), x=T('يُسقطها', 'dropped')),
             row(k=T('الترقيع الافتراضي', 'Virtual patching'), x=T('يحجب ثغرةً حتى تُصلَح', 'blocks a flaw until it is fixed')),
             row(k=T('الشيفرة المعيبة', 'The flawed code'), x=T('تبقى كما هي', 'stays as it is'))], '#D97706',
             T('طبقةٌ تشتري الوقت، لا بديل من الإصلاح.', 'A layer that buys time, not a substitute for the fix.')),
         know=K(['✗', '✓'], ['✓', '✗'], ['✗', '✓']),
         predict=pred(T('يقترح زميلٌ أن نمنع الفاصلة العليا في كلّ الحقول ونترك الشيفرة. ما العيب؟', 'A colleague suggests banning the quotation mark in every field and leaving the code alone. What is wrong with that?'),
                      T("يرفض بياناتٍ صحيحة كاسم O'Brien، ويبقى الخلل", "It rejects valid data such as the name O'Brien, and the flaw remains"),
                      T('لا عيب، فهذا هو الدفاع الأوّل', 'Nothing: this is the first line of defence'),
                      T('يُبطئ قاعدة البيانات', 'It slows the database down'),
                      T('تنقية المدخلات طبقةٌ ثانية لا بديل (القسم 8.8): فالمحرف الذي نمنعه هنا جزءٌ من أسماء ناسٍ حقيقيين، والاختلاط بين البيانات والأوامر باقٍ ينتظر شكلاً آخر.',
                        'Input sanitisation is a second layer, not a substitute (Section 8.8): the character banned here is part of real people\'s names, and the mixing of data and commands is still there, waiting for another shape.'))),
    step(T('الاستعلام المعلَّم: البنية أوّلاً', 'The parameterised query: structure first'),
         T('يغيّر المطوّر طريقة البناء: يرسل بنية الاستعلام وحدها، وفي مواضع القيم علامات. تفسّرها قاعدة البيانات وتثبّتها، ثمّ تصلها القيم منفصلة. فتبحث عن طالبٍ معرّفه نصّ مالوري الغريب حرفياً، ولا تجد أحداً.',
           'The developer changes how the query is built: the structure is sent alone, with markers where the values go. The database interprets it and fixes it, and only then receives the values, separately. So it looks for a student whose ID is literally Mallory\'s strange text, and finds no one.'),
         dim=['A'], badges=['data', 'out'], at={'data': {'f': 2}, 'out': {'f': 3}},
         flows=[{'p': ['M', 'W'], 'c': 'red', 'label': 'HTTP', 'd': 0.25, 'rm': 0.78},
                {'p': ['W', 'D'], 'c': 'teal', 'label': '1. SQL', 'd': 1.6, 'rm': 0.4},
                {'p': ['W', 'D'], 'c': 'red', 'label': '2. value', 'd': 3.0, 'rm': False},
                {'p': ['D', 'W', 'M'], 'c': 'green', 'label': '0 rows', 'd': 4.4, 'rm': False}],
         gauge={},
         state=[chip(T('المدخل', 'The input'), T('قيمةٌ مهما كُتب فيه', 'a value, whatever it contains'), 'ok'),
                chip(T('النتيجة', 'The result'), T('لا صفوف', 'no rows'), 'ok')],
         calc=calc(T('رسالتان بدل واحدة', 'Two messages instead of one'), [
             row(k=T('1. البنية', '1. Structure'), v='SELECT *\nFROM students\nWHERE id = :id\nAND pwd_hash = :h', hl=True),
             row(k=T('2. القيم', '2. Values'), x=T('تصل بعد أن ثُبّتت البنية', 'arrive after the structure is fixed'))], '#0F766E'),
         know=K(['✗', '+✗'], ['✓', '+✓'], ['✗', '+✗']),
         predict=pred(T('لماذا لا تستطيع مالوري الالتفاف بترميزٍ آخر كما فعلت مع الجدار؟', 'Why can Mallory not get around this with another encoding, as she did with the firewall?'),
                      T('لأنّ البنية ثُبّتت قبل أن يصل المدخل، أيّاً كان شكله', 'Because the structure was fixed before the input arrived, whatever its shape'),
                      T('لأنّ قاعدة البيانات تتعرّف على ترميزات أكثر', 'Because the database recognises more encodings'),
                      T('لأنّ العلامات تحذف الفواصل العليا من المدخل', 'Because the markers remove quotation marks from the input'),
                      T('لا يبحث هذا الدفاع عن شكلٍ خبيث ولا يحذف شيئاً من المدخل، بل يزيل السبب: لم يعد للبيانات طريقٌ إلى موضع الأوامر. ولهذا تضعه OWASP أوّلاً.',
                        'This defence does not look for a malicious shape or remove anything from the input; it removes the cause, because data no longer has a way into the place of commands. That is why OWASP puts it first.'))),
    step(T('دخولٌ سليم، وطبقاتٌ تسند', 'A sound login, with layers behind it'),
         T('تدخل أليس كما كانت تدخل، ولا تشعر بأنّ شيئاً تغيّر. وخلف الشيفرة السليمة طبقاتٌ تحدّ من أثر خطأٍ قادم: حساب قاعدة بيانات بأدنى امتياز، ورسائل خطأ عامة، ومراقبة تلاحظ المحاولات المتكرّرة.',
           'Alice logs in just as before and notices no change. Behind the sound code stand layers that limit the effect of the next mistake: a database account with least privilege, generic error messages, and monitoring that notices repeated attempts.'),
         dim=['M'], badges=['okA', 'data'], okAt=2,
         flows=[{'p': ['A', 'W'], 'c': 'blue', 'label': 'HTTP', 'd': 0.25, 'rm': 0.72},
                {'p': ['W', 'D'], 'c': 'teal', 'label': 'SQL', 'd': 1.6, 'rm': 0.62},
                {'p': ['D', 'W', 'A'], 'c': 'green', 'label': '1 row', 'd': 3.1, 'rm': False}],
         gauge={'ev': [{'f': 1, 'op': '+', 'who': 'A'}]},
         state=[chip(T('الحقن', 'Injection'), T('زال سببه', 'its cause is gone'), 'ok'),
                chip(T('الطبقات', 'The layers'), T('تحدّ من أثر الخطأ', 'limit the effect of a mistake'), 'ok')],
         calc=calc(T('الدفاع في العمق', 'Defence in depth'), [
             row(k=T('الشيفرة', 'Code'), x=T('استعلامٌ معلَّم: يزيل السبب', 'parameterised query: removes the cause')),
             row(k=T('حساب القاعدة', 'Database account'), x=T('الامتياز الأدنى: يحدّ الضرر', 'least privilege: limits the damage')),
             row(k=T('رسائل الخطأ', 'Error messages'), x=T('عامة: لا تكشف البنية', 'generic: reveal no structure')),
             row(k=T('المراقبة', 'Monitoring'), x=T('تكشف ما تكرّر', 'catches what repeats'))], '#0F766E'),
         know=K(['✗', '✗'], ['✓', '✓'], ['✗', '✗']),
         predict=pred(T('هوجمت صفحات TalkTalk بالحقن في يوليو وسبتمبر 2015 قبل هجوم أكتوبر. أيّ طبقةٍ كانت ستكشف ذلك؟', "TalkTalk's pages were hit by injection in July and September 2015, before the October attack. Which layer would have revealed it?"),
                      T('المراقبة، فلم يكن أحدٌ يراقب تلك الصفحات', 'Monitoring: no one was watching those pages'),
                      T('كلمات مرورٍ أقوى للعملاء', 'Stronger customer passwords'),
                      T('شهادةٌ رقمية أحدث للموقع', 'A newer digital certificate for the site'),
                      T('كانت ثلاث صفحاتٍ موروثة لا تعلم الشركة بوجودها، فلم تُصلَح ولم تُراقَب (دراسة حالة الفصل). ولا تفيد كلمة المرور ولا الشهادة، فالمهاجم يخاطب قاعدة البيانات من خلال التطبيق نفسه.',
                        'They were three legacy pages the company did not know it had, so they were neither fixed nor watched (the chapter\'s case study). Neither passwords nor a certificate would help, because the attacker talks to the database through the application itself.'))),
]
D['steps'][4]['def'] = ['W']
D['steps'][5]['def'] = ['W', 'D']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('بوابة الطلبة والمعرّف w1234567 وجدول students وبنية الاستعلام من مثال القسم 8.2، وصيغته المعلَّمة من القسم 8.8. وللجدول في المشهد خمسة صفوف للتوضيح.',
          'The student portal, the ID w1234567, the students table and the query structure come from the example in Section 8.2, and its parameterised form from Section 8.8. The table has five rows here for illustration.'),
        T('يصف المشهد ما تفعله الحمولة ببنية الاستعلام ولا يكتبها؛ وهي مشروحةٌ في القسم 8.2، ويُجرَّب الهجوم في المختبر المعزول وحده (النشاط 8.2).',
          'The scene describes what the payload does to the query structure without writing it out; it is explained in Section 8.2, and the attack is tried only in the isolated lab (Activity 8.2).'),
        T('يعرض المشهد صورةً واحدة من الحقن، هي التحصيل الحاصل مع تعليق نهاية السطر. وللحقن صورٌ وقنواتٌ أخرى في القسم 8.2، والدفاع الأوّل فيها واحد.',
          'The scene shows one form of injection, the tautology with an end-of-line comment. Section 8.2 covers other forms and channels, and the first defence against them is the same.'),
        T('تغطّي العلامات مواضع القيم، لا أسماء الجداول والأعمدة؛ فإن احتاج التطبيق إلى اختيار اسمٍ منها بحسب المدخل، اختاره من قائمة سماح ثابتة.',
          'Markers cover the places of values, not the names of tables and columns; if an application has to choose such a name from input, it should pick it from a fixed allow list.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('تقابل الخطوات الثلاث الأولى الشكل 8.2 والقسم 8.2، وتقابل البقية القسم 8.8: جدار التطبيقات ومفارقته «درعٌ يُغري بترك العلاج»، والاستعلام المعلَّم، وصفّ حقن SQL في جدول الدفاعات.',
          'The first three steps correspond to Figure 8.2 and Section 8.2; the rest correspond to Section 8.8: the web application firewall and its paradox of a shield that tempts you to skip the cure, the parameterised query, and the SQL injection row of the defences table.'),
        T('وأرقام TalkTalk وتواريخها من دراسة حالة الفصل.', 'The TalkTalk figures and dates come from the chapter\'s case study.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('في مشاهد الفصل 6 صدّق بروتوكولٌ ما لا ينبغي تصديقه، وهنا يصدّق التطبيق مدخلَ مستخدمه. والعلاج في الحالين ألّا يُعامَل ما يعبر حدّ الثقة معاملة الداخل.',
          'In the Chapter 6 scenes a protocol believed what it should not have; here an application believes its user\'s input. The remedy in both is not to treat what crosses the trust boundary as if it came from inside.'),
        T('وحقن السكربتات وحقن الأوامر وجهان آخران للمشكلة نفسها: بياناتٌ تصل إلى مفسّرٍ فيقرؤها أوامر.',
          'Cross-site scripting and command injection are two other faces of the same problem: data reaching an interpreter that reads it as commands.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: حقن SQL، والتحصيل الحاصل، والاستعلام المعلَّم، وجدار حماية تطبيقات الويب (WAF)، والامتياز الأدنى.',
          'In the glossary: حقن SQL (SQL injection), التحصيل الحاصل (tautology), الاستعلام المعلَّم (parameterised query), جدار حماية تطبيقات الويب (web application firewall) and الامتياز الأدنى (least privilege).'),
        T('حدّ الثقة (Trust Boundary) والترقيع الافتراضي (Virtual Patching) وتنقية المدخلات (Input Sanitisation) بصيغها في نصّ الفصل 8.',
          'حدّ الثقة (trust boundary), الترقيع الافتراضي (virtual patching) and تنقية المدخلات (input sanitisation) follow the wording of Chapter 8.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
# لا حمولة جاهزة في أيّ نصّ، ولا أسماء أدوات
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)sqlmap|burp|dvwa', r"(?i)'\s*or\b", r"1'?\s*=\s*'?1", r'--', r'(?i)\bunion\b|\bdrop\b\s+table|\bsleep\s*\('])
for i, st in enumerate(D['steps']):
    ev = st['gauge'].get('ev', []); n = len(ev); full = n == SIZE
    assert ('full' in st['badges']) == full, i
    sees = st['know']['rows'][2]['c']                      # من يرى صفوف غيره = من عادت له الصفوف كلّها
    assert (str(sees[1] or '').lstrip('+') == '✓') == full, i
    assert sees[0] == '✗' and st['know']['rows'][0]['c'][0] == '✗', i
    if n == 1: assert ev[0]['who'] == 'A' and st.get('okAt') is not None, i
common.write_page(HERE, 'حقن SQL — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'حقن SQL · الشكل 8.2', 'SQL injection · Fig. 8.2')])
print('مشهد حقن SQL: %d خطوات، والبنية والنتائج سليمة، ولا حمولة في النصوص. كُتبت الملفّات في %s' % (len(D['steps']), HERE))
