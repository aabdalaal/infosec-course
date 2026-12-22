"""أدوات مشتركة لسكربتات بناء المشاهد: كتابة ملفّ البيانات وصفحة المراجعة، وفحوص النصوص."""
import json, os, re

ENGINE = os.path.dirname(os.path.abspath(__file__))


def read(p): return open(p, encoding='utf-8').read()


def strings(o, out=None):
    out = [] if out is None else out
    if isinstance(o, dict):
        for v in o.values(): strings(v, out)
    elif isinstance(o, list):
        for v in o: strings(v, out)
    elif isinstance(o, str): out.append(o)
    return out


def check_structure(d):
    """كلّ خطوة كاملة باللغتين، وكلّ شارةٍ أو حزمةٍ تشير إلى ما هو معرَّف."""
    for i, st in enumerate(d['steps']):
        for k in ('title', 'caption'):
            assert st.get(k) and st.get(k + '_en'), (d['id'], i, k)
        p = st.get('predict')
        assert p and p.get('q_en') and p.get('why_en') and len(p['opts']) == 3, (d['id'], i, 'predict')
        assert sum(1 for o in p['opts'] if o.get('ok')) == 1 and all(o.get('t_en') for o in p['opts']), (d['id'], i, 'opts')
        for b in st.get('badges', []) + list(st.get('at', {})): assert b in d.get('pills', {}) or b in d.get('badgePos', {}), (d['id'], i, b)
        for f in st.get('flows', []):
            for h in f['p']: assert h in d['pos'], (d['id'], i, h)
            if isinstance(f.get('d'), (int, float)) is False: raise AssertionError((d['id'], i, 'd'))
        for x in st.get('at', {}).values():
            if isinstance(x, dict): assert x['f'] < len(st.get('flows', [])), (d['id'], i, x)
        for pu in st.get('pulses', []):
            assert pu['h'] in d['pos'], (d['id'], i, pu)
            if isinstance(pu['t'], dict): assert pu['t']['f'] < len(st.get('flows', [])), (d['id'], i, pu)
        kn = st.get('know')
        if kn:
            for r in kn['rows']: assert len(r['c']) == len(kn['cols']), (d['id'], i, r.get('k'))
    for s in d.get('notes', []):
        for it in s['items']: assert it.get('t') and it.get('t_en'), (d['id'], 'notes')


def forbid(d, patterns):
    for s in strings(d):
        for f in patterns:
            assert not re.search(f, s), 'نصٌّ مرفوض (%s) في: %s' % (f, s)


def write_scene(out_dir, d):
    js = 'SCENES.%s = %s;\n' % (d['id'], json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    open(os.path.join(out_dir, 'scene_data_%s.js' % d['id']), 'w', encoding='utf-8').write(js)
    return js


def write_page(out_dir, title, crumb, scenes):
    """scenes: [(بيانات المشهد، تسمية زرّه بالعربية، بالإنجليزية)]"""
    data = ''.join(write_scene(out_dir, d) for d, _, _ in scenes)
    page = read(os.path.join(ENGINE, 'review_template.html'))
    meta = {'crumb': crumb, 'scenes': [{'id': d['id'], 'ar': ar, 'en': en} for d, ar, en in scenes]}
    page = (page.replace('/*TITLE*/', title).replace('/*CSS*/', read(os.path.join(ENGINE, 'scene_css.css')))
                .replace('/*ENGINE*/', read(os.path.join(ENGINE, 'scene_engine.js'))).replace('/*DATA*/', data)
                .replace('/*PAGE*/', json.dumps(meta, ensure_ascii=False)))
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page)


# ---------------------------------------------------------------- أدوات كتابة المشهد باللغتين
def T(ar, en): return {'ar': ar, 'en': en}


def tx(o, key, v):
    """يكتب الحقل ومقابله الإنجليزي (key وkey_en) من زوجٍ T(ar, en)."""
    o[key] = v['ar']; o[key + '_en'] = v['en']; return o


def step(title, caption, **kw):
    s = {}; tx(s, 'title', title); tx(s, 'caption', caption); s.update(kw); return s


def pred(q, right, wrong1, wrong2, why):
    p = tx(tx({}, 'q', q), 'why', why)
    p['opts'] = [tx({'ok': True}, 't', right), tx({'ok': False}, 't', wrong1), tx({'ok': False}, 't', wrong2)]
    return p


def chip(k, v, t): return tx(tx({'t': t}, 'k', k), 'v', v)


def row(who=None, k=None, v=None, x=None, hl=False):
    r = {}
    if who: r['who'] = who
    if k: tx(r, 'k', k)
    if v is not None: r['v'] = v
    if x: tx(r, 'x', x)
    if hl: r['hl'] = True
    return r


def calc(h, rows, col, note=None):
    c = tx({'col': col, 'rows': rows}, 'h', h)
    if note: tx(c, 'note', note)
    return c


def cell(v, n=None):
    return v if n is None else tx({'v': v}, 'n', n)


def krow(k, cells, s=None):
    r = tx({'c': cells}, 'k', k)
    if s: r['s'] = s
    return r


def notes(*sections):
    """sections: (عنوان T، [نصوص T])"""
    return [tx({'items': [tx({}, 't', it) for it in items]}, 'h', h) for h, items in sections]
