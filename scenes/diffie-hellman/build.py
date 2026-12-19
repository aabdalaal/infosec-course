#!/usr/bin/env python3
"""سكربت بناء مشهدَي Diffie–Hellman لكتاب «أساسيات علم التشفير».

يقرأ بيانات المشهدين الأصليّين، ويطبّق أرقام الكتاب، ويتحقّق من كلّ رقمٍ
يظهر في النصوص والبطاقات، ثمّ يُخرج ملفّات البيانات وصفحة المراجعة.
يتوقّف (assert) عند أوّل رقمٍ يخالف الحساب.
"""
import json, re, os, sys

SRC = os.path.join(os.path.dirname(__file__), 'src')
OUT = os.path.dirname(os.path.abspath(__file__))
p, g = 23, 5
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
UNSUP = {v: k for k, v in zip('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')}


def params(a, b, m):
    A, B, M = pow(g, a, p), pow(g, b, p), pow(g, m, p)
    K = pow(B, a, p); assert K == pow(A, b, p)
    KAM, KBM = pow(M, a, p), pow(M, b, p)
    assert KAM == pow(A, m, p) and KBM == pow(B, m, p)
    return dict(a=a, b=b, m=m, A=A, B=B, M=M, K=K, KAM=KAM, KBM=KBM)


# المثال 8.2 (الباب الثامن) والمثال 12.1 (الباب الثاني عشر) في الكتاب
DH = params(6, 3, 9)      # A=8, B=10, K=6 ؛ مالوري: M=11، 9 مع أليس، 20 مع بوب
MI = params(6, 15, 9)     # A=8, B=19, K=2 ؛ مالوري: M=11، 9 و10 كما في معمل 53
assert (DH['A'], DH['B'], DH['K']) == (8, 10, 6)
assert (MI['A'], MI['B'], MI['K']) == (8, 19, 2)
assert (MI['KAM'], MI['KBM']) == (9, 10)
# لا تتكرّر قيمة مالوري مع أيّ قيمةٍ علنية، ولا يساوي مفتاحٌ منحرف المفتاحَ الصحيح
for P in (DH, MI):
    assert len({P['A'], P['B'], P['M']}) == 3
    assert len({P['K'], P['KAM'], P['KBM']}) == 3


def load(name):
    s = open(os.path.join(SRC, name)).read()
    return json.loads(s[s.index('=') + 1:].strip().rstrip(';'))


def walk(o, fn):
    if isinstance(o, dict):
        for k in list(o): o[k] = walk(o[k], fn)
        return o
    if isinstance(o, list):
        return [walk(v, fn) for v in o]
    return fn(o) if isinstance(o, str) else o


def strings(o, out=None):
    out = [] if out is None else out
    if isinstance(o, dict):
        for v in o.values(): strings(v, out)
    elif isinstance(o, list):
        for v in o: strings(v, out)
    elif isinstance(o, str):
        out.append(o)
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
    return d


def cells(d, mapping):
    """استبدال خلايا جدول المعرفة كاملةً (لا أجزاءها)."""
    for st in d['steps']:
        for r in (st.get('know') or {}).get('rows', []):
            r['c'] = [mapping.get(c, c) if isinstance(c, str) else c for c in r['c']]


# ---------------------------------------------------------------- التحقّق
EXP = re.compile(r'(\d+)(?:\^\{(\d+)\}|\^(\d+)|([⁰¹²³⁴⁵⁶⁷⁸⁹]+))\s*mod\s*23\s*=\s*(\d+)')
NAMED = re.compile(r'(?<![\w^])(?<!× )(K₁|K₂|[abmABMKpg]) *= *(\d+)\b(?![\^\d]| *[،,] *\d)')


def verify(d, P, forbid):
    allowed = {'a': {P['a']}, 'b': {P['b']}, 'm': {P['m']}, 'A': {P['A']}, 'B': {P['B']}, 'M': {P['M']},
               'K₁': {P['KAM']}, 'K₂': {P['KBM']}, 'K': {P['K'], P['KAM'], P['KBM']}, 'p': {23}, 'g': {5}}
    n_exp = n_named = 0
    for s in strings(d):
        for mt in EXP.finditer(s):
            base, e = int(mt.group(1)), mt.group(2) or mt.group(3) or ''.join(UNSUP[c] for c in mt.group(4))
            assert pow(base, int(e), p) == int(mt.group(5)), 'حسابٌ خاطئ: %s  في: %s' % (mt.group(0), s)
            n_exp += 1
        for mt in NAMED.finditer(s):
            assert int(mt.group(2)) in allowed[mt.group(1)], 'قيمةٌ خاطئة: %s  في: %s' % (mt.group(0), s)
            n_named += 1
        for mt in re.finditer(r'a × b = (\d+)', s):
            assert int(mt.group(1)) == P['a'] * P['b'], s
        for f in forbid:
            assert not re.search(f, s), 'بقيّةٌ من الأرقام القديمة (%s) في: %s' % (f, s)
    # أسماء الشارات ونصوصها
    pills = d['pills']
    for key, want in [('a', 'a = %d' % P['a']), ('b', 'b = %d' % P['b']), ('A', 'A = %d' % P['A']), ('B', 'B = %d' % P['B']),
                      ('KA', 'K = %d' % P['K']), ('KB', 'K = %d' % P['K']), ('KAM', 'K = %d' % P['KAM']), ('KBM', 'K = %d' % P['KBM']),
                      ('m', 'm = %d' % P['m']), ('Mv', 'M = %d' % P['M']), ('K1', 'K₁ = %d' % P['KAM']), ('K2', 'K₂ = %d' % P['KBM'])]:
        if key in pills: assert pills[key]['t'] == want, (key, pills[key]['t'], want)
    # الشارات المذكورة في الخطوات موجودة
    for st in d['steps']:
        for b in st.get('badges', []): assert b in pills or b in ('clock', 'full', 'noack', 'okA', 'cookie'), b
        for b in st.get('at', {}): assert b in pills, b
    return n_exp, n_named


def rename_pills(d, ren):
    d['pills'] = {ren.get(k, k): v for k, v in d['pills'].items()}
    for st in d['steps']:
        if 'badges' in st: st['badges'] = [ren.get(b, b) for b in st['badges']]
        if 'at' in st: st['at'] = {ren.get(k, k): v for k, v in st['at'].items()}


def item(sec_h, ar, en):
    return {'t': ar, 't_en': en}


# ================================================================ مشهد التبادل (الباب الثامن)
dh = load('dh.js')
dh['id'] = 'dh_ch8'; dh['tint'] = True
rename_pills(dh, {'KA6': 'KAM', 'KB5': 'KBM'})
P = DH
replace_all(dh, [
    # مالوري أوّلاً، لأنّ قيمتها القديمة 10 هي قيمة بوب الجديدة
    ('m = 3', 'm = %d' % P['m']),
    ('M = 10', 'M = %d' % P['M']),
    ('10^6 mod 23 = 6', '%d^6 mod 23 = %d' % (P['M'], P['KAM'])),
    ('A^m = 8^3 mod 23 = 6', 'A^m = 8^%d mod 23 = %d' % (P['m'], P['KAM'])),
    ('B^m = 19^3 mod 23 = 5', 'B^m = %d^%d mod 23 = %d' % (P['B'], P['m'], P['KBM'])),
    ('10^{15} mod 23 = 5', '%d^%d mod 23 = %d' % (P['M'], P['b'], P['KBM'])),
    ('K₁ = 6', 'K₁ = %d' % P['KAM']), ('K₂ = 5', 'K₂ = %d' % P['KBM']),
    ('+K = 6', '+K = %d' % P['KAM']), ('+K = 5', '+K = %d' % P['KBM']),
    ('6 مع أليس و5 مع بوب', '%d مع أليس و%d مع بوب' % (P['KAM'], P['KBM'])),
    ('6 with Alice, 5 with Bob', '%d with Alice, %d with Bob' % (P['KAM'], P['KBM'])),
    ('مفتاحاً قيمته 6', 'مفتاحاً قيمته %d' % P['KAM']), ('مفتاحاً قيمته 5', 'مفتاحاً قيمته %d' % P['KBM']),
    ('a key of 6', 'a key of %d' % P['KAM']), ('a key of 5', 'a key of %d' % P['KBM']),
    # ثمّ بوب والمفتاح المشترك
    ('b = 15', 'b = %d' % P['b']),
    ('B = 19', 'B = %d' % P['B']),
    ('5^{15} mod 23 = 19', '5^%d mod 23 = %d' % (P['b'], P['B'])),
    ('5¹⁵ mod 23 = 19', '5%s mod 23 = %d' % (str(P['b']).translate(SUP), P['B'])),
    ('19^6 mod 23 = 2', '%d^6 mod 23 = %d' % (P['B'], P['K'])),
    ('19⁶ mod 23 = 2', '%d⁶ mod 23 = %d' % (P['B'], P['K'])),
    ('8^{15} mod 23 = 2', '8^%d mod 23 = %d' % (P['b'], P['K'])),
    ('8¹⁵ mod 23 = 2', '8%s mod 23 = %d' % (str(P['b']).translate(SUP), P['K'])),
    ('5⁹⁰ mod 23 = 2', '5%s mod 23 = %d' % (str(P['a'] * P['b']).translate(SUP), P['K'])),
    ('a × b = 90', 'a × b = %d' % (P['a'] * P['b'])),
    ('(5¹⁵)⁶ و(5⁶)¹⁵ كلاهما 5⁹⁰', '(5³)⁶ و(5⁶)³ كلاهما 5¹⁸'),
    ('(5¹⁵)⁶ and (5⁶)¹⁵ are both 5⁹⁰', '(5³)⁶ and (5⁶)³ are both 5¹⁸'),
    ('لأنّ 19 و8 متقاربان', 'لأنّ 10 و8 متقاربان'),
    ('Because 19 and 8 are close', 'Because 10 and 8 are close'),
    # مصطلح الكتاب للعدد g: المولّد (الجذر البدائي)
    ('وأساسٍ g = 5', 'ومولّدٍ g = 5'), ('a base g = 5', 'a generator g = 5'),
    # إحالات المقرّر الآخر تصير إحالاتٍ إلى أبواب الكتاب
    ('الذي يطرحه أحد تمارين الوحدة', 'الذي تعرضه دراسة الحالة في الباب الثامن ويفصّله الباب الثاني عشر'),
    ("set in one of this unit's exercises", 'covered by the case study in Chapter 8 and detailed in Chapter 12'),
    ('(PKI) في هذه الوحدة', '(PKI) في الباب التاسع'),
    ('(PKI) in this unit', '(PKI) in Chapter 9'),
])
dh['pills']['KA']['t'] = dh['pills']['KB']['t'] = 'K = %d' % P['K']
dh['pills']['KAM']['t'] = 'K = %d' % P['KAM']; dh['pills']['KBM']['t'] = 'K = %d' % P['KBM']
cells(dh, {'*15': '*3', '+*15': '+*3', '19': '10', '+19': '+10', '2': '6', '+2': '+6'})


def relabel(d, mp):
    for st in d['steps']:
        for r in (st.get('calc') or {}).get('rows', []) + (st.get('know') or {}).get('rows', []):
            for k in ('k', 'k_en'):
                if r.get(k) in mp: r[k] = mp[r[k]]


relabel(dh, {'الأساس': 'المولّد', 'base': 'generator', 'Base': 'Generator'})
s1 = dh['steps'][1]['predict']
s1['why'] = ('يكفي كلّاً منهما سرّه وما يصله علناً من الآخر: ترفع أليس B إلى a، ويرفع بوب A إلى b، '
             'فيلتقيان عند gᵃᵇ. الخطوتان التاليتان تُريانك ذلك بالأرقام.')
s1['why_en'] = ('Each needs only their own secret and what the other sends in the open: Alice raises B to a, '
                'Bob raises A to b, and both meet at gᵃᵇ. The next two steps show it with numbers.')
dh['notes'] = [
    {'h': 'الدقّة والحدود', 'h_en': 'Accuracy and limits', 'items': [
        item(0, 'الأرقام من المثال 8.2 في الباب الثامن: p = 23، g = 5، a = 6، b = 3، فينتج A = 8 وB = 10 وK = 6. '
                'أمّا سرّ مالوري m = 9 في الخطوة الأخيرة فمن اختيار المشهد، وهو سرّها نفسه في مشهد هجوم الوسيط؛ '
                'ويختلف مفتاحها مع بوب هنا (20) لأنّ سرّ بوب في المثال 8.2 غيره في المثال 12.1. وكلّ الحسابات متحقَّقٌ منها برمجياً.',
                'The numbers come from Example 8.2 in Chapter 8: p = 23, g = 5, a = 6, b = 3, giving A = 8, B = 10 and K = 6. '
                "Mallory's secret m = 9 in the last step is the scene's own choice, the same as in the man-in-the-middle scene; "
                "her key with Bob differs here (20) because Bob's secret in Example 8.2 differs from Example 12.1. Every calculation has been checked in code."),
        item(0, 'يتساوى في هذا المثال المفتاح K = 6 وسرّ أليس a = 6 مصادفةً، ولا علاقة بينهما.',
                "In this example the key K = 6 happens to equal Alice's secret a = 6; the two are unrelated."),
        item(0, 'الأرقام الصغيرة للتعليم فقط. في الاستعمال الحقيقيّ يكون p عدداً أوّلياً طوله 2048 بتاً على الأقلّ، أو تُستعمَل المنحنيات الإهليجية (ECC) بمفاتيح أقصر وقوّةٍ مماثلة.',
                'Small numbers are for teaching only. In real use p is a prime of at least 2048 bits, or elliptic curves (ECC) are used, with shorter keys of similar strength.'),
        item(0, 'تختار البروتوكولات الحديثة سرّين جديدين لكلّ جلسة ثمّ تمحوهما، فلا يكشف تسرّبُ مفتاحٍ خاصٍّ لاحقاً جلساتٍ مضت.',
                'Modern protocols pick fresh secrets for every session and then erase them, so a private key leaked later does not expose past sessions.'),
        item(0, 'لا يُستعمَل K نفسه مفتاحاً مباشرة؛ تُشتقّ منه مفاتيح الجلسة بحسابٍ يقوم على دالّة الاختزال، ومنها مفتاح AES في الخطوة السادسة.',
                'K itself is not used directly as a key; the session keys, including the AES key in step 6, are derived from it by a calculation built on a hash function.'),
    ]},
    {'h': 'ما يقابله في الكتاب', 'h_en': 'In the book', 'items': [
        item(0, 'يقابل المشهد الشكل 8.1 والمثال 8.2 في الباب الثامن. والخطوة الأخيرة تقابل دراسة الحالة «ثغرة ديفي-هيلمان التقليدي» في الباب نفسه، ويفصّلها الشكل 12.1 في الباب الثاني عشر.',
                'The scene corresponds to Figure 8.1 and Example 8.2 in Chapter 8. Its last step matches the Chapter 8 case study on the classic Diffie–Hellman weakness, detailed in Figure 12.1 in Chapter 12.'),
    ]},
    {'h': 'الخيط الناظم', 'h_en': 'The connecting thread', 'items': [
        item(0, 'معضلة توزيع المفاتيح، أي الحاجة إلى قناةٍ آمنة لتأسيس قناةٍ آمنة، يكسرها Diffie–Hellman. ثمّ يبني عليه الباب الثاني عشر مصافحة TLS 1.3 (الشكل 12.2)، ويضيف التوقيع للمصادقة.',
                'The key distribution dilemma, needing a secure channel to set up a secure channel, is broken by Diffie–Hellman. Chapter 12 then builds the TLS 1.3 handshake on it (Figure 12.2) and adds signatures for authentication.'),
        item(0, 'هجوم الوسيط في الخطوة الأخيرة هو ما يجعل البنية التحتية للمفتاح العام (PKI) في الباب التاسع والشهادات الرقمية شرطاً لا ترفاً.',
                'The man-in-the-middle attack in the last step is what makes public key infrastructure (PKI, Chapter 9) and digital certificates a necessity rather than a luxury.'),
    ]},
    {'h': 'المصطلح', 'h_en': 'Terminology', 'items': [
        item(0, 'من المسرد: تبادل مفاتيح Diffie–Hellman، وعمليّة الباقي، واللوغاريتم المنفصل، ومفتاح الجلسة، والتشفير المتناظر، والنصّ المشفَّر، والتنصّت السلبي، وهجوم الوسيط، والمفتاح العام، والمفتاح الخاص، والتوقيع الرقمي، والشهادة الرقمية، وسلطة التصديق، والبنية التحتية للمفتاح العام (PKI).',
                'In the glossary: تبادل مفاتيح Diffie–Hellman (Diffie–Hellman key exchange), عمليّة الباقي (modulo), اللوغاريتم المنفصل (discrete logarithm), مفتاح الجلسة (session key), التشفير المتناظر (symmetric encryption), النصّ المشفَّر (ciphertext), التنصّت السلبي (passive sniffing), هجوم الوسيط (man-in-the-middle), المفتاح العام/الخاص (public/private key), التوقيع الرقمي (digital signature), الشهادة الرقمية (digital certificate), سلطة التصديق (certificate authority) and PKI.'),
        item(0, 'العدد الأوّليّ (Prime) والسرّ المشترك (Shared Secret) والمولّد (Generator) ليست في المسرد. ويسمّي الكتاب g «جذراً بدائياً» و«مولّداً»، ويسمّي اللوغاريتم المنفصل «اللوغاريتم المتقطّع»، وهجوم الوسيط «هجوم الرجل في الوسط»؛ والمشهد يتبع المسرد.',
                'Prime (العدد الأوّليّ), shared secret (السرّ المشترك) and generator (المولّد) are not in the glossary. The book calls g a primitive root and a generator, the discrete logarithm «اللوغاريتم المتقطّع», and the man-in-the-middle attack «هجوم الرجل في الوسط»; the scene follows the glossary.'),
    ]},
]

# ================================================================ مشهد هجوم الوسيط (الباب الثاني عشر)
mi = load('mitm.js')
mi['id'] = 'mitm_ch12'; mi['tint'] = True
rename_pills(mi, {'KA6': 'KAM', 'KB5': 'KBM'})
P = MI
replace_all(mi, [
    ('m = 3', 'm = %d' % P['m']),
    ('M = 10', 'M = %d' % P['M']),
    ('5^3 mod 23 = 10', '5^%d mod 23 = %d' % (P['m'], P['M'])),
    ('5³ mod 23 = 10', '5⁹ mod 23 = %d' % P['M']),
    ('10^6 mod 23 = 6', '%d^6 mod 23 = %d' % (P['M'], P['KAM'])),
    ('8^3 mod 23 = 6', '8^%d mod 23 = %d' % (P['m'], P['KAM'])),
    ('19^3 mod 23 = 5', '19^%d mod 23 = %d' % (P['m'], P['KBM'])),
    ('10^{15} mod 23 = 5', '%d^{15} mod 23 = %d' % (P['M'], P['KBM'])),
    ('الرقم 10 نفسه هو 5³ mod 23', 'الرقم 11 نفسه هو 5⁹ mod 23'),
    ('so 10 is itself 5³ mod 23', 'so 11 is itself 5⁹ mod 23'),
    ('لأنّ 10 ليست من قوى 5', 'لأنّ 11 ليست من قوى 5'), ('10 is not a power of 5', '11 is not a power of 5'),
    ('لا يصلح للرقم 10', 'لا يصلح للرقم 11'), ('does not fit 10', 'does not fit 11'),
    ('توقيع بوب على 10', 'توقيع بوب على 11'), ('signature by Bob on 10', 'signature by Bob on 11'),
    ('K₁ = 6', 'K₁ = %d' % P['KAM']), ('K₂ = 5', 'K₂ = %d' % P['KBM']),
    ('+K = 6', '+K = %d' % P['KAM']), ('+K = 5', '+K = %d' % P['KBM']),
    ('فتحصل على 6', 'فتحصل على %d' % P['KAM']), ('فيحصل على 5', 'فيحصل على %d' % P['KBM']),
    ('بالمفتاح 6', 'بالمفتاح %d' % P['KAM']), ('بالمفتاح 5', 'بالمفتاح %d' % P['KBM']),
    ('and gets 6', 'and gets %d' % P['KAM']), ('and gets 5', 'and gets %d' % P['KBM']),
    ('with key 6', 'with key %d' % P['KAM']), ('with key 5', 'with key %d' % P['KBM']),
    ('تبادلٌ كما في مشهد Diffie–Hellman', 'تبادلٌ بأرقام المثال 12.1 في الكتاب'),
    ('an exchange as in the Diffie–Hellman scene', "an exchange with the numbers of the book's Example 12.1"),
])
mi['pills']['KAM']['t'] = 'K = %d' % P['KAM']; mi['pills']['KBM']['t'] = 'K = %d' % P['KBM']
mi['notes'] = [
    {'h': 'الدقّة والحدود', 'h_en': 'Accuracy and limits', 'items': [
        item(0, 'الأرقام من المثال 12.1 في الباب الثاني عشر: p = 23، g = 5، a = 6، b = 15، فينتج A = 8 وB = 19 وK = 2. '
                'أمّا سرّ مالوري m = 9 فمن اختيار المشهد، اختير لأنّه يعطي المفتاحين اللذين يعرضهما معمل 53 في التطبيق: 9 مع أليس و10 مع بوب. وكلّ الحسابات متحقَّقٌ منها برمجياً.',
                "The numbers come from Example 12.1 in Chapter 12: p = 23, g = 5, a = 6, b = 15, giving A = 8, B = 19 and K = 2. "
                "Mallory's secret m = 9 is the scene's own choice, picked because it gives the two keys shown in Lab 53 of the app: 9 with Alice and 10 with Bob. Every calculation has been checked in code."),
        item(0, 'يعالج الكتاب الهجوم ببروتوكول المحطة إلى المحطة (STS)، وفيه يوقّع الطرفان كلاهما على الإسهامين معاً. والمشهد يكتفي بتوقيع بوب ليبقى في خمس خطوات.',
                'The book counters the attack with the Station-to-Station protocol (STS), in which both parties sign both contributions. The scene shows only Bob signing, to stay within five steps.'),
        item(0, 'في TLS لا يوقّع الخادم قيمته وحدها، بل سجلّ المصافحة كلّه، وفيه أرقامٌ عشوائية جديدة من الطرفين؛ فلا يصلح توقيعٌ قديم لجلسةٍ جديدة.',
                'In TLS the server signs not just its value but the whole handshake record, which includes fresh random values from both sides, so an old signature cannot be reused in a new session.'),
        item(0, 'يصادق المشهد بوب وحده، كما يحدث عادةً على الويب حيث يثبت الخادم هويّته للمتصفّح؛ أمّا هويّة المستخدم فتُثبت لاحقاً بكلمة مرور أو بشهادةٍ للعميل.',
                'The scene authenticates Bob only, as usually happens on the web, where the server proves its identity to the browser; the user\'s identity is proven later, with a password or a client certificate.'),
        item(0, 'كيف تصل مالوري إلى منتصف الطريق خارج نطاق هذا المشهد؛ المهمّ أنّ التبادل غير الموقَّع لا يكشفها.',
                'How Mallory gets into the middle of the path is outside the scope of this scene; what matters is that an unsigned exchange cannot reveal her.'),
    ]},
    {'h': 'ما يقابله في الكتاب', 'h_en': 'In the book', 'items': [
        item(0, 'يقابل المشهد الشكل 12.1 في الباب الثاني عشر ومعمل 53 في التطبيق. وأرقامه غير أرقام مشهد تبادل Diffie–Hellman، لأنّ الكتاب يستعمل المثال 8.2 في الباب الثامن والمثال 12.1 في الباب الثاني عشر.',
                'The scene corresponds to Figure 12.1 in Chapter 12 and to Lab 53 in the app. Its numbers differ from the Diffie–Hellman exchange scene because the book uses Example 8.2 in Chapter 8 and Example 12.1 in Chapter 12.'),
    ]},
    {'h': 'الخيط الناظم', 'h_en': 'The connecting thread', 'items': [
        item(0, 'هذا المشهد تتمّةٌ لمشهد تبادل مفاتيح Diffie–Hellman، ويمهّد لمصافحة TLS 1.3 (الشكل 12.2) التي تجمع التبادل والتوقيع والشهادة في رسائل قليلة.',
                'This scene continues the Diffie–Hellman key exchange scene and leads into the TLS 1.3 handshake (Figure 12.2), which combines the exchange, the signature and the certificate in a few messages.'),
        item(0, 'يقوم التوقيع الرقمي على دالّة الاختزال والمفتاح الخاص، وتأتي الثقة بالمفتاح العام من البنية التحتية للمفتاح العام (PKI) في الباب التاسع.',
                'The digital signature rests on a hash function and the private key; trust in the public key comes from public key infrastructure (PKI), covered in Chapter 9.'),
    ]},
    {'h': 'المصطلح', 'h_en': 'Terminology', 'items': [
        item(0, 'من المسرد: هجوم الوسيط، والتوقيع الرقمي، والشهادة الرقميّة، وسلطة التصديق (CA)، والمصادقة، والمفتاح العام، والمفتاح الخاص، والسريّة، والسلامة، والتوافر، وحجب الخدمة.',
                'In the glossary: هجوم الوسيط (man-in-the-middle), التوقيع الرقمي (digital signature), الشهادة الرقميّة (digital certificate), سلطة التصديق (certificate authority), المصادقة (authentication), المفتاح العام/الخاص (public/private key), السريّة/السلامة/التوافر (confidentiality, integrity, availability) and حجب الخدمة (denial of service).'),
        item(0, 'يسمّي الكتاب هذا الهجوم «هجوم الرجل في الوسط»، والمشهد يتبع المسرد. وبروتوكول المحطة إلى المحطة (STS) ليس في المسرد.',
                'The book calls this attack «هجوم الرجل في الوسط»; the scene follows the glossary. The Station-to-Station protocol (STS) is not in the glossary.'),
    ]},
]

# ================================================================ مواضع الحزم في الحركة المخفّفة
# تقف لافتات الحزم فوق السحابة مباشرةً، متدرّجةً، بعيداً عن الشخصيات ونصّ السحابة؛
# ونسخ إيف الباهتة لا تُرسم ساكنةً، فما تراه إيف في شارتها وفي جدول المعرفة.
def place(d):
    for st in d['steps']:
        for f in st.get('flows', []):
            p = f['p']
            if p == ['C', 'E']: f['rm'] = False
            elif f.get('rm') is False: continue
            elif f.get('drop'): f['rm'] = 0.6
            elif p == ['M', 'C', 'B'] and any(g['p'] == ['M', 'C', 'A'] for g in st['flows']): f['rm'] = 0.3
            else: f['rm'] = 0.62
place(dh); place(mi)

# ================================================================ التحقّق
n1 = verify(dh, DH, [r'\b(15|19|90)\b', '¹⁵', '⁹⁰', r'\bm = 3\b', 'خلط', 'الوحدة', r'\bUnit\b', 'colour'])
n2 = verify(mi, MI, [r'\bm = 3\b', r'M = 10\b', '5³', 'الوحدة', r'\bUnit\b'])
# جدول المعرفة في مشهد التبادل: صفّ المفتاح يطابق K، وصفّ B يطابق B
for st in dh['steps']:
    for r in (st.get('know') or {}).get('rows', []):
        if r.get('s') == 'B': assert all(c is None or c.lstrip('+') == str(DH['B']) for c in r['c']), r
        if r.get('s') == 'b': assert all(c is None or c.lstrip('+*') == str(DH['b']) for c in r['c']), r
        if r.get('s') == 'K': assert all(c in (None, '?') or c.lstrip('+') == str(DH['K']) for c in r['c']), r
print('مشهد التبادل: %d حساباً و%d قيمةً مسمّاة، كلّها صحيحة' % n1)
print('مشهد الوسيط: %d حساباً و%d قيمةً مسمّاة، كلّها صحيحة' % n2)

# ================================================================ الإخراج
os.makedirs(OUT, exist_ok=True)
data = {}
for d in (dh, mi):
    js = 'SCENES.%s = %s;\n' % (d['id'], json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    open(os.path.join(OUT, 'scene_data_%s.js' % d['id']), 'w').write(js); data[d['id']] = js
engine = open(os.path.join(SRC, 'scene_engine.js')).read()
css = open(os.path.join(SRC, 'scene_css.css')).read()
open(os.path.join(OUT, 'scene_engine.js'), 'w').write(engine)
open(os.path.join(OUT, 'scene_css.css'), 'w').write(css)
page = open(os.path.join(SRC, 'review_template.html')).read()
page = page.replace('/*CSS*/', css).replace('/*ENGINE*/', engine).replace('/*DATA*/', data['dh_ch8'] + data['mitm_ch12'])
open(os.path.join(OUT, 'index.html'), 'w').write(page)
print('كُتبت الملفّات في', OUT)
