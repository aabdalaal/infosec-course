#!/usr/bin/env python3
"""سكربت بناء مشهدَي Diffie–Hellman لكتاب «أساسيات أمن المعلومات» (الفصل الخامس، القسم 5.5).

يقرأ بيانات المشهدين الأصليّين من src/، ويطبّق أرقام الكتاب وإحالاته، ويتحقّق من كلّ
حسابٍ وكلّ قيمةٍ مسمّاة في النصوص والبطاقات، ثمّ يكتب ملفّات البيانات وصفحة المراجعة
في هذا المجلّد. يتوقّف (assert) عند أوّل رقمٍ يخالف الحساب.
"""
import json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, 'src'), HERE
p, g = 23, 5
UNSUP = {v: k for k, v in zip('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')}


def params(a, b, m):
    A, B, M = pow(g, a, p), pow(g, b, p), pow(g, m, p)
    K = pow(B, a, p); assert K == pow(A, b, p)
    KAM, KBM = pow(M, a, p), pow(M, b, p)
    assert KAM == pow(A, m, p) and KBM == pow(B, m, p)
    return dict(a=a, b=b, m=m, A=A, B=B, M=M, K=K, KAM=KAM, KBM=KBM)


# القسم 5.5 والشكل 5.6 في الكتاب: p = 23، g = 5، a = 6، b = 15، وسرّ مالوري 13
P = params(6, 15, 13)
assert (P['A'], P['B'], P['K']) == (8, 19, 2)          # «وترى إيف الأعداد 23 و5 و8 و19»، والسرّ 2
assert (P['M'], P['KAM'], P['KBM']) == (21, 18, 7)     # «M = 5¹³ mod 23 = 21»، والمفتاحان 18 و7
assert len({P['A'], P['B'], P['M']}) == 3 and len({P['K'], P['KAM'], P['KBM']}) == 3


def load(name):
    s = open(os.path.join(SRC, name)).read()
    return json.loads(s[s.index('=') + 1:].strip().rstrip(';'))


def walk(o, fn):
    if isinstance(o, dict):
        for k in list(o): o[k] = walk(o[k], fn)
        return o
    if isinstance(o, list): return [walk(v, fn) for v in o]
    return fn(o) if isinstance(o, str) else o


def strings(o, out=None):
    out = [] if out is None else out
    if isinstance(o, dict):
        for v in o.values(): strings(v, out)
    elif isinstance(o, list):
        for v in o: strings(v, out)
    elif isinstance(o, str): out.append(o)
    return out


def replace_all(d, rules):
    """يطبّق القواعد بالترتيب على كلّ نصّ؛ وكلّ قاعدةٍ يجب أن تجد موضعاً واحداً على الأقلّ."""
    for old, new in rules:
        hits = [0]
        def fn(s, old=old, new=new):
            if old in s: hits[0] += s.count(old); return s.replace(old, new)
            return s
        walk(d, fn)
        assert hits[0], 'قاعدة بلا أثر: %r' % old


def rename_pills(d, ren):
    d['pills'] = {ren.get(k, k): v for k, v in d['pills'].items()}
    for st in d['steps']:
        if 'badges' in st: st['badges'] = [ren.get(b, b) for b in st['badges']]
        if 'at' in st: st['at'] = {ren.get(k, k): v for k, v in st['at'].items()}


def item(ar, en): return {'t': ar, 't_en': en}


# ---------------------------------------------------------------- التحقّق
EXP = re.compile(r'(\d+)(?:\^\{(\d+)\}|\^(\d+)|([⁰¹²³⁴⁵⁶⁷⁸⁹]+))\s*mod\s*23\s*=\s*(\d+)')
NAMED = re.compile(r'(?<![\w^])(?<!× )(K₁|K₂|[abmABMKpg]) *= *(\d+)\b(?![\^\d]| *[،,] *\d)')


def verify(d, forbid):
    allowed = {'a': {P['a']}, 'b': {P['b']}, 'm': {P['m']}, 'A': {P['A']}, 'B': {P['B']}, 'M': {P['M']},
               'K₁': {P['KAM']}, 'K₂': {P['KBM']}, 'K': {P['K'], P['KAM'], P['KBM']}, 'p': {23}, 'g': {5}}
    n_exp = n_named = 0
    for s in strings(d):
        for mt in EXP.finditer(s):
            e = mt.group(2) or mt.group(3) or ''.join(UNSUP[c] for c in mt.group(4))
            assert pow(int(mt.group(1)), int(e), p) == int(mt.group(5)), 'حسابٌ خاطئ: %s  في: %s' % (mt.group(0), s)
            n_exp += 1
        for mt in NAMED.finditer(s):
            assert int(mt.group(2)) in allowed[mt.group(1)], 'قيمةٌ خاطئة: %s  في: %s' % (mt.group(0), s)
            n_named += 1
        for mt in re.finditer(r'a × b = (\d+)', s):
            assert int(mt.group(1)) == P['a'] * P['b'], s
        for f in forbid:
            assert not re.search(f, s), 'بقيّةٌ لا تخصّ هذا الكتاب (%s) في: %s' % (f, s)
    want = {'a': 'a = %d' % P['a'], 'b': 'b = %d' % P['b'], 'A': 'A = %d' % P['A'], 'B': 'B = %d' % P['B'],
            'KA': 'K = %d' % P['K'], 'KB': 'K = %d' % P['K'], 'KAM': 'K = %d' % P['KAM'], 'KBM': 'K = %d' % P['KBM'],
            'm': 'm = %d' % P['m'], 'Mv': 'M = %d' % P['M'], 'K1': 'K₁ = %d' % P['KAM'], 'K2': 'K₂ = %d' % P['KBM']}
    for k, v in want.items():
        if k in d['pills']: assert d['pills'][k]['t'] == v, (k, d['pills'][k]['t'], v)
    for st in d['steps']:
        for b in st.get('badges', []) + list(st.get('at', {})): assert b in d['pills'], b
    return n_exp, n_named


# أرقام مالوري في المشهدين الأصليّين (m = 3) تصير أرقام الكتاب (m = 13)
MALLORY = [
    ('m = 3', 'm = 13'),
    ('M = 10', 'M = 21'),
    ('10^6 mod 23 = 6', '21^6 mod 23 = 18'),
    ('8^3 mod 23 = 6', '8^{13} mod 23 = 18'),
    ('19^3 mod 23 = 5', '19^{13} mod 23 = 7'),
    ('10^{15} mod 23 = 5', '21^{15} mod 23 = 7'),
    ('K₁ = 6', 'K₁ = 18'), ('K₂ = 5', 'K₂ = 7'),
    ('+K = 6', '+K = 18'), ('+K = 5', '+K = 7'),
]
FORBID = [r'\bm = 3\b', r'M = 10\b', '5³', 'الوحدة', r'\b[Uu]nit\b', 'خلط', r'\b8\.2\b', r'\b12\.1\b', 'الباب', r'\bChapter (8|9|12)\b']

# ================================================================ مشهد التبادل
dh = load('dh.js')
dh['id'] = 'dh_ch5'; dh['tint'] = True
rename_pills(dh, {'KA6': 'KAM', 'KB5': 'KBM'})
replace_all(dh, MALLORY + [
    ('6 مع أليس و5 مع بوب', '18 مع أليس و7 مع بوب'), ('6 with Alice, 5 with Bob', '18 with Alice, 7 with Bob'),
    ('مفتاحاً قيمته 6', 'مفتاحاً قيمته 18'), ('مفتاحاً قيمته 5', 'مفتاحاً قيمته 7'),
    ('a key of 6', 'a key of 18'), ('a key of 5', 'a key of 7'),
    ('كما في تشبيه خلط الألوان في الكتاب', 'كما في تشبيه مزج الألوان في القسم 5.5'),
    ('يخلط كلٌّ لونه السرّيّ', 'يمزج كلٌّ لونه السرّيّ'),
    ("Like the book's colour-mixing analogy", 'Like the colour-mixing analogy in Section 5.5'),
    ('الذي يطرحه أحد تمارين الوحدة', 'الذي يعرضه الشكل 5.6'),
    ("set in one of this unit's exercises", 'shown in Figure 5.6'),
    ('(PKI) في هذه الوحدة', '(PKI) في القسم 5.7'), ('(PKI) in this unit', '(PKI) in Section 5.7'),
])
dh['notes'] = [
    {'h': 'الدقّة والحدود', 'h_en': 'Accuracy and limits', 'items': [
        item('الأرقام من مثال القسم 5.5 في الكتاب: p = 23، g = 5، a = 6، b = 15، فينتج A = 8 وB = 19 وK = 2. ومنه أيضاً سرّ مالوري في الخطوة الأخيرة: m = 13، فقيمتها M = 21، ومفتاحها 18 مع أليس و7 مع بوب. وكلّ الحسابات متحقَّقٌ منها برمجياً.',
             "The numbers come from the worked example in Section 5.5 of the book: p = 23, g = 5, a = 6, b = 15, giving A = 8, B = 19 and K = 2. Mallory's secret in the last step comes from the same place: m = 13, so her value is M = 21, with key 18 shared with Alice and 7 with Bob. Every calculation has been checked in code."),
        item('الأرقام الصغيرة للتعليم فقط. في الاستعمال الحقيقيّ يكون p عدداً أوّلياً طوله 2048 بتاً على الأقلّ، أو تُستعمَل المنحنيات الإهليجية (ECC) بمفاتيح أقصر وقوّةٍ مماثلة.',
             'Small numbers are for teaching only. In real use p is a prime of at least 2048 bits, or elliptic curves (ECC) are used, with shorter keys of similar strength.'),
        item('تختار البروتوكولات الحديثة سرّين جديدين لكلّ جلسة ثمّ تمحوهما، فلا يكشف تسرّبُ مفتاحٍ خاصٍّ لاحقاً جلساتٍ مضت. وهذه هي السريّة الأمامية التامة في القسم 5.5.',
             'Modern protocols pick fresh secrets for every session and then erase them, so a private key leaked later does not expose past sessions. This is perfect forward secrecy, in Section 5.5.'),
        item('لا يُستعمَل K نفسه مفتاحاً مباشرة؛ تُشتقّ منه مفاتيح الجلسة بحسابٍ يقوم على دالّة الاختزال، ومنها مفتاح AES في الخطوة السادسة.',
             'K itself is not used directly as a key; the session keys, including the AES key in step 6, are derived from it by a calculation built on a hash function.'),
    ]},
    {'h': 'تشبيه مزج الألوان', 'h_en': 'The colour-mixing analogy', 'items': [
        item('اللون الأساسي في تشبيه القسم 5.5 يقابل p وg، واللونان السرّيان يقابلان a وb، والمزيجان المتبادَلان يقابلان A وB، واللون المشترك يقابل K. وكما يعجز المتفرّج عن فصل الألوان بعد مزجها، يتعذّر استخراج a من A: صعوبة اللوغاريتم المنفصل.',
             'In the analogy in Section 5.5 the common colour stands for p and g, the two secret colours for a and b, the exchanged mixtures for A and B, and the shared colour for K. Just as an onlooker cannot separate mixed colours, a cannot be extracted from A: the discrete logarithm problem.'),
    ]},
    {'h': 'ما يقابله في الكتاب', 'h_en': 'In the book', 'items': [
        item('يقابل المشهد القسم الفرعيّ «تبادل مفاتيح Diffie–Hellman، وضعفه أمام هجوم الوسيط ما لم يُصادَق عليه» في القسم 5.5، والشكل 5.6، والنشاط 5.3.',
             'The scene corresponds to the Section 5.5 subsection on Diffie–Hellman key exchange and its weakness to the man-in-the-middle attack without authentication, to Figure 5.6 and to Activity 5.3.'),
    ]},
    {'h': 'الخيط الناظم', 'h_en': 'The connecting thread', 'items': [
        item('معضلة توزيع المفاتيح، أي الحاجة إلى قناةٍ آمنة لتأسيس قناةٍ آمنة، يكسرها Diffie–Hellman. ثمّ تبني عليه مصافحة TLS 1.3 في القسم 5.8، وتضيف التوقيع للمصادقة.',
             'The key distribution dilemma, needing a secure channel to set up a secure channel, is broken by Diffie–Hellman. The TLS 1.3 handshake in Section 5.8 then builds on it and adds signatures for authentication.'),
        item('هجوم الوسيط في الخطوة الأخيرة هو ما يجعل البنية التحتية للمفتاح العام (PKI) والشهادات الرقمية في القسم 5.7 شرطاً لا ترفاً. ويعرض الفصل 3 هجوم الوسيط بين هجمات الشبكات.',
             'The man-in-the-middle attack in the last step is what makes public key infrastructure (PKI) and digital certificates, in Section 5.7, a necessity rather than a luxury. Chapter 3 covers the man-in-the-middle attack among network attacks.'),
    ]},
    {'h': 'المصطلح', 'h_en': 'Terminology', 'items': [
        item('من المسرد: تبادل مفاتيح Diffie–Hellman، وعمليّة الباقي، واللوغاريتم المنفصل، ومفتاح الجلسة، والتشفير المتناظر، والنصّ المشفَّر، والتنصّت السلبي، وهجوم الوسيط، والمفتاح العام، والمفتاح الخاص، والتوقيع الرقمي، والشهادة الرقمية، وسلطة التصديق، والبنية التحتية للمفتاح العام (PKI).',
             'In the glossary: تبادل مفاتيح Diffie–Hellman (Diffie–Hellman key exchange), عمليّة الباقي (modulo), اللوغاريتم المنفصل (discrete logarithm), مفتاح الجلسة (session key), التشفير المتناظر (symmetric encryption), النصّ المشفَّر (ciphertext), التنصّت السلبي (passive sniffing), هجوم الوسيط (man-in-the-middle), المفتاح العام/الخاص (public/private key), التوقيع الرقمي (digital signature), الشهادة الرقمية (digital certificate), سلطة التصديق (certificate authority) and PKI.'),
        item('العدد الأوّليّ (Prime) والسرّ المشترك (Shared Secret) ليسا في المسرد.',
             'Prime (العدد الأوّليّ) and shared secret (السرّ المشترك) are not in the glossary.'),
    ]},
]

# ================================================================ مشهد هجوم الوسيط
mi = load('mitm.js')
mi['id'] = 'mitm_ch5'; mi['tint'] = True
rename_pills(mi, {'KA6': 'KAM', 'KB5': 'KBM'})
replace_all(mi, [
    ('5^3 mod 23 = 10', '5^{13} mod 23 = 21'),
    ('5³ mod 23 = 10', '5¹³ mod 23 = 21'),
    ('الرقم 10 نفسه هو 5³ mod 23', 'الرقم 21 نفسه هو 5¹³ mod 23'), ('so 10 is itself 5³ mod 23', 'so 21 is itself 5¹³ mod 23'),
    ('لأنّ 10 ليست من قوى 5', 'لأنّ 21 ليست من قوى 5'), ('10 is not a power of 5', '21 is not a power of 5'),
    ('لا يصلح للرقم 10', 'لا يصلح للرقم 21'), ('does not fit 10', 'does not fit 21'),
    ('توقيع بوب على 10', 'توقيع بوب على 21'), ('signature by Bob on 10', 'signature by Bob on 21'),
] + MALLORY + [
    ('فتحصل على 6', 'فتحصل على 18'), ('فيحصل على 5', 'فيحصل على 7'),
    ('بالمفتاح 6', 'بالمفتاح 18'), ('بالمفتاح 5', 'بالمفتاح 7'),
    ('and gets 6', 'and gets 18'), ('and gets 5', 'and gets 7'),
    ('with key 6', 'with key 18'), ('with key 5', 'with key 7'),
])
mi['notes'] = [
    {'h': 'الدقّة والحدود', 'h_en': 'Accuracy and limits', 'items': [
        item('الأرقام من مثال القسم 5.5 والشكل 5.6 في الكتاب: p = 23، g = 5، a = 6، b = 15، فينتج A = 8 وB = 19 وK = 2؛ وسرّ مالوري m = 13، فقيمتها M = 21، ومفتاحها 18 مع أليس و7 مع بوب. وكلّ الحسابات متحقَّقٌ منها برمجياً.',
             "The numbers come from the worked example in Section 5.5 and Figure 5.6 of the book: p = 23, g = 5, a = 6, b = 15, giving A = 8, B = 19 and K = 2; Mallory's secret is m = 13, so her value is M = 21, with key 18 shared with Alice and 7 with Bob. Every calculation has been checked in code."),
        item('يجعل الكتاب العلاج أن يوقّع كلّ طرفٍ قيمته بمفتاحه الخاص الطويل الأمد، وأن تثبت شهادةٌ رقمية أنّ المفتاح له. والمشهد يكتفي بتوقيع بوب ليبقى في خمس خطوات، كما يحدث عادةً على الويب حيث يثبت الخادم هويّته للمتصفّح.',
             "The book's cure is for each party to sign its value with its long-term private key, with a digital certificate proving the key is theirs. The scene shows only Bob signing, to stay within five steps, as usually happens on the web, where the server proves its identity to the browser."),
        item('في مصافحة TLS 1.3 لا يوقّع الخادم قيمته وحدها، بل نصّ المصافحة كلّه (القسم 5.8)، وفيه أرقامٌ عشوائية جديدة من الطرفين؛ فلا يصلح توقيعٌ قديم لجلسةٍ جديدة.',
             'In the TLS 1.3 handshake the server signs not just its value but the whole handshake transcript (Section 5.8), which includes fresh random values from both sides, so an old signature cannot be reused in a new session.'),
        item('يعرض معمل 53 في Crypto-Course الهجوم بأرقامٍ لمالوري غير أرقام الكتاب؛ والمشهد يتبع الكتاب.',
             "Lab 53 in Crypto-Course shows the attack with different numbers for Mallory; the scene follows the book."),
        item('كيف تصل مالوري إلى منتصف الطريق خارج نطاق هذا المشهد، ويعرضه الفصل 3 بين هجمات الشبكات؛ المهمّ هنا أنّ التبادل غير الموقَّع لا يكشفها.',
             'How Mallory gets into the middle of the path is outside the scope of this scene and is covered among network attacks in Chapter 3; what matters here is that an unsigned exchange cannot reveal her.'),
    ]},
    {'h': 'ما يقابله في الكتاب', 'h_en': 'In the book', 'items': [
        item('يقابل المشهد الشكل 5.6 في القسم 5.5، والجزء الثاني من النشاط 5.3، والمفارقة التربوية «أن تنشر مفتاحك لتحفظ سرّك».',
             'The scene corresponds to Figure 5.6 in Section 5.5, the second part of Activity 5.3, and the teaching paradox box on publishing your key to keep your secret.'),
    ]},
    {'h': 'الخيط الناظم', 'h_en': 'The connecting thread', 'items': [
        item('هذا المشهد تتمّةٌ لمشهد تبادل مفاتيح Diffie–Hellman، ويمهّد لمصافحة TLS 1.3 في القسم 5.8 التي تجمع التبادل والتوقيع والشهادة في رسائل قليلة.',
             'This scene continues the Diffie–Hellman key exchange scene and leads into the TLS 1.3 handshake in Section 5.8, which combines the exchange, the signature and the certificate in a few messages.'),
        item('يقوم التوقيع الرقمي على دالّة الاختزال والمفتاح الخاص (القسم 5.6)، وتأتي الثقة بالمفتاح العام من البنية التحتية للمفتاح العام (PKI) في القسم 5.7.',
             'The digital signature rests on a hash function and the private key (Section 5.6); trust in the public key comes from public key infrastructure (PKI), in Section 5.7.'),
    ]},
    {'h': 'المصطلح', 'h_en': 'Terminology', 'items': [
        item('من المسرد: هجوم الوسيط، والتوقيع الرقمي، والشهادة الرقميّة، وسلطة التصديق (CA)، والمصادقة، والمفتاح العام، والمفتاح الخاص، والسريّة، والسلامة، والتوافر، وحجب الخدمة.',
             'In the glossary: هجوم الوسيط (man-in-the-middle), التوقيع الرقمي (digital signature), الشهادة الرقميّة (digital certificate), سلطة التصديق (certificate authority), المصادقة (authentication), المفتاح العام/الخاص (public/private key), السريّة/السلامة/التوافر (confidentiality, integrity, availability) and حجب الخدمة (denial of service).'),
    ]},
]
# الخطوة الرابعة على نصّ الكتاب: يوقّع كلّ طرفٍ قيمته (القسم 5.5)، لا بوب وحده
st = mi['steps'][3]
st['flows'][0]['sg'] = True
mi['pills']['okB'] = {'at': [120, 292], 't': 'توقيع أليس صالح', 't_en': "Alice's signature checks out", 'ltr': False, 'ico': 'ok', 'tone': 'green'}
st['badges'] = [b for b in st['badges'] if b != 'cert'] + ['okB']
st['at']['okB'] = {'f': 0}
st['pulses'] = [{'h': 'A', 't': 0.1, 'c': 'teal'}, {'h': 'B', 't': 2.1, 'c': 'teal'},
                {'h': 'B', 't': {'f': 0}, 'c': 'green'}, {'h': 'A', 't': {'f': 1}, 'c': 'green'}]
st['state'] = [{'k': 'A وB', 'k_en': 'A and B', 'v': 'موقَّعتان من صاحبيهما', 'v_en': 'signed by their owners', 't': 'ok'},
               {'k': 'المفاتيح العامة', 'k_en': 'Public keys', 'v': 'من الشهادتين', 'v_en': 'from the two certificates', 't': 'ok'}]
st['calc']['rows'] = [
    {'who': 'A', 'x': 'توقّع A = 8 بمفتاحها الخاص', 'x_en': 'signs A = 8 with her private key'},
    {'who': 'B', 'x': 'يوقّع B = 19 بمفتاحه الخاص', 'x_en': 'signs B = 19 with his private key'},
    {'k': 'التحقّق', 'k_en': 'Checking', 'x': 'يتحقّق كلٌّ من توقيع الآخر بمفتاحه العام', 'x_en': "each checks the other's signature with the other's public key"},
    {'k': 'مصدر الثقة', 'k_en': 'Source of trust', 'x': 'شهادتان رقميّتان وقّعتهما سلطة تصديق يثق بها الطرفان', 'x_en': 'two digital certificates, signed by a certificate authority both parties trust'}]
st['caption'] = ('العلاج أن يُصادَق على التبادل نفسه. يوقّع كلّ طرفٍ قيمته بمفتاحه الخاص الطويل الأمد، ويرسل معها شهادته الرقميّة '
                 'التي وقّعتها سلطة تصديق يثق بها الآخر. تتحقّق أليس من توقيع بوب بمفتاحه العام المأخوذ من شهادته، فتعرف أنّ B = 19 '
                 'خرجت من بوب ولم تُبدَّل في الطريق، ويتحقّق بوب من A = 8 بالطريقة نفسها.')
st['caption_en'] = ('The cure is to authenticate the exchange itself. Each party signs its value with its long-term private key and sends '
                    'its digital certificate with it, signed by a certificate authority the other trusts. Alice checks Bob\'s signature with '
                    'the public key from his certificate, so she knows B = 19 came from Bob and was not swapped on the way, and Bob checks A = 8 the same way.')
mi['notes'][0]['items'][1] = item(
    'يتبع المشهد الكتاب: يوقّع كلّ طرفٍ قيمته. ويُظهر محاولة مالوري في الخطوة الأخيرة على جهة أليس وحدها، والجهة الأخرى مثلها: فهي لا تستطيع التوقيع باسم أليس أمام بوب أيضاً.',
    "The scene follows the book: each party signs its value. The last step shows Mallory's attempt on Alice's side only; the other side is the same, as she cannot sign as Alice to Bob either.")
mi['notes'][0]['items'][2] = item(
    'في مصافحة TLS 1.3 يوقّع الخادم نصّ المصافحة كلّه (القسم 5.8)، وفيه أرقامٌ عشوائية جديدة من الطرفين، فلا يصلح توقيعٌ قديم لجلسةٍ جديدة. وعلى الويب يوقّع الخادم وحده عادةً، وتُثبت هويّة المستخدم لاحقاً بكلمة مرور أو بشهادة عميلٍ اختيارية.',
    'In the TLS 1.3 handshake the server signs the whole handshake transcript (Section 5.8), which includes fresh random values from both sides, so an old signature cannot be reused in a new session. On the web usually only the server signs; the user\'s identity is proven later, with a password or an optional client certificate.')

for d in (dh, mi):
    pl = d['pills']
    pl['KAM']['t'] = 'K = %d' % P['KAM']; pl['KBM']['t'] = 'K = %d' % P['KBM']


# ================================================================ مواضع الحزم في الحركة المخفّفة
# تقف لافتات الحزم فوق السحابة مباشرةً، متدرّجةً، بعيداً عن الشخصيات ونصّ السحابة؛
# ونسخ إيف الباهتة لا تُرسم ساكنةً، فما تراه إيف في شارتها وفي جدول المعرفة.
def place(d):
    for st in d['steps']:
        for f in st.get('flows', []):
            pth = f['p']
            if pth == ['C', 'E']: f['rm'] = False
            elif f.get('rm') is False: continue
            elif f.get('drop'): f['rm'] = 0.6
            elif pth == ['M', 'C', 'B'] and any(x['p'] == ['M', 'C', 'A'] for x in st['flows']): f['rm'] = 0.35
            elif pth == ['M', 'C', 'A']: f['rm'] = 0.65
            else: f['rm'] = 0.62


place(dh); place(mi)

# ================================================================ التحقّق
n1, n2 = verify(dh, FORBID), verify(mi, FORBID)
for st in dh['steps']:
    for r in (st.get('know') or {}).get('rows', []):
        if r.get('s') == 'K': assert all(c in (None, '?') or c.lstrip('+') == str(P['K']) for c in r['c']), r
print('مشهد التبادل: %d حساباً و%d قيمةً مسمّاة، كلّها صحيحة' % n1)
assert 'okB' in mi['pills'] and mi['steps'][3]['flows'][0].get('sg')
print('مشهد الوسيط: %d حساباً و%d قيمةً مسمّاة، كلّها صحيحة' % n2)

# ================================================================ الإخراج
data = {}
for d in (dh, mi):
    js = 'SCENES.%s = %s;\n' % (d['id'], json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    open(os.path.join(OUT, 'scene_data_%s.js' % d['id']), 'w').write(js); data[d['id']] = js
engine = open(os.path.join(SRC, 'scene_engine.js')).read()
css = open(os.path.join(SRC, 'scene_css.css')).read()
open(os.path.join(OUT, 'scene_engine.js'), 'w').write(engine)
open(os.path.join(OUT, 'scene_css.css'), 'w').write(css)
page = open(os.path.join(SRC, 'review_template.html')).read()
page = page.replace('/*CSS*/', css).replace('/*ENGINE*/', engine).replace('/*DATA*/', data['dh_ch5'] + data['mitm_ch5'])
open(os.path.join(OUT, 'index.html'), 'w').write(page)
print('كُتبت الملفّات في', OUT)
