#!/usr/bin/env python3
"""سكربت بناء مشهد حقن السكربتات عبر المواقع XSS (الشكل 8.3، القسمان 8.2 و8.8 من «أساسيات أمن المعلومات»).

المثال مثال الكتاب: تعليقٌ على منتدى المقرّر. ولا يكتب المشهد سكربتاً، بل يصف ما يفعله؛ ويرفض هذا الملفّ أيّ نصٍّ فيه
شيفرةٌ جاهزة. ويتحقّق من أنّ الجلسة لا تُسرق إلا حيث نُفِّذ السكربت، ومن مطابقة الشارات للجدول.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, krow, notes

D = {
    'id': 'xss_ch8', 'type': 'scene', 'hub': 'C', 'tint': True,
    'pos': {'C': [200, 190], 'A': [280, 150], 'W': [120, 150], 'D': [46, 187], 'B': [120, 230], 'M': [280, 230]},
    'hosts': {
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB'},
        'B': {'name': 'بوب', 'name_en': 'Bob', 'kind': 'token', 'char': 'bob', 'color': '#059669'},
        'W': {'name': 'منتدى المقرّر', 'name_en': 'Course forum', 'kind': 'server', 'color': '#475569', 'print': ['FORUM', 9.5, 34]},
        'D': {'name': 'التعليقات', 'name_en': 'Comments', 'kind': 'db', 'via': 'W', 'color': '#475569'},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C'},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud'},
    },
    'plates': [{'id': 't-A', 'h': 'A', 'cx': 286, 'cy': 76, 'tx': 281, 'dir': 'down'},
               {'id': 't-W', 'h': 'W', 'cx': 124, 'cy': 86, 'tx': 121, 'dir': 'down'},
               {'id': 't-D', 'h': 'D', 'cx': 46, 'cy': 222, 'tx': 46, 'dir': 'up'},
               {'id': 't-B', 'h': 'B', 'cx': 120, 'cy': 264, 'tx': 120, 'dir': 'up'},
               {'id': 't-M', 'h': 'M', 'cx': 284, 'cy': 264, 'tx': 281, 'dir': 'up'}],
    'pills': {
        'run': {'at': [349, 120], 't': 'نُفِّذ السكربت', 't_en': 'script ran', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'text': {'at': [349, 120], 't': 'نصٌّ يُعرض', 't_en': 'just text', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
        'block': {'at': [349, 120], 't': 'مُنع السكربت', 't_en': 'blocked', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
        'sess': {'at': [351, 208], 't': 'معها الجلسة', 't_en': 'has session', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'once': {'at': [204, 238], 't': 'لمن نقر', 't_en': 'one click', 'ltr': False, 'ico': 'eye', 'tone': 'amber'},
    },
}
tx(D, 'title', T('حقن السكربتات عبر المواقع (XSS)', 'Cross-site scripting (XSS)'))
tx(D, 'lead', T('تعليقٌ في منتدى المقرّر يحمل سكربتاً، فيعمل في متصفّح كلّ من يفتح الصفحة. كيف يُستعمل موقعٌ موثوق لمهاجمة زوّاره، وما الذي يعيد السكربت نصّاً لا يفعل شيئاً.',
                'A comment on the course forum carries a script that runs in the browser of everyone who opens the page. How a trusted site is used to attack its own visitors, and what turns the script back into text that does nothing.'))


def state_of(ran, stolen):
    """ran وstolen: ما وقع لأليس وبوب؛ والصفّ الأخير لمالوري"""
    mark = lambda who, cur: ('+' if who in cur[1] else '') + ('✓' if who in cur[0] else '✗')
    k = {'cols': ['A', 'B', 'M'], 'rows': [
        krow(T('نُفِّذ السكربت في متصفّحه', 'the script ran in their browser'), [mark('A', ran), mark('B', ran), None]),
        krow(T('سُرقت جلسته', 'their session was stolen'), [mark('A', stolen), mark('B', stolen), None]),
        krow(T('يدخل باسم أليس', 'can act as Alice'), ['✓', '✗', mark('A', stolen)])]}
    tx(k, 'h', T('أثر السكربت على كلّ طرف', 'What the script did to each'))
    return tx(k, 'foot', T('«—» لا ينطبق.', '“—” does not apply.'))


D['steps'] = [
    step(T('تعليقٌ يحمل سكربتاً', 'A comment that carries a script'),
         T('ينشر الطلبة تعليقاتهم في منتدى المقرّر، وتنشر مالوري تعليقاً فيه سكربت. يحفظه الخادم في قاعدة بياناته كما يحفظ غيره، ولم يقع بعد أيّ ضرر: السكربت نصٌّ ساكن ينتظر من يفتح الصفحة.',
           'Students post their comments on the course forum, and Mallory posts one that contains a script. The server stores it in its database like any other. No harm has been done yet: the script is inert text waiting for someone to open the page.'),
         dim=['A', 'B'], badges=[],
         flows=[{'p': ['M', 'C', 'W', 'D'], 'c': 'red', 'label': 'comment', 'd': 0.25, 'rm': 0.34}],
         state=[chip(T('التعليق', 'The comment'), T('محفوظ', 'stored'), 'warn'),
                chip(T('الخادم', 'The server'), T('لم يُخترق', 'not broken into'), 'neu')],
         calc=calc(T('ما وصل إلى الخادم', 'What reached the server'), [
             row(k=T('الظاهر', 'On the face of it'), x=T('تعليقٌ كغيره', 'a comment like any other')),
             row(k=T('المضمون', 'Inside'), x=T('نصٌّ يقرؤه المتصفّح أمراً', 'text that a browser reads as a command')),
             row(k=T('الفحص', 'Check'), x=T('لا شيء، فحُفظ كما هو', 'none, so it was stored as it is'))], '#B91C1C'),
         know=state_of(('', ''), ('', '')),
         predict=pred(T('من هدف مالوري في هذا الهجوم؟', "Who is Mallory's target in this attack?"),
                      T('زوّار المنتدى، والخادم وسيلتها إليهم', 'The visitors to the forum; the server is her way to them'),
                      T('قاعدة البيانات، لتقرأ جداولها', 'The database, to read its tables'),
                      T('الخادم، لتوقفه عن العمل', 'The server, to bring it down'),
                      T('هذا فرقه عن حقن SQL: هناك يصل المدخل إلى مفسّر قاعدة البيانات فيُهاجَم الخادم، وهنا يصل إلى متصفّح الزائر. والأصل واحد: بياناتٌ تُعامَل شيفرة.',
                        'This is how it differs from SQL injection: there the input reaches the database interpreter and the server is attacked; here it reaches the visitor\'s browser. The root is the same: data treated as code.'))),
    step(T('كلّ من يفتح الصفحة', 'Everyone who opens the page'),
         T('تفتح أليس صفحة النقاش، ويفتحها بوب بعدها. يجلب الخادم التعليقات ويكتبها في الصفحة كما هي، فيصل السكربت إلى المتصفّحين من موقعٍ يثقان به، فينفّذانه كأنّه جزءٌ من المنتدى. لم ينقر أحدٌ رابطاً غريباً، ولم يخطئ أحد.',
           'Alice opens the discussion page, and Bob opens it after her. The server fetches the comments and writes them into the page as they are, so the script reaches both browsers from a site they trust, and they run it as if it were part of the forum. No one clicked a strange link, and no one made a mistake.'),
         dim=['M'], badges=['run'], at={'run': {'f': 1}},
         flows=[{'p': ['A', 'C', 'W'], 'c': 'blue', 'label': 'GET', 'd': 0.25, 'rm': False},
                {'p': ['D', 'W', 'C', 'A'], 'c': 'red', 'label': 'page', 'd': 2.5, 'rm': 0.66},
                {'p': ['W', 'C', 'B'], 'c': 'red', 'label': 'page', 'd': 5.4, 'rm': False}],
         state=[chip(T('السكربت', 'The script'), T('يعمل عند كلّ زائر', 'runs for every visitor'), 'bad'),
                chip(T('الزوّار', 'The visitors'), T('لم يخطئوا', 'did nothing wrong'), 'neu')],
         calc=calc(T('ما يستطيعه السكربت', 'What the script can do'), [
             row(k=T('يقرأ', 'Read'), x=T('صفحات المنتدى كما يراها الزائر', 'forum pages as the visitor sees them')),
             row(k=T('يرسل', 'Send'), x=T('طلباتٍ باسمه', 'requests in their name')),
             row(k=T('يرسم', 'Draw'), x=T('نموذج دخولٍ مزيّفاً فوق الصفحة', 'a fake login form over the page'))], '#B91C1C'),
         know=state_of(('AB', 'AB'), ('', '')),
         predict=pred(T('تمنع سياسة المصدر الواحد موقعاً من قراءة بيانات موقعٍ آخر. فلماذا لم توقف هذا السكربت؟', 'The same-origin policy stops one site from reading another site\'s data. Why did it not stop this script?'),
                      T('لأنّه جاء من المنتدى نفسه، فله ما للمنتدى', 'Because it came from the forum itself, so it has whatever the forum has'),
                      T('لأنّ أليس عطّلت السياسة في متصفّحها', 'Because Alice turned the policy off in her browser'),
                      T('لأنّ الاتصال غير مشفّر', 'Because the connection is not encrypted'),
                      T('يحكم المتصفّح بالمصدر الذي جاءت منه الصفحة، لا بمن كتب كلّ سطرٍ فيها. وهذا معنى أنّ الهجوم يلتفّ على السياسة (القسم 8.2): لم يكسر الجدار، بل دخل من داخله.',
                        'The browser judges by the origin the page came from, not by who wrote each line of it. That is what it means to say the attack gets around the policy (Section 8.2): it did not break the wall, it started inside it.'))),
    step(T('الجلسة تخرج إلى مالوري', 'The session goes out to Mallory'),
         T('يقرأ السكربت ملفّ الجلسة من متصفّح أليس ويرسله إلى مالوري، ويفعل المثل عند بوب. تضع مالوري معرّف أليس في متصفّحها وتفتح المنتدى، فيراها الخادم أليس. لم تعرف كلمة مرورها، ولم تحتج إليها.',
           'The script reads the session cookie in Alice\'s browser and sends it to Mallory, and does the same with Bob. Mallory puts Alice\'s identifier into her own browser and opens the forum, and the server sees Alice. She never learned the password, and never needed it.'),
         hide=['D'], badges=['run', 'sess'], at={'sess': {'f': 0}},
         flows=[{'p': ['A', 'C', 'M'], 'c': 'red', 'label': 'session', 'd': 0.25, 'rm': 0.5},
                {'p': ['B', 'C', 'M'], 'c': 'red', 'label': 'session', 'd': 1.6, 'rm': False},
                {'p': ['M', 'C', 'W'], 'c': 'red', 'label': 'session', 'd': 4.1, 'rm': 0.85}],
         state=[chip(T('جلسة أليس', "Alice's session"), T('عند مالوري', 'with Mallory'), 'bad'),
                chip(T('كلمة المرور', 'The password'), T('لم تُسرق', 'was not stolen'), 'neu')],
         calc=calc(T('الخطر بقدر الضحية', 'The danger depends on the victim'), [
             row(k=T('طالب', 'A student'), x=T('حسابه في المنتدى', 'their forum account')),
             row(k=T('مدير المنتدى', 'The forum admin'), x=T('المنتدى كلّه', 'the whole forum')),
             row(k=T('MySpace عام 2005', 'MySpace, 2005'), x=T('سكربتٌ ينسخ نفسه، فكسب صاحبه أكثر من مليون «صديق» في أقلّ من يوم', 'a script that copied itself and won its author over a million “friends” in under a day'))], '#B91C1C'),
         know=state_of(('AB', ''), ('AB', 'AB')),
         predict=pred(T('شكّت أليس فغيّرت كلمة مرورها. هل تخرج مالوري من حسابها؟', 'Alice grows suspicious and changes her password. Does that throw Mallory out of her account?'),
                      T('ليس بالضرورة، إلا إن أبطل الخادم الجلسات المفتوحة', 'Not necessarily, unless the server ends the open sessions'),
                      T('نعم، فالجلسة مشتقّة من كلمة المرور', 'Yes: the session is derived from the password'),
                      T('نعم، فالسكربت يتوقّف حينئذٍ', 'Yes: the script stops at that point'),
                      T('معرّف الجلسة بديلٌ من كلمة المرور بعد الدخول، ومن يحمله هو صاحب الحساب عند الخادم حتى يبطله. وكذلك مفتاح المرور: يحمي الدخول ولا يحمي جلسةً سُرقت بعده.',
                        'After login the session identifier stands in for the password, and to the server whoever carries it is the account holder until it is ended. The same goes for a passkey: it protects the login, not a session stolen afterwards.'))),
    step(T('المنعكس: رابطٌ يعود سكربتاً', 'Reflected: a link that comes back as a script'),
         T('في الصورة المنعكسة لا يُحفظ شيءٌ في الموقع. ترسل مالوري إلى أليس رابط بحثٍ في المنتدى، وفي الرابط السكربت. تنقره أليس، فيكتب الخادم كلمة البحث في صفحة «لا نتائج» كما هي، فيعود السكربت إلى متصفّحها ويعمل مرّةً واحدة.',
           'In the reflected form nothing is stored on the site. Mallory sends Alice a search link to the forum with the script inside the link. Alice clicks it, the server writes the search term into the "no results" page as it is, and the script comes back to her browser and runs once.'),
         hide=['D'], dim=['B'], badges=['run', 'once'], at={'run': {'f': 2}},
         flows=[{'p': ['M', 'C', 'A'], 'c': 'red', 'label': 'link', 'd': 0.25, 'rm': False},
                {'p': ['A', 'C', 'W'], 'c': 'red', 'label': 'search', 'd': 2.6, 'rm': 0.85},
                {'p': ['W', 'C', 'A'], 'c': 'red', 'label': 'page', 'd': 4.95, 'rm': 0.5}],
         state=[chip(T('الموقع', 'The site'), T('لم يُحفظ فيه شيء', 'stores nothing'), 'neu'),
                chip(T('الضحية', 'The victim'), T('من نقر الرابط وحده', 'only whoever clicked'), 'warn')],
         calc=calc(T('أين يقيم السكربت؟', 'Where does the script live?'), [
             row(k=T('المخزَّن', 'Stored'), x=T('في قاعدة بيانات الموقع', "in the site's database")),
             row(k=T('المنعكس', 'Reflected'), x=T('في رابطٍ يعكسه الخادم', 'in a link the server reflects')),
             row(k=T('القائم على DOM', 'DOM-based'), x=T('في المتصفّح، ولا يمرّ بالخادم', 'in the browser, never passing through the server'))], '#D97706'),
         know=state_of(('A', 'A'), ('', '')),
         predict=pred(T('يعدّ الكتاب الصورة المخزَّنة أخطر من المنعكسة. لماذا؟', 'The book rates the stored form as more dangerous than the reflected one. Why?'),
                      T('لأنّها تصيب كلّ زائر دون أن تخدع كلّ واحدٍ على حدة', 'Because it hits every visitor without having to trick each one'),
                      T('لأنّ سكربتها يملك صلاحياتٍ أعلى في المتصفّح', 'Because its script has higher privileges in the browser'),
                      T('لأنّ ترميز المخرجات لا يصدّها', 'Because output encoding does not stop it'),
                      T('الصلاحيات واحدة في الصور الثلاث: ما يستطيعه الزائر في الموقع. والفرق في الوصول: رابطٌ لا بدّ أن يُنقر، أو صفحةٌ تُفتح كلّ يوم. والعلاج الأوّل فيها واحد.',
                        'The privileges are the same in all three forms: whatever the visitor can do on the site. The difference is reach: a link that has to be clicked, or a page opened every day. The first remedy is the same for all.'))),
    step(T('ترميز المخرجات: يُعرض ولا يُنفَّذ', 'Output encoding: shown, not run'),
         T('يصلح المطوّر السطر الذي يكتب التعليق في الصفحة: تُحوَّل المحارف الخاصة إلى كيانات نصية قبل كتابتها. ما زال تعليق مالوري في قاعدة البيانات، لكنّه يصل إلى المتصفّح نصّاً يُقرأ. ترى أليس تعليقاً غريب الشكل، ولا يحدث شيء.',
           'The developer fixes the line that writes the comment into the page: special characters are turned into text entities before being written. Mallory\'s comment is still in the database, but it reaches the browser as text to be read. Alice sees an odd-looking comment, and nothing happens.'),
         dim=['M'], badges=['text'], at={'text': {'f': 0}},
         flows=[{'p': ['D', 'W', 'C', 'A'], 'c': 'teal', 'label': 'page', 'd': 0.25, 'rm': 0.66},
                {'p': ['W', 'C', 'B'], 'c': 'teal', 'label': 'page', 'd': 3.2, 'rm': False}],
         pulses=[{'h': 'W', 't': 1.1, 'c': 'teal'}],
         state=[chip(T('السكربت', 'The script'), T('صار نصّاً', 'is now text'), 'ok'),
                chip(T('التعليق', 'The comment'), T('محفوظٌ ولا يضرّ', 'still stored, harmless'), 'ok')],
         calc=calc(T('ترميزٌ بحسب السياق', 'Encoding depends on context'), [
             row(k=T('بين الوسوم', 'Between tags'), x=T('المحارف الخاصة كيانات نصية', 'special characters become entities')),
             row(k=T('داخل سمة', 'Inside an attribute'), x=T('ترميزٌ آخر', 'a different encoding')),
             row(k=T('داخل سكربت', 'Inside a script'), x=T('ترميزٌ ثالث', 'a third one'))], '#0F766E',
             T('أطر التطوير الحديثة ترمّز المخرجات افتراضياً.', 'Modern frameworks encode output by default.')),
         know=state_of(('', 'AB'), ('', '')),
         predict=pred(T('لماذا لا يكتفي المنتدى بحذف المحارف الخاصة حين يُنشر التعليق؟', 'Why does the forum not simply strip special characters when a comment is posted?'),
                      T('لأنّها قد تكون من كلام الطالب، كتعليقٍ في مقرّر برمجة', 'Because they may be what the student meant, as in a comment on a programming course'),
                      T('لأنّ الحذف يبطئ الخادم', 'Because stripping slows the server down'),
                      T('لأنّ الخادم لا يرى التعليق قبل نشره', 'Because the server cannot see the comment before it is posted'),
                      T('الخطر ليس في المحرف بل في كتابته حيث يُقرأ أمراً. فمن يحذف عند الإدخال يشوّه كلاماً مشروعاً، ولا يعرف في أيّ سياقٍ سيُكتب لاحقاً. والترميز عند الكتابة يحفظ الكلام ويُبطل الأمر.',
                        'The danger is not the character but writing it where it is read as a command. Stripping at input mangles legitimate text and cannot know in which context it will be written later. Encoding at output keeps the text and disarms the command.'))),
    step(T('حين يُنسى سطر', 'When one line is forgotten'),
         T('نسي المطوّر ترميز حقلٍ في صفحةٍ أخرى، فمرّ السكربت. هنا تعمل الطبقات المساندة: سياسة أمن المحتوى (CSP) تقول للمتصفّح من أين يقبل السكربتات وإلى أين يرسل، فيرفض تنفيذه. والخاصية HttpOnly تمنع سكربتات الصفحة من قراءة ملفّ الجلسة أصلاً.',
           'The developer forgot to encode a field on another page, and the script got through. This is where the supporting layers work: the Content Security Policy (CSP) tells the browser where scripts may come from and where data may go, so it refuses to run it. And the HttpOnly attribute keeps the page\'s scripts from reading the session cookie at all.'),
         hide=['D'], dim=['B'], badges=['block'], at={'block': {'f': 0}},
         flows=[{'p': ['W', 'C', 'A'], 'c': 'red', 'label': 'page', 'd': 0.25, 'rm': 0.5},
                {'p': ['A', 'C'], 'c': 'red', 'label': 'session', 'd': 2.7, 'drop': 0.61, 'rm': False}],
         state=[chip(T('الترميز', 'Encoding'), T('نُسي في موضع', 'missed in one place'), 'warn'),
                chip(T('الجلسة', 'The session'), T('لم تخرج', 'did not get out'), 'ok')],
         calc=calc(T('ما تفعله كلّ طبقة', 'What each layer does'), [
             row(k=T('الترميز', 'Encoding'), x=T('يزيل السبب', 'removes the cause')),
             row(k=T('CSP', 'CSP'), x=T('يمنع التنفيذ أو الإرسال', 'stops it running or sending')),
             row(k=T('HttpOnly', 'HttpOnly'), x=T('يخفي ملفّ الجلسة عن السكربت', 'hides the cookie from scripts'))], '#0F766E',
             T('كان تقييد المصادر والوجهات يقطع هجوم British Airways عام 2018.', 'Restricting sources and destinations would have cut off the 2018 British Airways attack.')),
         know=state_of(('', ''), ('', '')),
         predict=pred(T('ضُبطت HttpOnly وحدها، بلا ترميز ولا CSP. هل زال خطر الحقن؟', 'Only HttpOnly is set, with no encoding and no CSP. Is the danger of injection gone?'),
                      T('لا، فالسكربت ما زال يرسل طلباتٍ باسم أليس من متصفّحها', "No: the script can still send requests as Alice from her own browser"),
                      T('نعم، فالجلسة لا تُقرأ', 'Yes: the session cannot be read'),
                      T('نعم، فالسكربت لا يعمل بدون الجلسة', 'Yes: the script does not work without the session'),
                      T('تحمي HttpOnly ملفّ الجلسة من القراءة لا من الاستعمال: فالمتصفّح يرفقه بكلّ طلب إلى المنتدى، ومنها طلبات السكربت. فهي تقلّل الضرر، ويبقى الترميز هو العلاج.',
                        'HttpOnly protects the cookie from being read, not from being used: the browser attaches it to every request to the forum, including the script\'s. It reduces the damage; encoding remains the cure.'))),
]
D['steps'][4]['def'] = ['W']
D['steps'][5]['def'] = ['W']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('منتدى المقرّر وصفحة البحث «لا نتائج» من أمثلة القسم 8.2. ورقم MySpace من مربّع «من الواقع» في القسم نفسه، وفيه أنّ عدد أصدقاء صاحب السكربت تجاوز المليون في أقلّ من يوم.',
          'The course forum and the "no results" search page come from the examples in Section 8.2. The MySpace figure comes from the same section, which says the script\'s author gained over a million friends in under a day.'),
        T('لا يكتب المشهد سكربتاً ولا محارف حقن، بل يصف ما يفعله؛ ويُجرَّب الهجوم في المختبر المعزول وحده (النشاط 8.2).',
          'The scene writes out no script and no injection characters; it describes what they do. The attack is tried only in the isolated lab (Activity 8.2).'),
        T('الصورة الثالثة، القائمة على DOM، لا تمرّ بالخادم، ولذلك ذُكرت في بطاقة الخطوة الرابعة ولم تُرسم.',
          'The third form, DOM-based, never passes through the server, so it appears in the card of step 4 and is not drawn.'),
        T('في الخطوة الأخيرة تكفي إحدى الطبقتين لمنع سرقة الجلسة؛ وتعمل CSP حين تُضبط ضبطاً صارماً يمنع السكربتات المكتوبة داخل الصفحة.',
          'In the last step either layer is enough to stop the session being stolen; CSP works when it is set strictly enough to refuse scripts written inside the page.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('يقابل المشهد الشكل 8.3 وفقرات XSS في القسم 8.2، وترميز المخرجات وسياسة أمن المحتوى وخصائص ملفّ الجلسة في القسم 8.8، وصفّ XSS في جدول الدفاعات.',
          'The scene corresponds to Figure 8.3 and the XSS passages of Section 8.2, to output encoding, the Content Security Policy and the session cookie attributes in Section 8.8, and to the XSS row of the defences table.'),
        T('ويقابل الجزء الثاني من النشاط 8.2، والنشاط 8.5.', 'It also matches the second part of Activity 8.2, and Activity 8.5.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('مشهد حقن SQL ومشهد XSS وجهان لخطأٍ واحد: بياناتٌ تصل إلى مفسّرٍ فيقرؤها أوامر. وعلاجهما الأوّل واحدٌ في المعنى: فصل البيانات عن الأوامر، بالاستعلام المعلَّم هناك وبالترميز هنا.',
          'The SQL injection scene and this one are two faces of one mistake: data reaching an interpreter that reads it as commands. Their first remedy is the same in spirit, separating data from commands: with a parameterised query there, with encoding here.'),
        T('وتكمل الخطوة الثالثة ما ختم به مشهد مفاتيح المرور: من سرق الجلسة تجاوز المفتاح كلّه.',
          'Step 3 picks up where the passkeys scene ended: whoever steals the session bypasses the key altogether.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: حقن السكربتات عبر المواقع (XSS) وأنواعه المخزَّن والمنعكس والقائم على DOM، وترميز المخرجات، وسياسة أمن المحتوى (CSP)، وسياسة المصدر الواحد، واختطاف الجلسة، وتنقية المدخلات.',
          'In the glossary: حقن السكربتات عبر المواقع (cross-site scripting, XSS) and its stored, reflected and DOM-based types, ترميز المخرجات (output encoding), سياسة أمن المحتوى (Content Security Policy, CSP), سياسة المصدر الواحد (same-origin policy), اختطاف الجلسة (session hijacking) and تنقية المدخلات (input sanitisation).'),
        T('ملفّ الجلسة (Session Cookie) ومعرّف الجلسة (Session ID) بصيغتيهما في نصّ الفصل 8.', 'ملفّ الجلسة (session cookie) and معرّف الجلسة (session ID) follow the wording of Chapter 8.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)<\s*/?\s*script', r'(?i)document\.|onerror|onload|alert\s*\(|javascript:', r'(?i)beef|xsser|burp'])
clean = lambda v: str(v or '').lstrip('+')
for i, st in enumerate(D['steps']):
    ran, stolen, acts = (r['c'] for r in st['know']['rows'])
    for c in (0, 1): assert not (clean(stolen[c]) == '✓' and clean(ran[c]) != '✓'), (i, 'جلسةٌ سُرقت بلا سكربت')
    assert ('run' in st['badges']) == (clean(ran[0]) == '✓'), i
    assert ('sess' in st['badges']) == (clean(acts[2]) == '✓'), i
common.write_page(HERE, 'حقن السكربتات XSS — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'حقن السكربتات · الشكل 8.3', 'XSS · Fig. 8.3')])
print('مشهد XSS: %d خطوات، والبنية والجدول سليمان، ولا شيفرة في النصوص. كُتبت الملفّات في %s' % (len(D['steps']), HERE))
