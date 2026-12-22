#!/usr/bin/env python3
"""يبني التطبيق من المحتوى: index.html وsw.js ورموز QR والروابط القصيرة.

usage:  python3 tools/build.py            build; warn about Arabic items changed since the English was reviewed
        python3 tools/build.py --accept   build and mark the English files as reviewed against the current Arabic
inputs:
  src/template.html        محرّك التطبيق (الشاشات والاختبارات والمعامل) بعلامات /*@@NAME@@*/
  src/labs.js              محرّك معامل التصنيف والترتيب والحاسبات
  content/config.json      رقم النسخة والمستودع والموقع
  content/ar/chNN.json     ما يُقتبس من الكتاب بالعربية (يولّده tools/extract_book.py من نص الفصل)
  content/en/chNN.json     الترجمة الإنجليزية واختيارات التطبيق (المربعات والبطاقات والمعامل)
  content/sims.js          محاكيات الطرفية
outputs:
  index.html  sw.js  version.json  qr/lab-NN.svg|png  l/NN/index.html  qr/fig-CC-NN.svg|png  l/C.N/index.html  docs/سجل-المعامل.md  content/en/reviewed.json
"""
import datetime
import hashlib
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(ROOT, *p)


def load(p):
    return json.load(open(J(p), encoding='utf-8'))


CFG = load('content/config.json')
FINGERPRINTS = {}
SITE = CFG['site'].rstrip('/') + '/'
BUILT = datetime.date.today().isoformat()
N_CH = 11

# ------------------------------------------------------------------ text helpers
def esc(t):
    return html.escape(t or '', quote=False)


def plain(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t or '')
    t = re.sub(r'`([^`]+)`', r'\1', t)
    return t.strip()


def rich(t):
    t = esc(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    return t


def md_block(para):
    """One Markdown block from the book → (is_html_block, html)."""
    lines = [l for l in para.split('\n') if l.strip()]
    if lines and all(re.match(r'^\s*[-*]\s+', l) for l in lines):
        return True, '<ul>' + ''.join('<li>' + rich(re.sub(r'^\s*[-*]\s+', '', l)) + '</li>' for l in lines) + '</ul>'
    if lines and all(re.match(r'^\s*\d+[.)]\s+', l) for l in lines):
        return True, '<ol>' + ''.join('<li>' + rich(re.sub(r'^\s*\d+[.)]\s+', '', l)) + '</li>' for l in lines) + '</ol>'
    if lines and all(l.strip().startswith('|') for l in lines):
        rows = []
        for l in lines:
            cells = [c.strip() for c in l.strip().strip('|').split('|')]
            if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c):
                continue
            rows.append(cells)
        h = '<table>' + ''.join('<tr>' + ''.join(('<th>' if i == 0 else '<td>') + rich(c) + ('</th>' if i == 0 else '</td>') for c in r) + '</tr>' for i, r in enumerate(rows)) + '</table>'
        return True, h
    return False, rich(para).replace('\n', '<br>')


def has_latin(t):
    return bool(re.search(r'[A-Za-z]', t or ''))


# ------------------------------------------------------------------ fixed labels
PARTS = [
    {'first': 0, 'k_ar': 'الجزء الأول', 'k_en': 'Part I', 'ar': 'الأسس والتهديدات والأخطار', 'en': 'Foundations, Threats and Risks'},
    {'first': 4, 'k_ar': 'الجزء الثاني', 'k_en': 'Part II', 'ar': 'التدابير التقنية', 'en': 'Technical Controls'},
    {'first': 8, 'k_ar': 'الجزء الثالث', 'k_en': 'Part III', 'ar': 'العمليات والاستجابة والامتثال', 'en': 'Operations, Response and Compliance'},
]
BOX_LABEL = {
    'pivot': ('🎯 النقطة المحورية', '🎯 Pivotal point', 'cb-pivot'),
    'paradox': ('🔄 مفارقة تربوية', '🔄 Teaching paradox', 'cb-paradox'),
    'rule': ('⛔ قاعدة لا تُخالَف', '⛔ A rule never to break', 'cb-rule'),
}
CASE_HEAD_EN = [
    ('الخلفية', 'Background: was the event an incident?'),
    ('الأصول', 'Affected assets and CIA pillars'),
    ('المجالات', 'The seven domains involved'),
    ('التهديد', "Threat, vulnerability and the target's value"),
    ('الدوافع', 'Motives and impact measures'),
    ('التدابير', 'Controls and their limits'),
    ('الاستمرارية', 'Appropriate continuity and response plans'),
    ('أسئلة', 'Discussion questions'),
]
CASE_TITLE_EN = {
    1: 'The 2013 Target breach', 2: 'The 2019 Capital One breach', 3: 'The 2023 ransomware attack on the British Library',
    4: "CrowdStrike's faulty update, July 2024", 5: 'The 2013 Adobe password leak', 6: 'The 2016 DDoS attack on Dyn',
    7: 'The 2011 RSA SecurID breach and Lockheed Martin', 8: 'The 2015 TalkTalk breach', 9: 'The 2017 Equifax breach',
    10: 'WannaCry and the NHS, 2017', 11: 'Cambridge Analytica and Facebook users\' data',
}
DIAGRAM_MAP = {0: [[0, 'cia_triad'], [10, 'defense_depth']], 2: [[7, 'malware_lifecycle']],
               4: [[3, 'sym_asym_m4'], [4, 'dh_exchange'], [4, 'dh_mitm'], [8, 'tls_handshake']],
               5: [[1, 'osi_stack'], [1, 'tcp_handshake'], [2, 'arp_mitm'], [2, 'dos_reflection']], 6: [[9, 'aaa_flow'], [9, 'passkey_phishing'], [9, 'kerberos_flow']],
               7: [[6, 'sqli_flow'], [6, 'xss_flow'], [6, 'csrf_flow'], [5, 'integrative_matrix']]}


# Crypto-Course: the book cites its labs by number («معمل 19»); the app links each to its deep link #/lab/<id>
CC_SITE = 'https://aabdalaal.github.io/crypto-course/'
CC_CODES = {
    '1': 'caesar', '2': 'frequency', '3': 'vigenere', '4': 'playfair', '5': 'hill', '6': 'railfence', '7': 'stego', '8': 'break',
    '9': 'block_des', '10': 'block_aes128', '11': 'modes_ecb', '12': 'modes_cbc', '13': 'modes_ctr', '14': 'modes_gcm',
    '15': 'hash_m0', '16': 'sym_otp', '17': 'sym_2tp', '18': 'sym_stat',
    '19': 'hash_avalanche', '20': 'hash_compare', '21': 'hash_hmac', '22': 'hash_chain',
    '23': 'rsa_keygen', '24': 'rsa_enc', '25': 'rsa_compare', '26': 'rsa_sig', '27': 'hash_m6',
    '28': 'rsa2_keygen', '29': 'rsa2_enc', '30': 'rsa2_compare', '31': 'rsa2_sig',
    '32': 'cert_inspect', '33': 'cert_csr', '34': 'cert_chain', '35': 'sign_m9', '36': 'sign_m10', '37': 'ecdh',
    '38': 'mm_setup', '39': 'mm_brute', '40': 'mm_attack', '41': 'mm_cost', '42': 'sign_m13',
    '43': 'ecc_shape', '44': 'ecc_points', '45': 'ecc_add', '46': 'ecc_scalar', '47': 'ecc_dlp', '48': 'ecc_dh',
    '49': 'ddt_lat', '50': 'shamir', '51': 'totp', '52': 'tls13', '53': 'dh_mitm', '54': 'pqc',
    '55': 'attacks_timing', '56': 'attacks_factor', '57': 'number_theory', '58': 'rsa_fdh', '59': 'cert_parse', '60': 'lattice2d',
}


def cc_links(text):
    if 'Crypto-Course' not in text:
        return False
    out, seen = [], set()
    for m in re.finditer(r'«معمل ([^»]+)»|(?<![«\w])معمل (\d+)', text):
        group = (m.group(1) or m.group(2)).strip()
        nums = re.findall(r'\d+', group)
        if not nums or nums[0] in seen:
            continue
        seen.add(nums[0])
        if nums[0] not in CC_CODES:
            print('warning: Crypto-Course lab %s has no deep link; the button opens the site' % nums[0])
            continue
        out.append({'l': group, 'u': CC_SITE + '#/lab/' + CC_CODES[nums[0]]})
    return out or True


# ------------------------------------------------------------------ lessons
def split_title(t):
    """«الفصل الأول — أمن نظم المعلومات: …» → («الفصل الأول», «أمن نظم المعلومات: …»)"""
    m = re.match(r'^(الفصل\s+\S+(?:\s+عشر)?)\s*[—–:-]\s*(.+)$', t)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return '', t


def lesson(n, A, E, lang):
    ar = lang == 'ar'
    kick_ar, main_ar = split_title(A['title'])
    out = []
    out.append('<div class="uhero"><div class="uhero-k">' + (esc(kick_ar) if ar else 'CHAPTER %d' % n) + '</div><h2>'
               + (esc(main_ar) if ar else esc(E['title_en'])) + '</h2><div class="uhero-sub">'
               + (esc(E['title_en']) if ar else esc(main_ar)) + '</div></div>')
    # learning outcomes
    outs = A['outcomes'] if ar else E['outcomes_en']
    out.append('<div class="concept-box cb-goals"><div class="concept-box-title">' + ('🎯 مخرجات التعلّم' if ar else '🎯 Learning outcomes')
               + '</div><div class="concept-box-body">' + ('بعد إتمام هذا الفصل يُتوقَّع من الطالب أن يكون قادراً على أن:' if ar else 'After completing this chapter, the student is expected to be able to:')
               + '<ol>' + ''.join('<li>' + rich(o) + '</li>' for o in outs) + '</ol></div></div>')
    # opening case
    otitle = A['opening']['title'] if ar else E['opening_title_en']
    paras = A['opening']['paras'] if ar else E['opening_en']
    out.append('<div class="concept-box cb-history"><div class="concept-box-title">' + ('📰 حالة افتتاحية: ' if ar else '📰 Opening case: ') + esc(otitle)
               + '</div><div class="concept-box-body">' + ''.join('<p>' + rich(p) + '</p>' for p in paras) + '</div></div>')
    # key ideas per section
    out.append('<h3>' + ('💡 الأفكار الناظمة' if ar else '💡 Key ideas') + '</h3><div class="note" style="margin:-4px 0 6px">'
               + ('لكل قسم من أقسام الفصل فكرة ناظمة تختزله في جملة.' if ar else 'Each section of the chapter has one key idea that sums it up in a sentence.') + '</div><div class="idea-list">')
    for s in A['sections']:
        name, idea = (s['name'], s['idea']) if ar else E['sections_en'][s['num']]
        out.append('<div class="idea"><span class="idea-n">' + s['num'] + '</span><div class="idea-b"><b>' + rich(name) + '</b><p>' + rich(idea) + '</p></div></div>')
    out.append('</div>')
    # selected boxes
    for b in E['boxes']:
        ab = A['boxes'][b['i']]
        lab_ar, lab_en, cls = BOX_LABEL[ab['type']]
        title = ab['title'] if ar else b['title_en']
        text = ab['text'] if ar else b['text_en']
        out.append('<div class="concept-box ' + cls + '"><div class="concept-box-title">' + (lab_ar if ar else lab_en) + ': ' + rich(title)
                   + '<span class="cb-ref">' + (('القسم ' if ar else 'Section ') + ab['sec']) + '</span></div><div class="concept-box-body">' + rich(text) + '</div></div>')
    # flashcards
    terms = {t['en']: t for t in A['terms']}
    out.append('<h3>' + ('🗂️ بطاقات المصطلحات' if ar else '🗂️ Key terms') + '</h3><div class="note" style="margin:-4px 0 4px">'
               + ('انقر البطاقة لترى تعريفها كما في جدول مصطلحات الفصل.' if ar else "Tap a card to see its definition from the chapter's terms table.") + '</div><div class="fc-grid">')
    for c in E['cards']:
        t = terms[c['en']]
        if ar:
            out.append('<div class="fc" onclick="flipCard(this)"><div class="fc-hint">↻</div><div class="fc-term">' + esc(t['ar']) + '</div><div class="fc-en">'
                       + esc(t['en']) + '</div><div class="fc-def">' + rich(t['def']) + '</div></div>')
        else:
            out.append('<div class="fc" onclick="flipCard(this)"><div class="fc-hint">↻</div><div class="fc-term">' + esc(t['en']) + '</div><div class="fc-en" style="direction:rtl;font-family:inherit">'
                       + esc(t['ar']) + '</div><div class="fc-def">' + esc(c['def_en']) + '</div></div>')
    out.append('</div>')
    # case study pointer
    ctitle = A['case']['title'] if ar else CASE_TITLE_EN[n]
    out.append('<div class="concept-box cb-case"><div class="concept-box-title">' + ('🔎 دراسة الحالة: ' if ar else '🔎 Case study: ') + esc(ctitle) + '</div><div class="concept-box-body">'
               + esc(E['case']['teaser_ar'] if ar else E['case']['teaser_en']) + ' '
               + ('يحلّل الكتاب الحادثة على نسق مهام العمل الفصلي في المقرر.' if ar else 'The book analyses the incident in the format of the module coursework tasks.')
               + '<div style="margin-top:10px"><button class="btn btn-secondary btn-sm" onclick="openCaseFromModule(' + str(n - 1) + ')">'
               + ('📖 اقرأ التحليل الموجّه' if ar else '📖 Read the guided analysis') + '</button></div></div></div>')
    return ''.join(out)


# ------------------------------------------------------------------ checks after a book revision
def _h(x):
    return hashlib.sha1(json.dumps(x, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:12]


def fingerprint(A, E):
    """What the English file was written against: one hash per Arabic item it translates."""
    boxes = {str(b['i']): _h(A['boxes'][b['i']]) for b in E['boxes'] if b['i'] < len(A['boxes'])}
    terms = {t['en']: t for t in A['terms']}
    return {
        'title': _h(A['title']), 'outcomes': [_h(o) for o in A['outcomes']], 'opening': _h(A['opening']),
        'sections': {x['num']: _h([x['name'], x['idea']]) for x in A['sections']},
        'boxes': boxes, 'acts': {a['code']: _h(a['text']) for a in A['activities']},
        'cards': {c['en']: _h(terms[c['en']]) for c in E['cards'] if c['en'] in terms},
        'mcq': [_h(q) for q in A['mcq']], 'fill': [_h(f) for f in A['fill']], 'case': _h(A['case']['title']),
    }


def validate(n, A, E):
    """Hard errors stop the build; they mean content/en/chNN.json no longer fits the revised chapter."""
    err = []
    if len(A['mcq']) != len(E['mcq_en']):
        err.append('%d MCQs in the book, %d in mcq_en' % (len(A['mcq']), len(E['mcq_en'])))
    if len(A['fill']) != len(E['fill_en']):
        err.append('%d fill-in items in the book, %d in fill_en' % (len(A['fill']), len(E['fill_en'])))
    for k, q in enumerate(A['mcq']):
        if len(q['o']) != 4 or not (0 <= q.get('ok', -1) < 4):
            err.append('MCQ %d: needs 4 options and an answer in the key' % (k + 1))
    for k, q in enumerate(E['mcq_en']):
        if len(q['o']) != 4:
            err.append('mcq_en %d: needs 4 options' % (k + 1))
    if len(A['outcomes']) != len(E['outcomes_en']):
        err.append('%d outcomes in the book, %d in outcomes_en' % (len(A['outcomes']), len(E['outcomes_en'])))
    secs = [x['num'] for x in A['sections']]
    miss = [x for x in secs if x not in E['sections_en']]
    if miss:
        err.append('sections without English name/idea in sections_en: %s' % ', '.join(miss))
    miss = [a['code'] for a in A['activities'] if a['code'] not in E['acts_en']]
    if miss:
        err.append('activities without English text in acts_en: %s' % ', '.join(miss))
    for b in E['boxes']:
        if b['i'] >= len(A['boxes']) or A['boxes'][b['i']]['type'] not in BOX_LABEL:
            err.append('boxes: index %d no longer points to a pivot/paradox/rule box' % b['i'])
    terms = {t['en'] for t in A['terms']}
    miss = [c['en'] for c in E['cards'] if c['en'] not in terms]
    if miss:
        err.append('cards whose term left the terms table: %s' % ', '.join(miss))
    sims = set(re.findall(r'^ (\w+): \{ host', open(J('content', 'sims.js'), encoding='utf-8').read(), re.M))
    known = {'sim', 'sort', 'order', 'calc', 'rsa_hash', 'blockmodes', 'dread', 'sqli', 'crack'}
    for lab in E['labs']:
        if lab['type'] not in known:
            err.append('labs: unknown lab type %r' % lab['type'])
        elif lab['type'] == 'sim':
            miss = [x for x in lab['ids'] if x not in sims]
            if miss:
                err.append('labs: simulator(s) not in content/sims.js: %s' % ', '.join(miss))
        elif lab['type'] == 'calc' and lab['id'] not in ('avail', 'risk', 'bio'):
            err.append('labs: unknown calculator %r' % lab['id'])
        elif lab['type'] == 'sort':
            cats = {c['k'] for c in lab['cats']}
            bad = [it['en'] for it in lab['items'] if it['k'] not in cats]
            if bad:
                err.append('labs: sort %s items with no category: %s' % (lab['id'], '; '.join(bad)))
    if err:
        raise SystemExit('chapter %d: content/en/ch%02d.json must be updated:\n  - %s' % (n, n, '\n  - '.join(err)))


def review_list(n, old, new):
    """Soft warnings: Arabic items that changed since the English was last reviewed."""
    out = []
    if not old:
        return ['no fingerprint yet']
    for key in ('title', 'opening', 'case'):
        if old.get(key) != new[key]:
            out.append(key)
    for key in ('outcomes', 'mcq', 'fill'):
        for k, (a, b) in enumerate(zip(old.get(key, []), new[key])):
            if a != b:
                out.append('%s %d' % (key, k + 1))
    for key in ('sections', 'boxes', 'acts', 'cards'):
        for k, v in new[key].items():
            if old.get(key, {}).get(k) != v:
                out.append('%s %s' % (key, k))
    return out


# ------------------------------------------------------------------ build everything
def build():
    modules, bank, exam_q, labsets, cases, unit_names = [], {}, [], {}, [], {}
    LT_AR = ['أ', 'ب', 'ج', 'د']
    for n in range(1, N_CH + 1):
        A = load('content/ar/ch%02d.json' % n)
        E = load('content/en/ch%02d.json' % n)
        validate(n, A, E)
        FINGERPRINTS[str(n)] = fingerprint(A, E)
        i = n - 1
        kick_ar, main_ar = split_title(A['title'])
        unit_names['C%d' % n] = {'ar': E['short_ar'], 'en': E['short_en']}
        # quiz + bank from the book's MCQs (book order, letters as in the answer key)
        qs = []
        for q, qe in zip(A['mcq'], E['mcq_en']):
            qs.append({'q_ar': plain(q['q']), 'q_en': plain(qe['q']),
                       'opts': [{'ar': plain(o), 'en': plain(oe), 'ok': k == q['ok']} for k, (o, oe) in enumerate(zip(q['o'], qe['o']))],
                       'why_ar': esc(plain(q['why'])), 'why_en': esc(plain(qe['why']))})
        first = qs[0]
        quiz = {'q': first['q_ar'], 'opts': [{'t': o['ar'], 'ok': o['ok']} for o in first['opts']], 'why': first['why_ar']}
        quiz_en = {'q': first['q_en'], 'opts': [{'t': o['en'], 'ok': o['ok']} for o in first['opts']], 'why': first['why_en']}
        bank[str(i)] = qs[1:]
        # exam pool: the 8 MCQs + the 5 fill-in items turned into MCQs
        for q in qs:
            exam_q.append({'u': 'C%d' % n, 'm': 1, 'ar': q['q_ar'], 'en': q['q_en'],
                           'o': [dict({'ar': o['ar'], 'en': o['en']}, **({'ok': True} if o['ok'] else {})) for o in q['opts']]})
        fills = A['fill']
        fe = E['fill_en']
        ans = []
        for f, g in zip(fills, fe):
            a_ar = plain(f['a'])
            if not has_latin(a_ar) and g.get('a') and not re.fullmatch(r'[\d.]+', a_ar):
                a_ar = a_ar + ' (' + g['a'] + ')'
            ans.append({'ar': a_ar, 'en': g['a']})
        for j, (f, g) in enumerate(zip(fills, fe)):
            if g.get('opts'):
                opts = [dict({'ar': o['ar'], 'en': o['en']}, **({'ok': True} if o.get('ok') else {})) for o in g['opts']]
            else:
                # distractors: the chapter's other fill-in answers of the same kind (a number never sits among terms)
                numeric = lambda k: bool(re.fullmatch(r'[\d.,%٪ ]+', ans[k]['en'] or ''))
                others = [k for k in range(len(fills)) if k != j and not fe[k].get('opts') and numeric(k) == numeric(j)]
                if len(others) < 3:
                    raise SystemExit('chapter %d fill %d: fewer than 3 distractors; add "opts" in content/en' % (n, j + 1))
                pick = [others[(j + t) % len(others)] for t in range(3)]
                opts = [dict(ans[j], ok=True)] + [dict(ans[k]) for k in pick]
            exam_q.append({'u': 'C%d' % n, 'm': 1, 'ar': plain(f['q']), 'en': g['q'], 'o': opts})
        # labs
        labs = []
        for lab in E['labs']:
            if lab['type'] in ('sort', 'order'):
                key = '%d:%s' % (n, lab['id'])
                d = {k: lab[k] for k in ('title_ar', 'title_en', 'intro_ar', 'intro_en', 'items') if k in lab}
                if lab['type'] == 'sort':
                    d['cats'] = lab['cats']
                labsets[key] = d
                labs.append({'type': lab['type'], 'key': key})
            elif lab['type'] == 'sim':
                labs.append({'type': 'sim', 'ids': lab['ids']})
            elif lab['type'] == 'calc':
                labs.append({'type': 'calc', 'id': lab['id']})
            else:
                labs.append({'type': lab['type']})
        acts = [{'code': a['code'], 'sec': a['sec'], 'ar': rich(a['text']), 'en': esc(E['acts_en'][a['code']]),
                 'cc': cc_links(a['text'])} for a in A['activities']]
        modules.append({
            'id': i, 'ar': main_ar, 'en': E['title_en'], 'icon': E['icon'], 'bg': E['bg'],
            'desc': E['desc_ar'], 'desc_en': E['desc_en'],
            'lesson': lesson(n, A, E, 'ar'), 'lesson_en': lesson(n, A, E, 'en'),
            'diagram': i in DIAGRAM_MAP, 'labs': labs, 'acts': acts,
            'quiz': quiz, 'quiz_en': quiz_en, 'brief': None, 'brief_en': None, 'lab': 'multi',
        })
        # case study for the reader
        # the opening case, without its closing pointer to the case study (the reader is the case study)
        def no_pointer_ar(t):
            t = re.sub(r'،\s*ونعود إلى (الحادثة|القضية) بالتفصيل في دراسة الحالة آخر الفصل\.', '.', t)
            return re.sub(r'\s*ونعود إلى (الحادثة|القضية) بالتفصيل في دراسة الحالة آخر الفصل\.', '', t)

        def no_pointer_en(t):
            t = re.sub(r',? and we return to the (incident|case) in detail in the case study at the end of the chapter\.', '.', t)
            return re.sub(r'\s*We return to the (incident|case) in detail in the case study at the end of the chapter\.', '', t)
        blocks = [{'k': '%d.0' % n, 'h_ar': 'الحادثة باختصار', 'h_en': 'The incident in brief',
                   'p_ar': [rich(no_pointer_ar(p)) for p in A['opening']['paras']], 'p_en': [esc(no_pointer_en(p)) for p in E['opening_en']]}]
        for j, part in enumerate(A['case']['parts']):
            h_en = next((en for key, en in CASE_HEAD_EN if key in part['h']), part['h'])
            p_ar = []
            for para in part['paras']:
                is_block, h = md_block(para)
                p_ar.append(h)
            # no p_en: in English mode the reader shows the Arabic paragraphs as one right-to-left block
            blocks.append({'k': '%d.%d' % (n, j + 1), 'h_ar': esc(part['h']), 'h_en': esc(h_en), 'p_ar': p_ar})
        cases.append({'id': n, 'icon': '🔎', 'bg': E['bg'], 'ar': A['case']['title'], 'en': CASE_TITLE_EN[n],
                      'desc_ar': E['case']['teaser_ar'], 'desc_en': E['case']['teaser_en'], 'tools': [],
                      'lo_ar': E['short_ar'], 'lo_en': E['short_en'], 'blocks': blocks})

    exam = {'pass': 50, 'minutes': 60, 'perUnit': 4, 'size': 4 * N_CH,
            'title_ar': 'الاختبار النهائي التجريبي', 'title_en': 'Final practice exam',
            'sub_ar': 'أسئلة من تمارين فصول الكتاب الأحد عشر', 'sub_en': "Questions from the exercises of the book's eleven chapters",
            'q': exam_q}
    return modules, bank, exam, labsets, cases, unit_names


# ------------------------------------------------------------------ interface strings
I18N = {
 'ar': {
  'app': 'أساسيات أمن المعلومات', 'tag': 'التطبيق المرافق للكتاب · يعمل بلا إنترنت',
  'nav_home': 'الرئيسية', 'nav_modules': 'الفصول', 'nav_progress': 'التقدّم', 'nav_mywork': 'أعمالي', 'nav_profile': 'حسابي', 'nav_assessment': 'التقييم',
  'continue': 'تابع التعلّم', 'latest': 'الفصول التالية', 'unit': 'الفصل', 'allDone': '🎉 أكملت فصول الكتاب كلها!',
  'modules': 'الفصول', 'modules_sub': 'أحد عشر فصلاً في ثلاثة أجزاء', 'progress': 'التقدّم', 'progress_sub': 'تقدّمك في فصول الكتاب',
  'st_units': 'فصل مكتمل', 'st_labs': 'معمل منجَز', 'st_xp': 'XP · مستوى', 'mywork': 'أعمالي', 'mywork_sub': 'مخرجات معاملك واختباراتك', 'passed': 'اجتُزت',
  'nowork': 'لا أعمال بعد. أكمل معملاً أو اختباراً لتظهر مخرجاتك هنا.', 'level': 'المستوى', 'p_units': 'الفصول', 'p_labs': 'المعامل', 'p_streak': 'أيام متتالية',
  'editName': '✏️ تغيير الاسم', 'langBtn': '🌍 العربية / English', 'export': '⬇️ تصدير التقدّم', 'import': '⬆️ استيراد التقدّم', 'reset': '🗑️ إعادة التعيين', 'learner': 'متعلّم',
  'tab_concept': '📖 الدرس', 'tab_lab': '⚗️ المعمل', 'tab_quiz': '✅ الاختبار', 'back': '→ عودة إلى الفصول',
  'labLocked': 'أكمل معملاً تفاعلياً لفتح الاختبار', 'keytopics': 'أبرز المحاور', 'lab_env': 'البيئة', 'lab_goal': 'الهدف', 'lab_verify': 'التحقّق',
  'lab_markdone': '✓ علّم المعمل منجَزاً', 'lab_realnote': 'معمل في بيئة معزولة خارج المتصفح.',
  'correct': '✅ صحيح. ', 'wrong': '❌ ليس دقيقاً. ', 'labdone': '✓ اكتمل المعمل · +5 XP', 'unitdone': '✓ اكتمل الفصل · +10 XP', 'recall': '🧪 ناتج معملك: ',
  'namePrompt': 'اسمك:', 'resetConfirm': 'حذف كل التقدّم؟', 'dread_note': 'قدّرت خطورة تهديد بنموذج DREAD', 'done_prefix': 'أُنجز المعمل: ',
  'assess': 'التقييم', 'assess_sub': 'الاختبار النهائي ودراسات الحالة', 'assess_back': '→ عودة إلى دراسات الحالة',
  'assess_intro': 'لكل فصل من فصول الكتاب حادثة حقيقية تُدرس حالةً متكاملة، بتحليل موجّه على نسق مهام العمل الفصلي في المقرر: الخلفية، والأصول وأركان ثالوث CIA، والمجالات السبعة، والتهديد والثغرة، والدوافع والأثر، والتدابير وحدودها، وخطط الاستمرارية والاستجابة، ثم أسئلة للنقاش.',
  'assess_sections': 'الحالات', 'assess_toc': 'المحتوى', 'assess_tools': 'الأدوات', 'assess_prev': '← السابقة', 'assess_next': 'التالية →', 'assess_open': 'افتح الحالة', 'assess_fig': 'شكل', 'assess_mit': 'التدبير المضاد',
  'about_html': 'التطبيق المرافق لكتاب <b>«أساسيات أمن المعلومات»</b> لطلبة نظم المعلومات. يجمع لكل فصل درسه المختصر ومعمله الحي واختباره، ويفتح رمز QR في بطاقة معمل الفصل صفحة معمله مباشرة. يعمل بلا إنترنت بعد أول فتح، ويُثبَّت على الشاشة الرئيسية للجوال. النص الكامل والتمارين كلها ومفاتيحها في الكتاب.',
 },
 'en': {
  'app': 'Fundamentals of Information Security', 'tag': "The book's companion app · Works offline",
  'nav_home': 'Home', 'nav_modules': 'Chapters', 'nav_progress': 'Progress', 'nav_mywork': 'My Work', 'nav_profile': 'Profile', 'nav_assessment': 'Assessment',
  'continue': 'Continue learning', 'latest': 'Next chapters', 'unit': 'Chapter', 'allDone': "🎉 You finished all the book's chapters!",
  'modules': 'Chapters', 'modules_sub': 'Eleven chapters in three parts', 'progress': 'Progress', 'progress_sub': 'Your progress through the book',
  'st_units': 'chapters done', 'st_labs': 'labs done', 'st_xp': 'XP · level', 'mywork': 'My Work', 'mywork_sub': 'Your lab and quiz outputs', 'passed': 'passed',
  'nowork': 'No work yet. Complete a lab or quiz and your outputs will appear here.', 'level': 'Level', 'p_units': 'Chapters', 'p_labs': 'Labs', 'p_streak': 'Day streak',
  'editName': '✏️ Change name', 'langBtn': '🌍 English / العربية', 'export': '⬇️ Export progress', 'import': '⬆️ Import progress', 'reset': '🗑️ Reset', 'learner': 'Learner',
  'tab_concept': '📖 Lesson', 'tab_lab': '⚗️ Lab', 'tab_quiz': '✅ Quiz', 'back': '← Back to chapters',
  'labLocked': 'Complete an interactive lab to unlock the quiz', 'keytopics': 'Key topics', 'lab_env': 'Environment', 'lab_goal': 'Goal', 'lab_verify': 'Verification',
  'lab_markdone': '✓ Mark lab complete', 'lab_realnote': 'A lab in an isolated environment outside the browser.',
  'correct': '✅ Correct. ', 'wrong': '❌ Not quite. ', 'labdone': '✓ Lab complete · +5 XP', 'unitdone': '✓ Chapter complete · +10 XP', 'recall': '🧪 Your lab output: ',
  'namePrompt': 'Your name:', 'resetConfirm': 'Delete all progress?', 'dread_note': "Estimated a threat's severity with DREAD", 'done_prefix': 'Lab completed: ',
  'assess': 'Assessment', 'assess_sub': 'Final exam and case studies', 'assess_back': '← Back to the case studies',
  'assess_intro': 'Every chapter of the book studies a real incident as an integrated case, through a guided analysis in the format of the module coursework tasks: background, assets and CIA pillars, the seven domains, threat and vulnerability, motives and impact, controls and their limits, continuity and response plans, then discussion questions.',
  'assess_sections': 'Cases', 'assess_toc': 'Contents', 'assess_tools': 'Tools', 'assess_prev': '← Previous', 'assess_next': 'Next →', 'assess_open': 'Open the case', 'assess_fig': 'Figure', 'assess_mit': 'Countermeasure',
  'about_html': 'The companion app to the book <b>“Fundamentals of Information Security”</b> for information systems students. For every chapter it brings together a short lesson, a live lab and a quiz, and the QR code on each chapter\'s lab card opens its lab page directly. It works offline after the first visit and installs on a phone\'s home screen. The full text, all the exercises and their answer keys are in the book.',
 },
}
I18N_OVERRIDES = {
 'ar': {
  'exam_pick_exam': 'الاختبار النهائي التجريبي', 'exam_pick_lab': 'دراسات الحالة',
  'exam_pick_exam_d': 'اختبار موقوت باختيار من متعدد، يُسحب في كل محاولة من بنك أسئلة تمارين الفصول، أربعة أسئلة من كل فصل.',
  'exam_pick_lab_d': 'إحدى عشرة حادثة حقيقية، واحدة لكل فصل، بتحليل موجّه على نسق مهام العمل الفصلي.',
  'exam_back': '→ عودة إلى التقييم', 'exam_unit_tag': 'الفصل', 'exam_q_count': 'سؤالاً', 'exam_byunit': 'الأداء حسب الفصل', 'exam_start': 'ابدأ الاختبار',
  'exam_inst': ['يحوي الاختبار {n} سؤالاً باختيار من متعدد، أربعة من كل فصل، مجموعها {m} درجة.',
                'تُسحب الأسئلة في كل محاولة من بنك أسئلة تمارين الكتاب: الاختيار من متعدد وأكمل الفراغ.',
                'المدة {t} دقيقة، ويظهر المؤقت التنازلي في أعلى الصفحة طوال الوقت.',
                'عند انتهاء الوقت يُسلَّم الاختبار تلقائياً بما أجبت عنه.',
                'يظهر سؤال واحد في كل شاشة، ويمكنك الرجوع والتعديل ووضع علامة على سؤال للمراجعة.',
                'عتبة النجاح {p}٪. يُحفظ تقدّمك تلقائياً فتستطيع المتابعة لو أُغلقت الصفحة.'],
 },
 'en': {
  'exam_pick_exam': 'Final practice exam', 'exam_pick_lab': 'Case studies',
  'exam_pick_exam_d': "A timed multiple-choice test drawn afresh on every attempt from the bank of the chapters' exercises, four questions per chapter.",
  'exam_pick_lab_d': 'Eleven real incidents, one per chapter, with a guided analysis in the coursework task format.',
  'exam_back': '← Back to assessment', 'exam_unit_tag': 'Chapter', 'exam_byunit': 'Performance by chapter', 'exam_start': 'Start the exam',
  'exam_inst': ['The exam has {n} multiple-choice questions, four from each chapter, {m} marks in total.',
                "Questions are drawn on every attempt from the bank of the book's exercises: multiple choice and fill in the blank.",
                'The duration is {t} minutes, and a countdown timer stays at the top of the page throughout.',
                'When time runs out the exam is submitted automatically with your current answers.',
                'One question is shown per screen; you can go back, change answers and flag a question for review.',
                'The pass mark is {p}%. Your progress is saved automatically, so you can continue if the page closes.'],
 },
}

EXTRA_JS = r'''
function openCaseFromModule(i){ navigate('assessment'); openLabHub(); openAssessSection(i); }
'''


def js(name, value):
    return 'var %s = %s;' % (name, json.dumps(value, ensure_ascii=False, separators=(',', ':')))


# ------------------------------------------------------------------ QR codes, short links, lab register
def make_qr_and_links(modules):
    import segno
    qr_inline = {}
    os.makedirs(J('qr'), exist_ok=True)
    rows = []
    for m in modules:
        n = m['id'] + 1
        short = SITE + 'l/%02d/' % n
        target = SITE + '#u=%d&tab=lab' % n
        q = segno.make(short, error='m', micro=False)
        svg = q.svg_inline(border=4, dark='#12263F', light='#FFFFFF', scale=1)
        w = q.symbol_size(border=4)[0]
        svg = re.sub(r'^<svg width="\d+" height="\d+" class="segno">',
                     '<svg viewBox="0 0 %d %d" class="segno" shape-rendering="crispEdges" role="img" aria-label="QR %s">' % (w, w, short), svg)
        qr_inline[n] = svg
        q.save(J('qr', 'lab-%02d.svg' % n), border=4, dark='#12263F', light='#FFFFFF', scale=10)
        f = open(J('qr', 'lab-%02d.svg' % n), encoding='utf-8').read()
        f = re.sub(r'<svg xmlns="http://www.w3.org/2000/svg" width="(\d+)" height="(\d+)"',
                   r'<svg xmlns="http://www.w3.org/2000/svg" width="\1" height="\2" viewBox="0 0 \1 \2"', f, count=1)
        open(J('qr', 'lab-%02d.svg' % n), 'w', encoding='utf-8').write(f)
        q.save(J('qr', 'lab-%02d.png' % n), border=4, dark='#12263F', light='#FFFFFF', scale=12)
        d = J('l', '%02d' % n)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
            '<!DOCTYPE html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">\n'
            '<title>معمل الفصل %d · أساسيات أمن المعلومات</title>\n'
            '<meta name="robots" content="noindex">\n'
            '<meta http-equiv="refresh" content="0; url=../../#u=%d&amp;tab=lab">\n'
            '<script>location.replace("../../#u=%d&tab=lab" + (location.hash ? "&" + location.hash.slice(1) : ""));</script>\n'
            '</head><body><p><a href="../../#u=%d&amp;tab=lab">افتح معمل الفصل %d</a></p></body></html>\n' % (n, n, n, n, n))
        rows.append('| %d | %s | %s | %s | %s |' % (n, m['ar'], short, '، '.join(a['code'] for a in m['acts']), target))
    begin, end = '<!-- يولّده البناء: بداية -->', '<!-- يولّده البناء: نهاية -->'
    table = '\n'.join([begin,
        '| الفصل | العنوان | الرابط القصير (في الكتاب) | الأنشطة | الرابط الهدف |', '|---|---|---|---|---|'] + rows + [end])
    reg_path = J('docs', 'سجل-المعامل.md')
    if os.path.exists(reg_path) and begin in open(reg_path, encoding='utf-8').read():
        old = open(reg_path, encoding='utf-8').read()
        a, b = old.index(begin), old.index(end) + len(end)
        text = old[:a] + table + old[b:]          # only the table is rewritten; notes outside it stay
    else:
        text = '\n'.join(['# سجل المعامل', '',
            'لكل فصل رابط قصير ثابت يطبعه الكتاب تحت رمز QR في بطاقة المعمل، ويحيل إلى صفحة معمل الفصل في التطبيق. فإن تغيّر موضع المعمل عُدّل ملف التحويل في المجلد `l/` ولم يُعَد طبع الكتاب. ويولّد البناء (tools/build.py) الجدول أدناه، ويبقى ما خارجه كما هو.', '',
            'مواصفات الرموز: تصحيح الأخطاء بالمستوى M، وهامش صامت من أربع وحدات، ولون كحلي داكن على خلفية بيضاء بلا شعار، بصيغة SVG في المجلد `qr/` ومعها نسخة PNG للعرض. ويُطبع الرمز بمقاس لا يقل عن 2 × 2 سم.', '',
            table, '',
            'الربط العميق: `#u=<1..11>&tab=concept|lab|quiz`، ويُضاف `&a=<رمز النشاط>` لفتح نشاط بعينه، مثل `#u=6&a=6.2`.', '',
            '## اختبار الرموز', '',
            '| التاريخ | النسخة المطبوعة | الهاتفان | النتيجة |', '|---|---|---|---|',
            '| | | | |', ''])
    open(reg_path, 'w', encoding='utf-8').write(text)
    return qr_inline


# ------------------------------------------------------------------ scene links: one per printed figure that has a scene
def fig_scenes():
    """FIG_SCENES in src/template.html is the single source: figure number -> scene id."""
    tpl = open(J('src', 'template.html'), encoding='utf-8').read()
    figs = json.loads(re.search(r'^var FIG_SCENES = (\{.*?\});$', tpl, re.M).group(1))
    titles = {}
    for sid in figs.values():
        m = re.search(r'^SCENES\.%s = (\{.*\});?$' % re.escape(sid), tpl, re.M)
        if not m:
            raise SystemExit('FIG_SCENES names a scene that is not in the template: %s' % sid)
        titles[sid] = json.loads(m.group(1))['title']
    return figs, titles


def make_scene_links():
    import segno
    figs, titles = fig_scenes()
    rows = []
    for f, sid in figs.items():
        ch, num = f.split('.')
        short, name = SITE + 'l/%s/' % f, 'fig-%02d-%02d' % (int(ch), int(num))
        q = segno.make(short, error='m', micro=False)
        q.save(J('qr', name + '.svg'), border=4, dark='#12263F', light='#FFFFFF', scale=10)
        s = open(J('qr', name + '.svg'), encoding='utf-8').read()
        s = re.sub(r'<svg xmlns="http://www.w3.org/2000/svg" width="(\d+)" height="(\d+)"',
                   r'<svg xmlns="http://www.w3.org/2000/svg" width="\1" height="\2" viewBox="0 0 \1 \2"', s, count=1)
        open(J('qr', name + '.svg'), 'w', encoding='utf-8').write(s)
        q.save(J('qr', name + '.png'), border=4, dark='#12263F', light='#FFFFFF', scale=12)
        os.makedirs(J('l', f), exist_ok=True)
        open(J('l', f, 'index.html'), 'w', encoding='utf-8').write(
            '<!DOCTYPE html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">\n'
            '<title>مشهد الشكل %s · أساسيات أمن المعلومات</title>\n'
            '<meta name="robots" content="noindex">\n'
            '<meta http-equiv="refresh" content="0; url=../../#f=%s">\n'
            '<script>location.replace("../../#f=%s");</script>\n'
            '</head><body><p><a href="../../#f=%s">شاهد الشكل %s خطوةً خطوة: %s</a></p></body></html>\n' % (f, f, f, f, f, titles[sid]))
        rows.append('| %s | %s | %s | `qr/%s.svg` |' % (f, titles[sid], short, name))
    begin, end = '<!-- روابط المشاهد: بداية -->', '<!-- روابط المشاهد: نهاية -->'
    table = '\n'.join([begin, '| الشكل | المشهد | الرابط القصير (تحت الشكل في الكتاب) | الرمز |', '|---|---|---|---|'] + rows + [end])
    path = J('docs', 'سجل-المعامل.md')
    text = open(path, encoding='utf-8').read()
    if begin in text:
        text = text[:text.index(begin)] + table + text[text.index(end) + len(end):]
    else:
        head = '## اختبار الرموز'
        note = ('## روابط المشاهد\n\nلكل شكل مطبوع له مشهد متدرّج في التطبيق رابط قصير برقم الشكل، يُطبع تحته مع رمزه ويفتح المشهد نفسه (`#f=<رقم الشكل>`). '
                'ومصدر الجدول الخريطة `FIG_SCENES` في `src/template.html`. فإن تغيّر رقم شكل قبل الطباعة عُدّل في الخريطة وأُعيد البناء؛ أما بعد الطباعة فلا يُغيَّر رابط مطبوع.\n\n')
        assert text.count(head) == 1
        text = text.replace(head, note + table + '\n\n' + head)
    open(path, 'w', encoding='utf-8').write(text)
    return list(figs)


def main():
    if '--scene-links' in sys.argv:      # needs no book text: only the template
        print('scene links: %s' % '، '.join(make_scene_links()))
        return
    modules, bank, exam, labsets, cases, unit_names = build()
    fp_path = J('content', 'en', 'reviewed.json')
    if '--accept' in sys.argv or not os.path.exists(fp_path):
        json.dump(FINGERPRINTS, open(fp_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        print('reviewed.json updated: the English files are marked as matching the current Arabic text')
    else:
        old = json.load(open(fp_path, encoding='utf-8'))
        todo = {n: review_list(n, old.get(n), FINGERPRINTS[n]) for n in sorted(FINGERPRINTS, key=int)}
        todo = {n: v for n, v in todo.items() if v}
        if todo:
            print('Arabic text changed since the English was reviewed (update content/en, then run: python3 tools/build.py --accept):')
            for n, v in todo.items():
                print('  chapter %s: %s' % (n, ', '.join(v)))
    qr_inline = make_qr_and_links(modules)
    t = open(J('src', 'template.html'), encoding='utf-8').read()
    sims = open(J('content', 'sims.js'), encoding='utf-8').read()
    labs_js = open(J('src', 'labs.js'), encoding='utf-8').read()

    # 'build' is filled after the page is complete: a hash of the page itself (with the date masked),
    # so the same content built on another day keeps the same id and nobody is told to update
    app_version = {'ver': CFG['version'], 'built': '@@BUILT@@', 'build': '@@BUILD_ID@@', 'repo': CFG['repo'], 'branch': CFG.get('branch', 'main'), 'site': SITE}
    repl = {
        'APP_VERSION': js('APP_VERSION', app_version),
        'MODULES': js('MODULES', modules) + '\n' + js('PARTS', PARTS) + '\n' + js('QR', qr_inline) + '\n' + js('LABSETS', labsets),
        'I18N': js('I18N', I18N),
        'BANK': js('BANK', bank),
        'EXAM': js('EXAM', exam),
        'CASES': js('ASSESS', cases),
        'UNIT_NAMES': js('UNIT_NAMES', unit_names),
        'SIMLABS': sims,
        'DIAGRAM_MAP': json.dumps(DIAGRAM_MAP),
        'LAB_ENGINES': labs_js + EXTRA_JS,
        'I18N_OVERRIDES': 'Object.assign(I18N.ar, %s);\nObject.assign(I18N.en, %s);' % (
            json.dumps(I18N_OVERRIDES['ar'], ensure_ascii=False), json.dumps(I18N_OVERRIDES['en'], ensure_ascii=False)),
    }
    t = t.replace('/*@@DIAGRAM_MAP@@*/{}', '/*@@DIAGRAM_MAP@@*/')   # the template keeps an empty default after this mark
    for k, v in repl.items():
        mark = '/*@@%s@@*/' % k
        if t.count(mark) != 1:
            raise SystemExit('placeholder %s found %d times' % (mark, t.count(mark)))
        t = t.replace(mark, v)
    left = re.findall(r'/\*@@[A-Z0-9_]+@@\*/', t)
    if left:
        raise SystemExit('unfilled placeholders: %s' % left)
    h = hashlib.sha256((t + CFG['version']).encode('utf-8')).hexdigest()[:10]
    t = t.replace('@@BUILT@@', BUILT, 1).replace('@@BUILD_ID@@', h, 1)
    open(J('index.html'), 'w', encoding='utf-8').write(t)

    # version.json: read by the app (profile screen) to tell whether the published build differs from the running one
    json.dump({'ver': CFG['version'], 'build': h, 'built': BUILT}, open(J('version.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    # service worker: the cache name changes with every new build id, so a new deploy replaces the old cache
    lab_pages = json.dumps(['./l/%02d/' % n for n in range(1, N_CH + 1)] + ['./l/%s/' % f for f in make_scene_links()])
    sw = open(J('src', 'sw.template.js'), encoding='utf-8').read().replace('@@CACHE@@', 'isf-' + CFG['version'] + '-' + h).replace('@@LAB_PAGES@@', lab_pages)
    open(J('sw.js'), 'w', encoding='utf-8').write(sw)

    nq = len(exam['q'])
    print('index.html  %d KB · chapters %d · bank %d · exam pool %d (per attempt %d) · cases %d · lab sets %d · QR %d · cache isf-%s-%s'
          % (len(t.encode('utf-8')) // 1024, len(modules), sum(len(v) for v in bank.values()) + len(modules), nq, exam['size'], len(cases), len(labsets), len(qr_inline), CFG['version'], h))


if __name__ == '__main__':
    main()
