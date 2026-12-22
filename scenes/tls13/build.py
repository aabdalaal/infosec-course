#!/usr/bin/env python3
"""سكربت بناء مشهد مصافحة TLS 1.3 (الشكل 5.12، القسم 5.8 من «أساسيات أمن المعلومات»).

لا يعطي القسم 5.8 مثالاً عددياً للمصافحة، فالمشهد يعرض القيم برموزها (gᵃ وgᵇ وK) ولا يخترع أرقاماً.
ويتحقّق السكربت من بنية المشهد ومن غياب ما لا يخصّ الكتاب، ثمّ يكتب ملفّ البيانات وصفحة المراجعة.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
import common


def T(ar, en): return {'ar': ar, 'en': en}


def tx(o, key, v):
    o[key] = v['ar']; o[key + '_en'] = v['en']; return o


def step(title, caption, **kw):
    s = {}; tx(s, 'title', title); tx(s, 'caption', caption); s.update(kw); return s


def pred(q, right, wrong1, wrong2, why):
    p = tx(tx({}, 'q', q), 'why', why)
    p['opts'] = [tx({'ok': True}, 't', right), tx({'ok': False}, 't', wrong1), tx({'ok': False}, 't', wrong2)]
    return p


def chip(k, v, t): return tx(tx({'t': t}, 'k', k), 'v', v)


def row(who=None, k=None, v=None, x=None):
    r = {}
    if who: r['who'] = who
    if k: tx(r, 'k', k)
    if v is not None: r['v'] = v
    if x: tx(r, 'x', x)
    return r


def calc(h, rows, col, note=None):
    c = tx({'col': col, 'rows': rows}, 'h', h)
    if note: tx(c, 'note', note)
    return c


def cell(v, n=None):
    return v if n is None else tx({'v': v}, 'n', n)


# ---------------------------------------------------------------- المسرح
D = {
    'id': 'tls13_ch5', 'type': 'scene', 'hub': 'C', 'tint': True,
    'pos': {'A': [280, 150], 'S': [120, 230], 'C': [200, 190], 'M': [120, 150]},
    'hosts': {
        'A': {'name': 'أليس', 'name_en': 'Alice', 'kind': 'token', 'char': 'alice', 'color': '#2563EB'},
        'S': {'name': 'خادم الجامعة', 'name_en': 'University server', 'kind': 'server', 'color': '#059669'},
        'C': {'name': 'الإنترنت', 'name_en': 'Internet', 'kind': 'cloud'},
        'M': {'name': 'مالوري', 'name_en': 'Mallory', 'kind': 'token', 'char': 'mallory', 'color': '#B91C1C'},
    },
    'plates': [{'id': 't-A', 'h': 'A', 'cx': 280, 'cy': 70, 'dir': 'down', 'tx': 280, 'tl': 5},
               {'id': 't-M', 'h': 'M', 'cx': 120, 'cy': 70, 'dir': 'down', 'tx': 120, 'tl': 5},
               {'id': 't-S', 'h': 'S', 'cx': 120, 'cy': 268, 'dir': 'up', 'tx': 120, 'tl': 9}],
    'pills': {
        'a': {'at': [344, 108], 't': 'a', 'ico': 'lock', 'tone': 'amber'},
        'gA': {'at': [344, 128], 't': 'gᵃ', 'ico': 'globe', 'tone': 'blue'},
        'gBA': {'at': [344, 148], 't': 'gᵇ', 'ico': 'globe', 'tone': 'green'},
        'gMA': {'at': [344, 148], 't': 'gᵐ', 'ico': 'globe', 'tone': 'red'},
        'KA': {'at': [344, 168], 't': 'K', 'ico': 'key', 'tone': 'gold'},
        'b': {'at': [52, 176], 't': 'b', 'ico': 'lock', 'tone': 'amber'},
        'gB': {'at': [52, 196], 't': 'gᵇ', 'ico': 'globe', 'tone': 'green'},
        'gAS': {'at': [52, 216], 't': 'gᵃ', 'ico': 'globe', 'tone': 'blue'},
        'KS': {'at': [52, 236], 't': 'K', 'ico': 'key', 'tone': 'gold'},
        'm': {'at': [52, 104], 't': 'm', 'ico': 'lock', 'tone': 'amber'},
        'gM': {'at': [52, 124], 't': 'gᵐ', 'ico': 'globe', 'tone': 'red'},
        'ok': {'at': [280, 44], 't': 'الشهادة والتوقيع صالحان', 't_en': 'Certificate and signature check out', 'ltr': False, 'ico': 'ok', 'tone': 'green'},
        'fin': {'at': [280, 44], 't': 'رمزا الإنهاء متطابقان', 't_en': 'Both Finished codes match', 'ltr': False, 'ico': 'ok', 'tone': 'green'},
        'bad': {'at': [280, 44], 't': 'التوقيع لا يطابق', 't_en': 'signature does not match', 'ltr': False, 'ico': 'x', 'tone': 'red'},
    },
}
tx(D, 'title', T('مصافحة TLS 1.3', 'The TLS 1.3 handshake'))
tx(D, 'lead', T('من ClientHello إلى أوّل طلبٍ مشفّر في جولةٍ واحدة: المفتاح من Diffie–Hellman، والهوية من الشهادة والتوقيع، والسلامة من Finished، ثمّ ما يحدث حين تتدخّل مالوري.',
                'From ClientHello to the first encrypted request in one round trip: the key from Diffie–Hellman, identity from the certificate and signature, integrity from Finished, and then what happens when Mallory steps in.'))

# جدول المعرفة: صفوفٌ ثابتة في الخطوات الخمس الأولى، وتتغيّر خلاياها
KROWS = [('a', T('سرّ المتصفح العابر', "browser's secret")), ('b', T('سرّ الخادم العابر', "server's secret")),
         ('gᵃ', T('إسهام المتصفح', "browser's share")), ('gᵇ', T('إسهام الخادم', "server's share")),
         ('K', T('مفاتيح المصافحة', 'keys')), (None, T('هوية الخادم ثابتة', 'server proven')),
         (None, T('نصّ المصافحة سليم', 'nothing altered'))]


def know(cells):
    rows = []
    for (s, k), c in zip(KROWS, cells):
        r = tx({'c': c}, 'k', k)
        if s: r['s'] = s
        rows.append(r)
    return {'cols': ['A', 'S'], 'rows': rows}


NOT_YET = cell('✗', T('لم تثبت بعد', 'not yet'))
P1 = 'ClientHello'
D['steps'] = [
    step(T('تحية العميل', 'ClientHello'),
         T('تفتح أليس بوابة الجامعة في متصفحها، فيرسل المتصفح تحية العميل (ClientHello). فيها أطقم الشفرات التي يدعمها، وإسهامه في تبادل Diffie–Hellman العابر gᵃ، ويبقى سرّه a في الجهاز. الرسالة مكشوفة، ولا ضير في ذلك: لا شيء فيها سرّي.',
           "Alice opens the university portal in her browser, so the browser sends a ClientHello. It lists the cipher suites the browser supports and carries its share of an ephemeral Diffie–Hellman exchange, gᵃ, while the secret a stays on the device. The message is in the clear, and that is fine: nothing in it is secret."),
         hide=['M'], badges=['a', 'gA', 'gAS'], at={'gAS': {'f': 0}},
         flows=[{'p': ['A', 'C', 'S'], 'c': 'blue', 'label': P1, 'd': 0.25}],
         pulses=[{'h': 'A', 't': 0.1, 'c': 'amber'}],
         state=[chip(T('ClientHello', 'ClientHello'), T('مكشوفة', 'in the clear'), 'warn'), chip(T('التشفير', 'Encryption'), T('لم يبدأ بعد', 'not started yet'), 'neu')],
         calc=calc(T('تحية العميل', 'ClientHello'), [
             row(who='A', x=T('يعرض أطقم الشفرات التي يدعمها', 'offers the cipher suites it supports')),
             row(who='A', v='key_share\n= g^a'),
             row(k=T('السرّ a', 'Secret a'), x=T('عابرٌ يُمحى بعد الجلسة', 'ephemeral, erased after the session'))], '#2563EB'),
         know=know([['+*a', None], [None, None], ['+g^a', '+g^a'], [None, None], [None, None], [NOT_YET, None], [None, None]]),
         predict=pred(T('ما الذي يرسله المتصفح في ClientHello؟', 'What does the browser send in its ClientHello?'),
                      T('أطقم الشفرات وإسهامه العلنيّ gᵃ', 'Its cipher suites and its public share gᵃ'),
                      T('مفتاح الجلسة مشفّراً بمفتاح الخادم العام', "The session key, encrypted with the server's public key"),
                      T('كلمة مرور أليس مشفّرة', "Alice's password, encrypted"),
                      T('نقلُ مفتاح الجلسة مشفّراً بمفتاح الخادم العام طريقةُ الإصدارات السابقة، وقد حذفها TLS 1.3 لأنّها لا توفّر السريّة الأمامية (القسم 5.8). وكلمة المرور لا تُرسَل إلا بعد أن تقوم القناة الآمنة.',
                        "Sending the session key encrypted with the server's public key is how earlier versions worked; TLS 1.3 removed it because it gives no forward secrecy (Section 5.8). A password is only sent once the secure channel is up."))),
    step(T('تحية الخادم', 'ServerHello'),
         T('يختار الخادم طقماً من القائمة ويردّ بتحية الخادم (ServerHello) ومعها إسهامه gᵇ. يرفع كلّ طرفٍ ما وصله إلى سرّه فيصلان إلى gᵃᵇ، ومنه تُشتقّ مفاتيح المصافحة، فيُشفَّر كلّ ما يأتي بعد هذه الرسالة. لكنّ أليس لا تعرف بعدُ من الذي أرسل gᵇ.',
           'The server picks a suite from the list and replies with a ServerHello carrying its share gᵇ. Each side raises what it received to its own secret and reaches gᵃᵇ, from which the handshake keys are derived, so everything after this message is encrypted. But Alice does not yet know who sent gᵇ.'),
         hide=['M'], badges=['a', 'gA', 'gAS', 'b', 'gB', 'gBA', 'KA', 'KS'], at={'gBA': {'f': 0}, 'KA': {'f': 0}, 'KS': 0.5},
         flows=[{'p': ['S', 'C', 'A'], 'c': 'green', 'label': 'ServerHello', 'd': 0.4}],
         pulses=[{'h': 'S', 't': 0.1, 'c': 'amber'}, {'h': 'S', 't': 0.5, 'c': 'gold'}, {'h': 'A', 't': {'f': 0}, 'c': 'gold'}],
         state=[chip(T('مفاتيح المصافحة', 'Handshake keys'), T('لدى الطرفين', 'held by both'), 'ok'), chip(T('هوية الخادم', "Server's identity"), T('لم تثبت بعد', 'not proven yet'), 'warn')],
         calc=calc(T('تحية الخادم', 'ServerHello'), [
             row(who='S', x=T('يختار طقماً من القائمة (الخطوة الخامسة تشرح اسمه)', 'picks a suite from the list (step 5 explains its name)')),
             row(who='S', v='key_share\n= g^b'),
             row(who='A', v='(g^b)^a = g^{ab}'),
             row(who='S', v='(g^a)^b = g^{ab}')], '#B45309',
             T('من gᵃᵇ تُشتقّ مفاتيح المصافحة، فيُشفَّر كلّ ما بعد ServerHello.', 'The handshake keys are derived from gᵃᵇ, so everything after the ServerHello is encrypted.')),
         know=know([['*a', None], [None, '+*b'], ['g^a', 'g^a'], ['+g^b', '+g^b'], ['+K', '+K'], [NOT_YET, None], [None, None]]),
         predict=pred(T('بعد ServerHello مباشرةً، ما الذي تحقّق؟', 'Right after the ServerHello, what has been achieved?'),
                      T('صار للطرفين مفتاحٌ مشترك، فتُشفَّر بقية المصافحة', 'Both sides share a key, so the rest of the handshake is encrypted'),
                      T('ثبتت هوية الخادم', "The server's identity is proven"),
                      T('أرسل الخادم مفتاح الجلسة إلى المتصفح', 'The server has sent the session key to the browser'),
                      T('أيّ أحدٍ في الطريق يستطيع أن يرسل إسهاماً كـgᵇ، فالمفتاح المشترك وحده لا يثبت الهوية؛ تثبتها الخطوة التالية. ولا يُرسَل مفتاحٌ أصلاً: كلّ طرفٍ يحسبه بنفسه.',
                        'Anyone on the path could send a share like gᵇ, so a shared key alone proves no identity; the next step does. And no key is ever sent: each side computes it.'))),
    step(T('الشهادة والتوقيع', 'Certificate and CertificateVerify'),
         T('يرسل الخادم سلسلة شهاداته (Certificate)، ثمّ يوقّع بمفتاحه الخاص على نصّ المصافحة كلّه (CertificateVerify). يتحقّق المتصفح من السلسلة حتى جذرٍ يثق به، ثمّ من التوقيع بالمفتاح العام في الشهادة. فترتبط هوية الخادم بهذا التبادل بعينه، ولا يصلح التوقيع لتبادلٍ آخر.',
           "The server sends its certificate chain (Certificate), then signs the whole handshake transcript with its private key (CertificateVerify). The browser checks the chain up to a root it trusts, then the signature with the public key in the certificate. The server's identity is now bound to this exchange, and the signature is useless for any other."),
         hide=['M'], badges=['a', 'gA', 'gAS', 'b', 'gB', 'gBA', 'KA', 'KS', 'ok'], at={'ok': {'f': 1}},
         flows=[{'p': ['S', 'C', 'A'], 'c': 'green', 'label': 'Certificate', 'd': 0.25, 'lk': True},
                {'p': ['S', 'C', 'A'], 'c': 'green', 'label': 'CertificateVerify', 'd': 2.45, 'sg': True}],
         pulses=[{'h': 'S', 't': 2.1, 'c': 'teal'}, {'h': 'A', 't': {'f': 1}, 'c': 'green'}],
         state=[chip(T('هوية الخادم', "Server's identity"), T('ثابتة', 'proven'), 'ok'), chip(T('التوقيع', 'The signature'), T('على نصّ المصافحة كلّه', 'over the whole transcript'), 'ok')],
         calc=calc(T('الشهادة والتوقيع', 'Certificate and signature'), [
             row(who='S', x=T('يرسل سلسلة شهاداته', 'sends its certificate chain')),
             row(who='S', x=T('يوقّع بمفتاحه الخاص على نصّ المصافحة كلّه', 'signs the whole handshake transcript with its private key')),
             row(who='A', x=T('تتحقّق من السلسلة حتى جذرٍ تثق به (القسم 5.7)', 'checks the chain up to a trusted root (Section 5.7)')),
             row(who='A', x=T('ثمّ من التوقيع بالمفتاح العام في الشهادة', 'then the signature, with the public key in the certificate'))], '#0F766E'),
         know=know([['*a', None], [None, '*b'], ['g^a', 'g^a'], ['g^b', 'g^b'], ['K', 'K'], ['+✓', None], [None, None]]),
         predict=pred(T('لماذا يوقّع الخادم على نصّ المصافحة كلّه، لا على شهادته وحدها؟', 'Why does the server sign the whole handshake transcript, not just its certificate?'),
                      T('ليربط هويته بهذا التبادل بعينه، فلا يصلح التوقيع لتبادلٍ آخر', 'To bind its identity to this very exchange, so the signature fits no other'),
                      T('لأنّ الشهادة لا تحمل مفتاحه العام', 'Because the certificate does not carry its public key'),
                      T('ليشفّر نصّ المصافحة', 'To encrypt the transcript'),
                      T('الشهادة منشورة، يستطيع أيّ أحدٍ أن يعيد إرسالها. أمّا التوقيع على النصّ، وفيه gᵃ وgᵇ، فلا يصنعه إلا صاحب المفتاح الخاص لهذا التبادل بالذات، وهذا ما يصدّ الوسيط (القسم 5.5). والتوقيع لا يشفّر شيئاً.',
                        'A certificate is public; anyone can resend it. A signature over the transcript, which contains gᵃ and gᵇ, can only be made by the private key holder for this exchange, and that is what stops the man in the middle (Section 5.5). A signature encrypts nothing.'))),
    step(T('الإنهاء', 'Finished'),
         T('يرسل كلّ طرفٍ رسالة الإنهاء (Finished): رمز مصادقةٍ على نصّ المصافحة كلّه بمفتاحٍ مشتقّ من الجلسة. فإن تطابق الرمزان ثبت أنّ أحداً لم يغيّر رسالةً واحدة في الطريق. وبهذا تتمّ المصافحة في جولةٍ واحدة ذهاباً وإياباً.',
           'Each side sends a Finished message: an authentication code over the whole handshake transcript, under a key derived from the session. If the two codes match, no one changed a single message on the way. With that the handshake completes in one round trip.'),
         hide=['M'], badges=['a', 'gA', 'gAS', 'b', 'gB', 'gBA', 'KA', 'KS', 'fin'], at={'fin': {'f': 1}},
         flows=[{'p': ['S', 'C', 'A'], 'c': 'green', 'label': 'Finished', 'd': 0.25, 'lk': True},
                {'p': ['A', 'C', 'S'], 'c': 'blue', 'label': 'Finished', 'd': 2.45, 'lk': True}],
         pulses=[{'h': 'A', 't': {'f': 0}, 'c': 'green'}, {'h': 'S', 't': {'f': 1}, 'c': 'green'}],
         state=[chip(T('المصافحة', 'Handshake'), T('سليمة', 'intact'), 'ok'), chip(T('الجولات', 'Round trips'), T('جولة واحدة', 'one'), 'neu')],
         calc=calc(T('الإنهاء', 'Finished'), [
             row(who='S', v='HMAC(K,\n transcript)'),
             row(who='A', v='HMAC(K,\n transcript)'),
             row(k=T('المطابقة', 'The match'), x=T('إن تطابق الرمزان لم يعبث أحدٌ بالمصافحة', 'if both codes match, no one tampered with the handshake'))], '#047857'),
         know=know([['*a', None], [None, '*b'], ['g^a', 'g^a'], ['g^b', 'g^b'], ['K', 'K'], ['✓', None], ['+✓', '+✓']]),
         predict=pred(T('ماذا لو حذف مهاجمٌ في الطريق الأطقم القويّة من ClientHello ليدفع الطرفين إلى طقمٍ أضعف؟', 'What if an attacker on the path removed the strong suites from the ClientHello to push both sides to a weaker one?'),
                      T('يختلف نصّ المصافحة عند الطرفين، فتُكشف المحاولة وتُلغى المصافحة', 'The transcripts differ, so the attempt is detected and the handshake fails'),
                      T('لا تُكشف، لأنّ ClientHello غير مشفّر', 'It goes unnoticed, because the ClientHello is not encrypted'),
                      T('تُكشف فقط إن كانت شهادة الخادم منتهية الصلاحية', "It is detected only if the server's certificate has expired"),
                      T('ClientHello غير مشفّر فعلاً، لكنّه جزءٌ من نصّ المصافحة الذي يوقّعه الخادم ويصادق عليه الطرفان في Finished. فأيّ تعديلٍ فيه يُفسد التطابق، ولهذا يفشل هجوم التخفيض (القسم 5.9) على TLS 1.3.',
                        'The ClientHello is indeed unencrypted, but it is part of the transcript that the server signs and both sides authenticate in Finished. Any change breaks the match, which is why the downgrade attack (Section 5.9) fails against TLS 1.3.'))),
    step(T('البيانات المشفّرة', 'Encrypted data'),
         T('يتولّى بروتوكول السجلّ نقل البيانات، كطلب صفحة الدرجات وجوابه، مشفّرةً تشفيراً موثَّقاً بمفاتيح الجلسة. وفي الطقم TLS_AES_128_GCM_SHA256: AES بمفتاح 128 بتاً في نمط GCM لحماية البيانات، وSHA-256 لاشتقاق المفاتيح. وبعد الجلسة يُمحى a وb، فلا يكشف تسرّبُ مفتاح الخادم الخاص لاحقاً هذه الجلسة.',
           "The record protocol now carries the data, such as the request for the grades page and its reply, under authenticated encryption with the session keys. In the suite TLS_AES_128_GCM_SHA256, AES with a 128-bit key in GCM mode protects the data and SHA-256 derives the keys. After the session a and b are erased, so a later leak of the server's private key does not expose this session."),
         hide=['M'], badges=['KA', 'KS'],
         flows=[{'p': ['A', 'C', 'S'], 'c': 'blue', 'label': 'HTTPS', 'd': 0.25, 'lk': True},
                {'p': ['S', 'C', 'A'], 'c': 'green', 'label': 'HTTPS', 'd': 2.45, 'lk': True}],
         state=[chip(T('البيانات', 'Data'), T('مشفّرة وموثَّقة', 'encrypted and authenticated'), 'ok'), chip(T('السريّة الأمامية', 'Forward secrecy'), T('a وb يُمحيان', 'a and b are erased'), 'ok')],
         calc=calc(T('بروتوكول السجلّ', 'The record protocol'), [
             row(k=T('الطقم', 'Suite'), v='TLS_AES_128_\nGCM_SHA256'),
             row(k=T('AES_128_GCM', 'AES_128_GCM'), x=T('تشفيرٌ موثَّق للبيانات بمفتاح 128 بتاً', 'authenticated encryption of the data with a 128-bit key')),
             row(k=T('SHA256', 'SHA256'), x=T('لاشتقاق المفاتيح', 'for key derivation')),
             row(k=T('بعد الجلسة', 'After the session'), x=T('يُمحى a وb: السريّة الأمامية التامة (القسم 5.5)', 'a and b are erased: perfect forward secrecy (Section 5.5)'))], '#0F766E'),
         know=know([[cell('✗', T('مُحي', 'erased')), None], [None, cell('✗', T('مُحي', 'erased'))], ['g^a', 'g^a'], ['g^b', 'g^b'], ['K', 'K'], ['✓', None], ['✓', '✓']]),
         predict=pred(T('يظهر القفل في موقع westminster-portal-login.example. ماذا يضمن لك؟', 'The padlock shows on westminster-portal-login.example. What does it guarantee you?'),
                      T('أنّ اتصالك مشفّرٌ مع صاحب هذا النطاق، لا أنّ الموقع جديرٌ بالثقة', 'That your connection is encrypted with whoever owns this domain, not that the site is trustworthy'),
                      T('أنّ الموقع تابعٌ للجامعة', 'That the site belongs to the university'),
                      T('أنّ الموقع خالٍ من البرمجيات الخبيثة', 'That the site is free of malware'),
                      T('شهادة النطاق تُصدَر مجاناً وآلياً لكلّ من يثبت سيطرته على نطاق، ومنهم صاحب نطاق التصيّد. فالقفل يقول إنّك تتحدّث بسريّةٍ مع صاحب النطاق، ولا يقول شيئاً عن نيّته؛ فانظر إلى اسم النطاق نفسه (المفارقة التربوية في القسم 5.8).',
                        'A domain certificate is issued free and automatically to anyone who proves control of a domain, including the owner of a phishing domain. The padlock says you are talking privately with the domain owner, and nothing about their intent; look at the domain name itself (the teaching paradox in Section 5.8).'))),
    step(T('مالوري في الطريق', 'Mallory in the path'),
         T('تقف مالوري في الطريق: تعترض ClientHello وتردّ على أليس بإسهامها gᵐ. تستطيع أن تمرّر شهادة الخادم الحقيقية، لكنّ CertificateVerify توقيعٌ على نصّ المصافحة الذي رأته أليس، وفيه gᵐ، ولا يصنعه إلا مفتاح الخادم الخاص. فيفشل التحقّق، وتقطع أليس المصافحة قبل Finished، فلا يُرسَل شيءٌ من البيانات.',
           "Mallory stands in the path: she intercepts the ClientHello and answers Alice with her own share gᵐ. She can pass on the server's real certificate, but CertificateVerify is a signature over the transcript Alice saw, which contains gᵐ, and only the server's private key can make it. The check fails, and Alice aborts the handshake before Finished, so no data is sent."),
         dim=['S'], badges=['a', 'gA', 'gMA', 'm', 'gM', 'bad'], at={'gMA': {'f': 1}, 'bad': {'f': 2}},
         cables={'M': 'red'},
         flows=[{'p': ['A', 'C', 'M'], 'c': 'blue', 'label': P1, 'd': 0.25, 'rm': False},
                {'p': ['M', 'C', 'A'], 'c': 'red', 'label': 'ServerHello', 'd': 2.1},
                {'p': ['M', 'C', 'A'], 'c': 'red', 'label': 'CertificateVerify', 'd': 4.0, 'sg': True, 'drop': 0.72, 'rm': False}],
         pulses=[{'h': 'M', 't': 1.9, 'c': 'red'}, {'h': 'A', 't': {'f': 2}, 'c': 'red'}],
         state=[chip(T('التوقيع', 'The signature'), T('لا يطابق', 'does not match'), 'ok'), chip(T('المصافحة', 'Handshake'), T('تُقطع قبل Finished', 'aborted before Finished'), 'ok'),
                chip(T('التوافر', 'Availability'), T('مالوري تستطيع القطع', 'Mallory can still cut it'), 'warn')],
         calc=calc(T('التحقّق يكشف الوسيط', 'The check exposes the middleman'), [
             row(who='M', v='key_share\n= g^m'),
             row(who='M', x=T('تمرّر شهادة الخادم الحقيقية، ولا تملك مفتاحه الخاص', "passes on the server's real certificate, without its private key")),
             row(who='A', x=T('تتحقّق من CertificateVerify على النصّ الذي رأته، وفيه gᵐ: لا يطابق', 'checks CertificateVerify over the transcript she saw, which contains gᵐ: no match')),
             row(k=T('القرار', 'Decision'), x=T('تُقطع المصافحة قبل Finished، فلا تُرسَل بيانات', 'the handshake is aborted before Finished; no data is sent'))], '#B91C1C'),
         know={'cols': ['A', 'M'], 'rows': [
             tx({'c': ['✗', '✗']}, 'k', T('يملك مفتاح الخادم الخاص', "Holds the server's private key")),
             tx({'s': 'gᵇ', 'c': ['+g^m', 'g^m']}, 'k', T('ما وصل أليس', 'what reached Alice')),
             tx({'c': [cell('+✗', T('لا يطابق', 'no match')), None]}, 'k', T('نتيجة التحقّق', 'Check result')),
             tx({'c': [cell('+✗', T('لا تُرسَل', 'none sent')), None]}, 'k', T('بيانات تصل مالوري', 'Data reaching Mallory'))],
             'foot': 'تستطيع مالوري أن تقطع الاتصال، لكنّها لا تقرأ شيئاً ولا تعدّل شيئاً.',
             'foot_en': 'Mallory can still cut the connection, but she can read and alter nothing.'},
         predict=pred(T('ماذا لو قدّمت مالوري شهادتها هي بدل شهادة الخادم؟', "What if Mallory presented her own certificate instead of the server's?"),
                      T('يفشل التحقّق من السلسلة أو من اسم النطاق قبل التوقيع', 'The chain or domain-name check fails, even before the signature'),
                      T('تنجح، لأنّ شهادتها صادرةٌ عن سلطة تصديق', 'She succeeds, because her certificate was issued by a certificate authority'),
                      T('تنجح إن كان تشفير المصافحة قوياً', 'She succeeds if the handshake encryption is strong'),
                      T('يتحقّق المتصفح من السلسلة حتى جذرٍ يثق به، ومن مطابقة الاسم في الشهادة للنطاق الذي طلبه (القسم 5.7). وشهادة مالوري، إن وُجدت، صادرةٌ لنطاقها هي لا لنطاق الجامعة، فيظهر التحذير الذي هو آخر خطّ دفاع أمام هجوم الوسيط.',
                        "The browser checks the chain up to a trusted root and that the name in the certificate matches the domain it asked for (Section 5.7). Mallory's certificate, if she has one, is for her own domain, not the university's, so the warning appears: the last line of defence against the man in the middle."))),
]

D['notes'] = [
    tx({'items': [
        tx({}, 't', T('لا يعطي القسم 5.8 مثالاً عددياً للمصافحة، فيعرض المشهد القيم برموزها gᵃ وgᵇ وK ولا يخترع أرقاماً. وأرقام تبادل Diffie–Hellman في مشهدَي القسم 5.5.',
                      "Section 5.8 gives no numeric example of the handshake, so the scene shows the values as symbols, gᵃ, gᵇ and K, and invents no numbers. The Diffie–Hellman numbers are in the two Section 5.5 scenes.")),
        tx({}, 't', T('يحذف المشهد رسائل لا تغيّر الفكرة: EncryptedExtensions، وطلب شهادة العميل، وHelloRetryRequest حين لا يناسب الخادمَ إسهامُ المتصفح. وفي ClientHello أيضاً قيمةٌ عشوائية وقائمة الإصدارات المدعومة.',
                      "The scene leaves out messages that do not change the idea: EncryptedExtensions, the client certificate request, and HelloRetryRequest when the browser's share does not suit the server. A ClientHello also carries a random value and the list of supported versions.")),
        tx({}, 't', T('يكون الإسهام في الممارسة على منحنى إهليجي غالباً (ECDHE)، ولا تُستعمل gᵃᵇ مفتاحاً مباشرة: تُشتقّ المفاتيح منها بدالّة اشتقاق المفاتيح المبنيّة على HMAC.',
                      'In practice the share is usually on an elliptic curve (ECDHE), and gᵃᵇ is not used directly as a key: the keys are derived from it by an HMAC-based key derivation function.')),
        tx({}, 't', T('في الخطوة الأخيرة يُظهر المشهد طريق التوقيع: شهادةٌ صحيحة بلا مفتاحها الخاص. والطريق الآخر، شهادة مالوري نفسها، يفشل قبله عند التحقّق من السلسلة واسم النطاق، وهو موضوع سؤال التنبّؤ.',
                      "The last step shows the signature path: a valid certificate without its private key. The other path, Mallory's own certificate, fails earlier at the chain and domain-name check; that is the prediction question.")),
        tx({}, 't', T('مواصفة TLS 1.3 اليوم الوثيقة RFC 9846 (يوليو 2026) بعد RFC 8446، والبروتوكول نفسه لم يتغيّر، كما في مربع «تدقيق وتحديث» في القسم 5.8.',
                      'The TLS 1.3 specification is now RFC 9846 (July 2026), after RFC 8446; the protocol itself is unchanged, as the update box in Section 5.8 notes.')),
    ]}, 'h', T('الدقّة والحدود', 'Accuracy and limits')),
    tx({'items': [
        tx({}, 't', T('يقابل المشهد الشكل 5.12 في القسم 5.8، والجزء الرابع من النشاط 5.5 (معمل 52 في Crypto-Course)، والمفارقة التربوية «القفل لا يعني أن الموقع آمن».',
                      'The scene corresponds to Figure 5.12 in Section 5.8, the fourth part of Activity 5.5 (Lab 52 in Crypto-Course), and the teaching paradox that the padlock does not mean the site is safe.')),
        tx({}, 't', T('يحلّ المشهد في التطبيق محلّ مخطّط المصافحة السابق، وكان يصف نقل مفتاح الجلسة مشفّراً بمفتاح الخادم العام، أي طريقة الإصدارات السابقة التي حذفها TLS 1.3.',
                      "In the app the scene replaces the earlier handshake diagram, which described sending the session key encrypted with the server's public key: the earlier versions' method that TLS 1.3 removed.")),
    ]}, 'h', T('ما يقابله في الكتاب', 'In the book')),
    tx({'items': [
        tx({}, 't', T('تجمع المصافحة أدوات الفصل الخامس: تبادل Diffie–Hellman والسريّة الأمامية (القسم 5.5)، والتوقيع الرقمي وHMAC (القسم 5.6)، وسلسلة الثقة (القسم 5.7)، والتشفير الموثَّق (القسم 5.4).',
                      'The handshake brings together the tools of Chapter 5: Diffie–Hellman and forward secrecy (Section 5.5), digital signatures and HMAC (Section 5.6), the chain of trust (Section 5.7) and authenticated encryption (Section 5.4).')),
        tx({}, 't', T('هجوم التخفيض في القسم 5.9 يفشل لأنّ نصّ المصافحة كلّه موقَّعٌ ومصادَقٌ عليه. ويعرض الفصل 3 التصيّد بمواقع تحمل قفلاً صحيحاً.',
                      'The downgrade attack in Section 5.9 fails because the whole transcript is signed and authenticated. Chapter 3 covers phishing sites that carry a valid padlock.')),
    ]}, 'h', T('الخيط الناظم', 'The connecting thread')),
    tx({'items': [
        tx({}, 't', T('من المسرد: مصافحة TLS، وطقم الشفرات، وبروتوكول السجلّ، والتشفير الموثَّق، ورمز مصادقة الرسالة (HMAC)، وسلسلة الثقة، والسريّة الأمامية التامة، ودالّة اشتقاق المفاتيح، وهجوم التخفيض، والتوقيع الرقمي، والشهادة الرقمية، وهجوم الوسيط.',
                      'In the glossary: مصافحة TLS (TLS handshake), طقم الشفرات (cipher suite), بروتوكول السجلّ (record protocol), التشفير الموثَّق (authenticated encryption), رمز مصادقة الرسالة (HMAC), سلسلة الثقة (chain of trust), السريّة الأمامية التامة (perfect forward secrecy), دالّة اشتقاق المفاتيح (key derivation function), هجوم التخفيض (downgrade attack), التوقيع الرقمي (digital signature), الشهادة الرقمية (digital certificate) and هجوم الوسيط (man-in-the-middle).')),
        tx({}, 't', T('تبقى أسماء الرسائل بالإنجليزية كما في الكتاب: ClientHello وServerHello وCertificate وCertificateVerify وFinished.',
                      'Message names stay in English as in the book: ClientHello, ServerHello, Certificate, CertificateVerify and Finished.')),
    ]}, 'h', T('المصطلح', 'Terminology')),
]

# ---------------------------------------------------------------- مواضع الحزم في الحركة المخفّفة
# اللافتات فوق السحابة متدرّجة؛ وحين تسير رسالتان في الاتجاه نفسه يُعرض في الصورة الثابتة أهمّهما
for st in D['steps']:
    fl = st['flows']
    for f in fl:
        if f.get('rm') is False: continue
        # الرسائل الواصلة إلى أليس أعرض، فتقف فوق السحابة مباشرةً بعيداً عن قرصها
        two_way = len({tuple(g['p']) for g in fl if g.get('rm') is not False}) == 2
        f['rm'] = 0.5 if f['p'][-1] == 'A' and not two_way else 0.62
    same = [f for f in fl if f.get('rm') is not False]
    if len(same) == 2 and same[0]['p'] == same[1]['p']: same[0]['rm'] = False

# ---------------------------------------------------------------- التحقّق والإخراج
common.check_structure(D)
common.forbid(D, [r'الوحدة', r'\b[Uu]nit\b', 'الباب'])
assert all(st.get('know') and st.get('calc') for st in D['steps'])
common.write_page(HERE, 'مصافحة TLS 1.3 — صفحة المراجعة',
                  {'ar': 'صفحة مراجعة · أساسيات أمن المعلومات', 'en': 'Review page · Fundamentals of Information Security'},
                  [(D, 'مصافحة TLS 1.3 · الشكل 5.12', 'TLS 1.3 handshake · Fig. 5.12')])
print('مشهد المصافحة: %d خطوات، والبنية سليمة. كُتبت الملفّات في %s' % (len(D['steps']), HERE))
