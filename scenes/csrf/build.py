#!/usr/bin/env python3
"""سكربت بناء مشهد تزوير الطلبات عبر المواقع CSRF (الشكل 8.4، القسمان 8.2 و8.8 من «أساسيات أمن المعلومات»).

المثال مثال الكتاب: بوابة مصرف وصفحةٌ يملكها المهاجم في تبويبٍ آخر. ويتحقّق السكربت من أنّ ملفّ الجلسة لا يصل إلى
مالوري في أيّ خطوة، ومن أنّ التحويل لا يُنفَّذ إلا حيث يحمل الطلب ما يشترطه المصرف في تلك الخطوة.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common
from common import T, tx, step, pred, chip, row, calc, krow, notes

D = {
    'id': 'csrf_ch8', 'type': 'scene', 'hub': 'C', 'tint': True,
    'pos': {'C': [200, 190], 'A': [280, 150], 'V': [120, 150], 'F': [120, 230], 'M': [280, 230]},
    'hosts': {
        'A': {'name': 'متصفّح أليس', 'name_en': "Alice's browser", 'kind': 'token', 'char': 'alice', 'color': '#2563EB'},
        'V': {'name': 'المصرف', 'name_en': 'The bank', 'kind': 'server', 'color': '#059669', 'print': ['BANK', 9.5, 30]},
        'F': {'name': 'صفحة مالوري', 'name_en': "Mallory's page", 'kind': 'server', 'color': '#B91C1C', 'print': ['PAGE', 9.5, 30]},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C'},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud'},
    },
    'plates': [{'id': 't-A', 'h': 'A', 'cx': 286, 'cy': 76, 'tx': 281, 'dir': 'down'},
               {'id': 't-V', 'h': 'V', 'cx': 124, 'cy': 86, 'tx': 121, 'dir': 'down'},
               {'id': 't-F', 'h': 'F', 'cx': 112, 'cy': 268, 'tx': 119, 'dir': 'up'},
               {'id': 't-M', 'h': 'M', 'cx': 284, 'cy': 264, 'tx': 281, 'dir': 'up'}],
    'badgePos': {'okA': [226, 116]},
    'pills': {
        'open': {'at': [349, 120], 't': 'جلسةٌ مفتوحة', 't_en': 'logged in', 'ltr': False, 'ico': 'key', 'tone': 'amber'},
        'done': {'at': [42, 134], 't': 'نُفِّذ', 't_en': 'executed', 'ltr': False, 'ico': 'x', 'tone': 'red'},
        'ref': {'at': [42, 134], 't': 'رُفض', 't_en': 'refused', 'ltr': False, 'ico': 'ok', 'tone': 'teal'},
        'token': {'at': [349, 120], 't': 'معها الرمز', 't_en': 'has token', 'ltr': False, 'ico': 'key', 'tone': 'teal'},
    },
}
tx(D, 'title', T('تزوير الطلبات عبر المواقع (CSRF)', 'Cross-site request forgery (CSRF)'))
tx(D, 'lead', T('جلسةٌ مفتوحة في المصرف، وصفحةٌ غريبة في تبويبٍ آخر. كيف يُنفَّذ تحويلٌ لم تطلبه أليس دون أن تُسرق جلستها، وكيف يعرف المصرف أنّ الطلب خرج من صفحاته هو.',
                "A session open at the bank and a strange page in another tab. How a transfer Alice never asked for is carried out without her session being stolen, and how the bank can tell that a request came from its own pages."))


def who(goes, token=False, new=()):
    """goes: هل تُنفَّذ تحويلاتٌ تطلقها مالوري"""
    m = lambda k, v: ('+' if k in new else '') + ('✓' if v else '✗')
    rows = [krow(T('معه ملفّ الجلسة', 'holds the session cookie'), ['✓', '✗']),
            krow(T('يقرأ ردّ المصرف', "can read the bank's reply"), ['✓', '✗'])]
    if token: rows.append(krow(T('يعرف الرمز المضاد للتزوير', 'knows the anti-forgery token'), ['+✓', '+✗']))
    rows.append(krow(T('يُنفَّذ ما يطلبه', 'gets requests carried out'), ['✓', m('goes', goes)]))
    k = {'cols': ['A', 'M'], 'rows': rows}
    tx(k, 'h', T('ماذا يملك كلّ طرف', 'What each side has'))
    return tx(k, 'foot', T('لا يصل ملفّ الجلسة إلى مالوري في أيّ خطوة.', 'The session cookie never reaches Mallory in any step.'))


D['steps'] = [
    step(T('جلسةٌ يحفظها المتصفّح', 'A session kept by the browser'),
         T('تسجّل أليس دخولها في بوابة المصرف، فيعطيها الخادم ملفّ جلسة يحفظه المتصفّح. ومن الآن يرفقه المتصفّح بكلّ طلبٍ إلى المصرف من تلقاء نفسه، فلا تكتب كلمة مرورها في كلّ صفحة.',
           'Alice logs in to the bank\'s portal, and the server gives her a session cookie that the browser keeps. From now on the browser attaches it to every request to the bank on its own, so she does not type her password on every page.'),
         hide=['F', 'M'], badges=['open'], at={'open': {'f': 1}},
         flows=[{'p': ['A', 'C', 'V'], 'c': 'blue', 'label': 'login', 'd': 0.25, 'rm': 0.85},
                {'p': ['V', 'C', 'A'], 'c': 'green', 'label': 'session', 'd': 2.6, 'lk': True, 'rm': 0.5}],
         state=[chip(T('الجلسة', 'The session'), T('مفتوحة', 'open'), 'ok'),
                chip(T('الإرفاق', 'Attaching it'), T('يفعله المتصفّح آلياً', 'done by the browser'), 'warn')],
         calc=calc(T('كيف يعرف المصرف أليس؟', 'How does the bank know Alice?'), [
             row(k=T('الدخول', 'Login'), x=T('بكلمة المرور، مرّةً واحدة', 'with the password, once')),
             row(k=T('كلّ طلبٍ بعده', 'Every request after'), x=T('بملفّ الجلسة وحده', 'with the session cookie alone'))], '#059669',
             T('بروتوكول HTTP لا يتذكّر ما قبله، فالملفّ هو الذاكرة.', 'HTTP does not remember what came before; the cookie is the memory.')),
         know=who(False),
         predict=pred(T('من الذي يقرّر إرفاق ملفّ الجلسة بالطلب؟', 'Who decides to attach the session cookie to a request?'),
                      T('المتصفّح، بحسب وجهة الطلب', 'The browser, according to where the request is going'),
                      T('أليس، حين تنقر زرّاً في المصرف', 'Alice, when she clicks a button at the bank'),
                      T('المصرف، حين يطلبه منها', 'The bank, when it asks her for it'),
                      T('ينظر المتصفّح إلى الوجهة: طلبٌ إلى المصرف، فملفّ المصرف معه. ولم يكن يسأل من أيّ صفحةٍ خرج الطلب، وفي هذا السؤال الغائب يقع الهجوم.',
                        'The browser looks at the destination: a request to the bank, so the bank\'s cookie goes along. It did not use to ask which page the request came from, and the attack lives in that missing question.'))),
    step(T('صفحةٌ في تبويبٍ آخر', 'A page in another tab'),
         T('تترك أليس المصرف مفتوحاً، وتفتح في تبويبٍ آخر رابطاً وصلها في رسالة. الصفحة عادية المظهر، لكنّ فيها نموذج تحويلٍ مخفياً وجهته المصرف، يرسله المتصفّح فور فتحها. ولم تخترق مالوري المصرف ولا جهاز أليس.',
           'Alice leaves the bank open and, in another tab, opens a link that came in a message. The page looks ordinary, but it holds a hidden transfer form addressed to the bank, which the browser submits as soon as the page opens. Mallory has broken into neither the bank nor Alice\'s device.'),
         dim=['V'], badges=['open'],
         flows=[{'p': ['A', 'C', 'F'], 'c': 'blue', 'label': 'GET', 'd': 0.25, 'rm': 0.85},
                {'p': ['F', 'C', 'A'], 'c': 'red', 'label': 'page', 'd': 2.6, 'rm': 0.5}],
         state=[chip(T('الجلسة', 'The session'), T('ما زالت مفتوحة', 'still open'), 'warn'),
                chip(T('الصفحة', 'The page'), T('فيها نموذجٌ مخفيّ', 'holds a hidden form'), 'bad')],
         calc=calc(T('ما في الصفحة', 'What the page contains'), [
             row(k=T('الظاهر', 'Visible'), x=T('صورةٌ أو خبر', 'a picture or a news item')),
             row(k=T('المخفيّ', 'Hidden'), x=T('طلب تحويلٍ إلى حساب مالوري', "a transfer request to Mallory's account")),
             row(k=T('الوجهة', 'Addressed to'), x=T('المصرف، لا موقع مالوري', "the bank, not Mallory's site"))], '#B91C1C'),
         know=who(False),
         predict=pred(T('تستطيع مالوري أن ترسل طلب التحويل إلى المصرف بنفسها. فلماذا تحتاج إلى متصفّح أليس؟', "Mallory could send the transfer request to the bank herself. Why does she need Alice's browser?"),
                      T('لأنّ ملفّ الجلسة في متصفّح أليس، وبدونه لا يعرف المصرف من يطلب', "Because the session cookie is in Alice's browser; without it the bank does not know who is asking"),
                      T('لأنّ المصرف يحجب عنوان مالوري', "Because the bank blocks Mallory's address"),
                      T('لأنّ متصفّح أليس أسرع', "Because Alice's browser is faster"),
                      T('الطلب نفسه سهل الصنع، والذي لا تملكه مالوري هو الجلسة. وهي لا تحاول سرقتها كما في مشهد XSS، بل تجعل صاحبتها ترسلها دون أن تدري.',
                        'The request itself is easy to make; what Mallory lacks is the session. She does not try to steal it, as in the XSS scene, but gets its owner to send it without knowing.'))),
    step(T('الطلب المزوّر', 'The forged request'),
         T('يرسل متصفّح أليس النموذج إلى المصرف، ويرفق به ملفّ الجلسة كما يفعل دائماً. يرى المصرف جلسةً صحيحة وطلباً سليماً، فينفّذ التحويل. لم ترَ مالوري الجلسة ولم تقرأ الردّ، ولا حاجة لها بهما: الطلب نفسه هو الضرر.',
           'Alice\'s browser submits the form to the bank and attaches the session cookie, as it always does. The bank sees a valid session and a well-formed request, so it carries out the transfer. Mallory never saw the session and never read the reply, and she needs neither: the request itself is the damage.'),
         dim=['F'], badges=['open', 'done'], at={'done': {'f': 0}},
         flows=[{'p': ['A', 'C', 'V'], 'c': 'red', 'label': 'POST + session', 'd': 0.25, 'lk': True, 'rm': 0.5},
                {'p': ['V', 'C', 'A'], 'c': 'green', 'label': 'done', 'd': 2.7, 'rm': False}],
         pulses=[{'h': 'V', 't': {'f': 0}, 'c': 'red'}],
         state=[chip(T('التحويل', 'The transfer'), T('نُفِّذ', 'carried out'), 'bad'),
                chip(T('الجلسة', 'The session'), T('لم تُسرق', 'was not stolen'), 'neu')],
         calc=calc(T('ما يراه المصرف', 'What the bank sees'), [
             row(k=T('الجلسة', 'Session'), x=T('صحيحة، لأليس', "valid, Alice's")),
             row(k=T('الطلب', 'Request'), x=T('تحويلٌ سليم الصيغة', 'a well-formed transfer')),
             row(k=T('من أيّ صفحة خرج؟', 'Sent from which page?'), x=T('لم يسأل', 'it did not ask'))], '#B91C1C'),
         know=who(True, new=['goes']),
         predict=pred(T('ما الفرق بين هذا الهجوم وحقن السكربتات (XSS)؟', 'How does this attack differ from cross-site scripting (XSS)?'),
                      T('هنا يُستغلّ وثوق الموقع بالمتصفّح، وهناك وثوق المتصفّح بالموقع', "Here the site's trust in the browser is exploited; there, the browser's trust in the site"),
                      T('لا فرق، فكلاهما يسرق الجلسة', 'None: both steal the session'),
                      T('هنا يُنفَّذ سكربت مالوري داخل صفحة المصرف', "Here Mallory's script runs inside the bank's page"),
                      T('ينفّذ المصرف ما جاءه لأنّ ملفّ الجلسة معه، وفي XSS ينفّذ المتصفّح ما جاءه لأنّه من الموقع. ولذلك يختلف العلاج: ترميز المخرجات هناك، وهنا إثبات أنّ الطلب خرج من صفحات الموقع نفسه.',
                        'The bank acts on what arrives because the session cookie is with it; in XSS the browser runs what arrives because it is from the site. So the remedies differ: output encoding there, and here proof that the request came from the site\'s own pages.'))),
    step(T('المتصفّح يسأل: من أين؟', 'The browser asks: from where?'),
         T('الخاصية SameSite لملفّ الجلسة تجعل المتصفّح يسأل عن الصفحة التي أطلقت الطلب. وقيمتها «Lax» افتراضيةٌ في Chrome منذ 2020: يخرج النموذج من صفحة مالوري، فيصل إلى المصرف بلا ملفّ جلسة، فيراه المصرف طلبَ زائرٍ مجهول ويرفضه.',
           'The SameSite attribute of the session cookie makes the browser ask which page launched the request. Its value "Lax" has been the default in Chrome since 2020: the form leaves Mallory\'s page and reaches the bank without a session cookie, so the bank sees a request from an unknown visitor and refuses it.'),
         dim=['F'], badges=['open', 'ref'], at={'ref': {'f': 0}},
         flows=[{'p': ['A', 'C', 'V'], 'c': 'red', 'label': 'POST', 'd': 0.25, 'drop': 0.72, 'rm': 0.55}],
         state=[chip(T('ملفّ الجلسة', 'The session cookie'), T('لم يُرفق', 'not attached'), 'ok'),
                chip(T('التحويل', 'The transfer'), T('رُفض', 'refused'), 'ok')],
         calc=calc(T('خصائص ملفّ الجلسة', 'Session cookie attributes'), [
             row(k=T('SameSite', 'SameSite'), x=T('لا يُرفق بطلباتٍ من مواقع أخرى', 'not attached to requests from other sites')),
             row(k=T('HttpOnly', 'HttpOnly'), x=T('لا تقرؤه سكربتات الصفحة', "not readable by the page's scripts")),
             row(k=T('Secure', 'Secure'), x=T('لا يُرسل إلا عبر HTTPS', 'sent only over HTTPS'))], '#0F766E'),
         know=who(False, new=['goes']),
         predict=pred(T('ملفّ جلسة المصرف مضبوطٌ على HttpOnly وSecure دون SameSite، في متصفّحٍ لا يفترض «Lax». هل يُصدّ الهجوم؟', "The bank's session cookie is set to HttpOnly and Secure but not SameSite, in a browser that does not assume Lax. Is the attack stopped?"),
                      T('لا، فالهجوم لا يقرأ الملفّ، والطلب يمرّ عبر HTTPS', 'No: the attack does not read the cookie, and the request goes over HTTPS'),
                      T('نعم، بفضل HttpOnly', 'Yes, thanks to HttpOnly'),
                      T('نعم، بفضل Secure', 'Yes, thanks to Secure'),
                      T('كلّ خاصيةٍ تسدّ طريقاً: HttpOnly القراءةَ من سكربت، وSecure الإرسالَ بلا تشفير. وهذا الهجوم لا يقرأ ولا يتنصّت، بل يستعمل الملفّ في مكانه، ولا يمسّ ذلك إلا SameSite.',
                        'Each attribute closes one road: HttpOnly stops a script reading the cookie, Secure stops it being sent unencrypted. This attack neither reads nor eavesdrops; it uses the cookie where it is, and only SameSite touches that.'))),
    step(T('ما يبقى مكشوفاً', 'What is still exposed'),
         T('ترك المبرمج في المصرف صفحةً قديمة تنفّذ التحويل برابطٍ عادي، أي بالطريقة GET. وتسمح «Lax» بإرفاق الملفّ حين تنتقل أليس إلى الموقع بنقر رابط، وإلا لوجدت نفسها خارج حسابها كلّ مرّة. فتنقر رابطاً في صفحة مالوري، ويُنفَّذ التحويل.',
           'A programmer at the bank left an old page that carries out a transfer from an ordinary link, that is, with the GET method. "Lax" lets the cookie go along when Alice moves to the site by clicking a link; otherwise she would find herself logged out every time. She clicks a link on Mallory\'s page, and the transfer goes through.'),
         dim=['F'], badges=['open', 'done'], at={'done': {'f': 0}},
         flows=[{'p': ['A', 'C', 'V'], 'c': 'red', 'label': 'GET + session', 'd': 0.25, 'lk': True, 'rm': 0.5}],
         pulses=[{'h': 'V', 't': {'f': 0}, 'c': 'red'}],
         state=[chip(T('الطريقة GET', 'The GET method'), T('تغيّر شيئاً', 'changes something'), 'bad'),
                chip(T('SameSite وحدها', 'SameSite alone'), T('لا تكفي', 'is not enough'), 'warn')],
         calc=calc(T('متى ترفق «Lax» الملفّ؟', 'When does "Lax" attach the cookie?'), [
             row(k=T('نموذج POST من موقعٍ آخر', 'POST form from another site'), x=T('لا', 'no')),
             row(k=T('طلبٌ في الخلفية', 'Background request'), x=T('لا', 'no')),
             row(k=T('انتقالٌ بنقر رابط', 'Moving by clicking a link'), x=T('نعم', 'yes'), hl=True)], '#D97706'),
         know=who(True, new=['goes']),
         predict=pred(T('أين الخطأ الأوّل في هذه الخطوة؟', 'Where is the first mistake in this step?'),
                      T('في المصرف: طلب GET للقراءة، ولا يجوز أن يغيّر شيئاً', 'At the bank: a GET request is for reading and must not change anything'),
                      T('في المتصفّح: كان يجب ألّا يرفق الملفّ أبداً', 'In the browser: it should never attach the cookie'),
                      T('عند أليس: كان يجب ألّا تنقر روابط', 'With Alice: she should not click links'),
                      T('تُصمَّم «Lax» على أنّ الانتقال برابطٍ لا يضرّ، ويصدق ذلك ما دامت المواقع لا تغيّر شيئاً بطلب GET. ونقر الروابط هو استعمال الويب نفسه، فلا يُبنى الأمان على تركه.',
                        '"Lax" is designed on the assumption that following a link does no harm, which holds as long as sites change nothing on a GET request. Clicking links is what using the web means, so safety cannot rest on people not doing it.'))),
    step(T('الرمز المضاد للتزوير', 'The anti-forgery token'),
         T('يضع المصرف في كلّ نموذجٍ من صفحاته رمزاً عشوائياً مرتبطاً بالجلسة، ولا ينفّذ طلباً يغيّر شيئاً إلا ومعه الرمز. لا تعرفه مالوري، وتمنعها سياسة المصدر الواحد من قراءته في صفحات المصرف. فيُنفَّذ طلب أليس من صفحة المصرف، ويُرفض الطلب المزوّر.',
           'The bank puts into every form on its own pages a random token tied to the session, and carries out no request that changes anything unless the token is with it. Mallory does not know it, and the same-origin policy keeps her page from reading it from the bank\'s pages. Alice\'s request, sent from the bank\'s page, is carried out; the forged one is refused.'),
         dim=['F'], badges=['token', 'ref', 'okA'], at={'ref': {'f': 1}}, okAt=0,
         flows=[{'p': ['A', 'C', 'V'], 'c': 'teal', 'label': 'POST + token', 'd': 0.25, 'lk': True, 'rm': 0.5},
                {'p': ['A', 'C', 'V'], 'c': 'red', 'label': 'POST', 'd': 3.0, 'drop': 0.72, 'rm': False}],
         state=[chip(T('الطلب المزوّر', 'The forged request'), T('بلا رمز، فرُفض', 'no token, refused'), 'ok'),
                chip(T('طلب أليس', "Alice's request"), T('نُفِّذ', 'carried out'), 'ok')],
         calc=calc(T('دليلٌ لا تعرفه صفحةٌ غريبة', 'Proof a strange page cannot have'), [
             row(k=T('ملفّ الجلسة', 'Session cookie'), x=T('يرفقه المتصفّح آلياً: لا يكفي', 'attached automatically: not enough')),
             row(k=T('الرمز', 'Token'), x=T('تكتبه صفحة المصرف في النموذج', "written into the form by the bank's page"), hl=True),
             row(k=T('الطبقة المساندة', 'Supporting layer'), x=T('SameSite لملفّ الجلسة', 'SameSite on the session cookie'))], '#0F766E'),
         know=who(False, token=True, new=['goes']),
         predict=pred(T('في إحدى صفحات المصرف ثغرة XSS. هل يبقى الرمز حامياً؟', "One of the bank's pages has an XSS flaw. Does the token still protect?"),
                      T('لا، فالسكربت يعمل داخل المصرف ويقرأ الرمز من صفحته', "No: the script runs inside the bank and reads the token from its page"),
                      T('نعم، فالرمز عشوائيّ لا يُخمَّن', 'Yes: the token is random and cannot be guessed'),
                      T('نعم، فالرمز مرتبطٌ بالجلسة', 'Yes: the token is tied to the session'),
                      T('يقوم الرمز على أنّ الصفحة الغريبة لا تقرأ صفحات المصرف، والسكربت المحقون ليس غريباً: مصدره المصرف نفسه. فمن لم يعالج XSS بالترميز لم ينفعه الرمز.',
                        'The token relies on a strange page being unable to read the bank\'s pages, and an injected script is no stranger: its origin is the bank itself. Whoever has not dealt with XSS through encoding gets no help from the token.'))),
]
D['steps'][5]['def'] = ['V']

D['notes'] = notes(
    (T('الدقّة والحدود', 'Accuracy and limits'), [
        T('مثال المصرف والتبويبين من القسم 8.2، وما ذُكر عن SameSite وقيمتها «Lax» في Chrome منذ الإصدار 80 من مربّع «تدقيق وتحديث» في القسم 8.8.',
          'The example of the bank and the two tabs comes from Section 8.2; what is said about SameSite and its "Lax" default in Chrome since version 80 comes from the "Check and update" box in Section 8.8.'),
        T('تصف الخطوة الثالثة متصفّحاً لا يفترض «Lax»، أو ملفّ جلسةٍ ضُبطت خاصيته على السماح. والمتصفّحات لا تتصرّف كلّها بالطريقة نفسها.',
          'Step 3 describes a browser that does not assume "Lax", or a session cookie set to allow it. Browsers do not all behave alike.'),
        T('تضيف المصارف فوق ذلك تأكيداً مستقلاً للتحويل، كرمزٍ أو موافقةٍ في تطبيقها. وتركه المشهد ليُرى أثر الهجوم والدفاع وحدهما.',
          'On top of this, banks add a separate confirmation of a transfer, such as a code or an approval in their app. The scene leaves it out so that the attack and its defence can be seen on their own.'),
        T('يمرّ الطلب المزوّر بمتصفّح أليس، ولذلك يخرج في الرسم من عندها بلون مالوري: لونه لمن أراده، لا لمن أرسله.',
          'The forged request goes through Alice\'s browser, so in the drawing it leaves from her but in Mallory\'s colour: the colour shows who wanted it, not who sent it.'),
    ]),
    (T('ما يقابله في الكتاب', 'In the book'), [
        T('يقابل المشهد الشكل 8.4 وفقرة CSRF ومفارقة «هجومان متعاكسان في الثقة» في القسم 8.2، وصفّ CSRF في جدول الدفاعات وخصائص ملفّ الجلسة في القسم 8.8.',
          'The scene corresponds to Figure 8.4, the CSRF passage and the paradox of two attacks with opposite trust in Section 8.2, and to the CSRF row of the defences table and the session cookie attributes in Section 8.8.'),
    ]),
    (T('الخيط الناظم', 'The connecting thread'), [
        T('هذا ثالث هجمات الويب في المشاهد: في حقن SQL وXSS تصير البيانات أوامر، وهنا الأمر سليمٌ لكنّ صاحبه لم يُرده. فالسؤال ليس «هل الطلب صحيح؟» بل «هل أراده من جاء باسمه؟».',
          'This is the third web attack in the scenes: in SQL injection and XSS data becomes commands, while here the command is sound but its owner never meant it. The question is not "is the request valid?" but "did the person it speaks for want it?"'),
        T('وفي مشهد الانعكاس والتضخيم صدّق خادمٌ عنواناً مكتوباً في الطلب؛ وهنا يصدّق خادمٌ ملفّاً أرفقه المتصفّح. وفي الحالين غاب الدليل على المصدر.',
          'In the reflection and amplification scene a server believed an address written in a request; here a server believes a cookie the browser attached. In both, proof of the source was missing.'),
    ]),
    (T('المصطلح', 'Terminology'), [
        T('من المسرد: تزوير الطلبات عبر المواقع (CSRF)، وسياسة المصدر الواحد، وحقن السكربتات عبر المواقع (XSS).',
          'In the glossary: تزوير الطلبات عبر المواقع (cross-site request forgery, CSRF), سياسة المصدر الواحد (same-origin policy) and حقن السكربتات عبر المواقع (cross-site scripting, XSS).'),
        T('الرمز المضاد للتزوير (Anti-CSRF Token) وملفّ الجلسة (Session Cookie) ليسا في المسرد؛ والصيغتان من نصّ القسم 8.8.',
          'الرمز المضاد للتزوير (anti-CSRF token) and ملفّ الجلسة (session cookie) are not in the glossary; the wording comes from Section 8.8.'),
    ]),
)

# ---------------------------------------------------------------- التحقّق
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب', r'(?i)<\s*/?\s*(form|img|script|input)', r'(?i)document\.|\.submit\(|https?://', r'(?i)burp'])
clean = lambda v: str(v or '').lstrip('+')
for i, st in enumerate(D['steps']):
    rows = st['know']['rows']; goes = clean(rows[-1]['c'][1]) == '✓'
    assert clean(rows[0]['c'][1]) == clean(rows[1]['c'][1]) == '✗', i
    assert ('done' in st['badges']) == goes, i
    red = [f for f in st['flows'] if f['c'] == 'red' and f['p'][-1] == 'V']
    assert all(('session' in f['label']) == goes and bool(f.get('drop')) != goes for f in red), i     # يُنفَّذ إذا حمل الجلسة، ويُسقَط إن لم يحملها
    assert not any(f['p'][-1] == 'M' for f in st['flows']), i
common.write_page(HERE, 'تزوير الطلبات CSRF — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'تزوير الطلبات · الشكل 8.4', 'CSRF · Fig. 8.4')])
print('مشهد CSRF: %d خطوات، والبنية والجدول سليمان. كُتبت الملفّات في %s' % (len(D['steps']), HERE))
