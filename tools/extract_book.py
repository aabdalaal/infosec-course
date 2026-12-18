#!/usr/bin/env python3
"""Extract the Arabic material the app uses from the book's exported chapter Markdown.

usage: extract_book.py [<book_md_dir> [<out_dir>]]   (defaults: book/ and content/)
  <book_md_dir>  folder holding ch01.md … ch11.md (Markdown exported from the book doc)
  <out_dir>      folder that receives ar/chNN.json (only the excerpts used by the app)

What is extracted per chapter:
  title, outcomes, lab card, opening case, sections (number, name, key idea, sub-headings),
  pedagogical boxes (pivot / paradox / rule), practical activities (code + text),
  multiple-choice exercises with the answer key, fill-in-the-blank exercises with answers,
  the terms table, the case-study parts, and the chapter summary.
The full chapter text is NOT copied: the output holds only these excerpts.
"""
import json
import os
import re
import sys

LETTERS = ['أ', 'ب', 'ج', 'د', 'هـ']


def clean(t):
    t = (t or '').replace('&#91;', '[').replace('\\]', ']').replace('\\[', '[')
    t = t.replace('\u200f', '').replace('\u200e', '')
    t = re.sub(r'\\([*_`#|>-])', r'\1', t)
    return re.sub(r'\n{3,}', '\n\n', t).strip()


def split_level(s, level):
    mark = '#' * level + ' '
    parts = re.split(r'^' + re.escape(mark), s, flags=re.M)
    out = [('', parts[0])]
    for p in parts[1:]:
        h, _, body = p.partition('\n')
        out.append((h.strip(), body))
    return out


def blockquotes(body):
    cur = []
    for ln in body.split('\n') + ['']:
        if ln.startswith('>'):
            cur.append(ln[2:] if ln.startswith('> ') else ln[1:])
        elif cur:
            yield '\n'.join(cur).strip()
            cur = []


def strip_quotes(body):
    return '\n'.join(l for l in body.split('\n') if not l.startswith('>'))


def paragraphs(body):
    body = strip_quotes(body)
    body = re.sub(r'^\s*\[image:.*?\]\s*$', '', clean(body), flags=re.M)
    paras = [clean(p) for p in re.split(r'\n\s*\n', body) if p.strip()]
    return [p for p in paras if not p.startswith('**الشكل')]


def parse_table(body):
    out = []
    for r in body.split('\n'):
        if not r.startswith('|'):
            continue
        cells = [clean(c) for c in re.split(r'(?<!\\)\|', r.strip().strip('|'))]
        if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c):
            continue
        out.append(cells)
    return out


BOX_TYPES = [('pivot', r'النقطة\S* المحورية'), ('paradox', r'مفارقة\S* تربوية'), ('rule', r'قاعدة\S* لا تُخالَف')]


def parse_mcq(text):
    items = []
    cur = None
    for ln in text.split('\n'):
        m = re.match(r'^(\d+)\.\s+(.*)$', ln)
        o = re.match(r'^\s+[-*]\s+(' + '|'.join(LETTERS) + r')\)\s*(.*)$', ln)
        if m:
            cur = {'num': int(m.group(1)), 'q': clean(m.group(2)), 'o': []}
            items.append(cur)
        elif o and cur is not None:
            cur['o'].append(clean(o.group(2)))
        elif cur is not None and ln.strip() and not cur['o']:
            cur['q'] += '\n' + clean(ln)
    return items


def parse_key(key):
    """Return ({num: (letter, why)}, {num: answer_text})."""
    key = key.replace('\u200f', '').replace('\u200e', '')
    mcq = {}
    for row in parse_table(key):
        if len(row) >= 3 and re.fullmatch(r'\d+', row[0]) and row[1] in LETTERS:
            mcq[int(row[0])] = (row[1], row[2])
    fills = {}
    m = re.search(r'\*\*أكمل الفراغ:?\*\*:?\s*(.*?)(?:\n\s*\n|$)', key, flags=re.S)
    if m:
        body = m.group(1).strip()
        if body.startswith('('):   # format: (9) answer. (10) answer. …
            pairs = re.findall(r'\((\d+)\)\s*(.*?)(?=\s*\(\d+\)|\s*$)', body, flags=re.S)
        else:                      # format: 9) answer — 10) answer — …
            pairs = re.findall(r'(\d+)\)\s*(.*?)(?=\s+—\s+\d+\)|\s*$)', body, flags=re.S)
        for num, ans in pairs:
            fills[int(num)] = clean(ans.strip().rstrip('.'))
    return mcq, fills


def extract(md):
    s = open(md, encoding='utf-8').read()
    title = s.split('\n', 1)[0].lstrip('# ').strip()
    ch = {'title': clean(title), 'outcomes': [], 'lab': '', 'opening': {}, 'sections': [], 'boxes': [],
          'activities': [], 'mcq': [], 'fill': [], 'terms': [], 'case': {}, 'summary': []}
    for h, body in split_level(s, 2)[1:]:
        if h.startswith('مخرجات التعلّم'):
            ch['outcomes'] = [clean(re.sub(r'^(\d+\.|[-*])\s*', '', l)) for l in body.split('\n') if re.match(r'^(\d+\.|[-*])\s', l)]
            for bq in blockquotes(body):
                if 'معمل مقترح' in bq:
                    ch['lab'] = clean(re.sub(r'^\*\*معمل مقترح:?\*\*:?\s*', '', bq))
        elif h.startswith('حالة افتتاحية'):
            ch['opening'] = {'title': clean(h.split(':', 1)[-1]), 'paras': paragraphs(body)}
        elif re.match(r'^\d+\.\d+ ', h):
            num, _, name = h.partition(' ')
            sec = {'num': num, 'name': clean(name), 'idea': '', 'subs': []}
            for sh, sb in split_level(body, 3):
                if sh:
                    sec['subs'].append(clean(sh))
                for bq in blockquotes(sb):
                    first, _, rest = bq.partition('\n')
                    rest = clean(rest)
                    if 'فكرةٌ ناظمة' in first or 'فكرة ناظمة' in first:
                        sec['idea'] = rest
                        continue
                    for typ, pat in BOX_TYPES:
                        if re.search(pat, first):
                            head = clean(re.sub(r'^[*💡\s]+|[*\s]+$', '', first))
                            head = re.sub(r'^.*?(' + pat + r')[:：]?\s*', '', head)
                            ch['boxes'].append({'sec': num, 'type': typ, 'title': head, 'text': rest})
                    am = re.match(r'^\*\*نشاط عملي \(النشاط (\d+\.\d+)\):?\*\*:?\s*(.*)$', bq, flags=re.S)
                    if am:
                        ch['activities'].append({'code': am.group(1), 'sec': num, 'text': clean(am.group(2))})
            ch['sections'].append(sec)
        elif h.startswith('دراسة الحالة'):
            ch['case'] = {'title': clean(h.split(':', 1)[-1]),
                          'parts': [{'h': clean(sh), 'paras': paragraphs(sb)} for sh, sb in split_level(body, 3)[1:]]}
        elif h.startswith('ملخص الفصل'):
            ch['summary'] = [clean(re.sub(r'^[-*]\s*', '', l)) for l in body.split('\n') if re.match(r'^[-*]\s', l)]
        elif h.startswith('تمارين الفصل'):
            parts = dict((sh, sb) for sh, sb in split_level(body, 3))
            mcq_txt = next((v for k, v in parts.items() if k.startswith('اختيار من متعدد')), '')
            fill_txt = next((v for k, v in parts.items() if k.startswith('أكمل الفراغ')), '')
            key_txt = next((v for k, v in parts.items() if k.startswith('مفتاح')), '')
            key_mcq, key_fill = parse_key(key_txt)
            for it in parse_mcq(mcq_txt):
                letter, why = key_mcq.get(it['num'], (None, ''))
                it['ok'] = LETTERS.index(letter) if letter in LETTERS else None
                it['why'] = why
                ch['mcq'].append(it)
            for ln in fill_txt.split('\n'):
                m = re.match(r'^(\d+)\.\s+(.*)$', ln)
                if m:
                    n = int(m.group(1))
                    ch['fill'].append({'num': n, 'q': clean(m.group(2)), 'a': key_fill.get(n, '')})
        elif h.startswith('جدول المصطلحات'):
            rows = parse_table(body)
            ch['terms'] = [{'en': r[0], 'ar': r[1], 'def': r[2] if len(r) > 2 else ''} for r in rows[1:] if len(r) >= 2]
    return ch


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'book')
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, 'content')
    os.makedirs(os.path.join(out, 'ar'), exist_ok=True)
    problems = []
    for n in range(1, 12):
        md = os.path.join(src, 'ch%02d.md' % n)
        if not os.path.exists(md):
            problems.append('missing %s' % md)
            continue
        ch = extract(md)
        ch['n'] = n
        # validation
        if not ch['outcomes']:
            problems.append('ch%d: no learning outcomes' % n)
        if not ch['lab']:
            problems.append('ch%d: no lab card' % n)
        if len(ch['mcq']) == 0:
            problems.append('ch%d: no MCQs' % n)
        for q in ch['mcq']:
            if len(q['o']) != 4 or q['ok'] is None:
                problems.append('ch%d: MCQ %d has %d options / key %s' % (n, q['num'], len(q['o']), q['ok']))
        for f in ch['fill']:
            if not f['a']:
                problems.append('ch%d: fill %d has no answer' % (n, f['num']))
        for s in ch['sections']:
            if not s['idea']:
                problems.append('ch%d: section %s has no key idea' % (n, s['num']))
        json.dump(ch, open(os.path.join(out, 'ar', 'ch%02d.json' % n), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('ch%02d mcq=%d fill=%d acts=%d boxes=%d terms=%d secs=%d case=%d' % (
            n, len(ch['mcq']), len(ch['fill']), len(ch['activities']), len(ch['boxes']), len(ch['terms']),
            len(ch['sections']), len(ch['case'].get('parts', []))))
    for p in problems:
        print('!!', p)


if __name__ == '__main__':
    main()
