#!/usr/bin/env python3
"""اختبار النماذج التفاعلية آلياً: اللغتان × العروض 820 و390 و360 × الحركة العادية والمخفّفة.

    python3 models/engine/test.py                 # صفحة المراجعة models/index.html
    python3 models/engine/test.py keys access     # نماذج بعينها

لكلّ نموذجٍ طريقٌ مكتوب يمرّ بحالاته، وبعد كلّ خطوةٍ فيه يُفحص: أخطاء وحدة التحكّم، والفيض الأفقيّ، واللافتات (داخل المسرح
ولا تتراكب)، والنصّ (لا undefined ولا مقطع لاتينيّ مقلوب)، وأزرار اللمس. ثمّ تُقابل نتائج المنطق بما في الكتاب.
يطبع كلّ مشكلة سطراً كاملاً. ويحتاج Playwright ومتصفح Chrome.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = 'file://' + os.path.abspath(os.path.join(HERE, '..', 'index.html'))
WIDTHS = [820, 390, 360, 328]  # 328 تعطي عرض المسرح نفسه داخل التطبيق على هاتفٍ عرضه 375

HELP = r"""
window.TXT = s => (s || '').replace(/[\u2066-\u2069\u2060]/g, '').replace(/\u00A0/g, ' ');
/* ينقر زرّاً بنصّه أو بوصفه لقارئ الشاشة */
window.B = (t, n) => { const b = [...document.querySelectorAll('.mdl button')].filter(b => !b.disabled && b.offsetParent && TXT(b.textContent + ' ' + (b.getAttribute('aria-label') || '')).includes(t)); if (!b.length) throw new Error('لا زرّ: ' + t); b[n || 0].click(); };
window.PICK = (i, v) => { const s = document.querySelectorAll('.mdl-pick select')[i]; s.value = v; s.dispatchEvent(new Event('change')); };
window.OUT = () => { const o = document.querySelector('.mdl-say'); return o && !o.hidden ? [o.className.replace('mdl-say ', ''), TXT(o.textContent)] : ['', '']; };
"""

PROBE = r"""
() => {
  const el = document.querySelector('.mdl'), out = [], R = e => e.getBoundingClientRect();
  const shown = e => e.offsetParent && getComputedStyle(e).display !== 'none' && +getComputedStyle(e).opacity > .3;
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) out.push('تمرير أفقيّ للصفحة');
  const st = R(el.querySelector('.mdl-stage')), tags = [...el.querySelectorAll('.mdl-tag')].filter(shown).map(e => ({ r: R(e), t: TXT(e.textContent) || e.dataset.tag }));
  for (const a of tags) if (a.r.left < st.left - 1 || a.r.right > st.right + 1 || a.r.top < st.top - 1 || a.r.bottom > st.bottom + 1) out.push('لافتة خارج المسرح: ' + a.t);
  const hint = el.querySelector('.mdl-hint:not(.off)'); if (hint && shown(hint)) tags.push({ r: R(hint), t: 'تلميح السحب' });
  for (let i = 0; i < tags.length; i++) for (let j = i + 1; j < tags.length; j++) { const a = tags[i].r, b = tags[j].r; if (a.left < b.right - 2 && b.left < a.right - 2 && a.top < b.bottom - 2 && b.top < a.bottom - 2) out.push('تراكب لافتتين: «' + tags[i].t + '» و«' + tags[j].t + '»'); }
  if (/undefined|NaN|\[object|null/.test(el.textContent)) out.push('نصٌّ معطوب: ' + el.textContent.match(/.{0,30}(undefined|NaN|\[object|null).{0,20}/)[0]);
  if (/—/.test(el.textContent)) out.push('شرطة طويلة في النصّ');
  for (const e of el.querySelectorAll('button:not(.mdl-zone), select, summary')) { if (!e.offsetParent) continue; const r = R(e); if (r.height < 33) out.push('هدف لمسٍ صغير (' + Math.round(r.height) + '): ' + TXT(e.textContent).slice(0, 30)); if (e.scrollWidth > e.clientWidth + 2 && e.tagName !== 'SELECT') out.push('نصّ زرٍّ مقصوص: ' + TXT(e.textContent).slice(0, 40)); }
  for (const e of el.querySelectorAll('.mdl-zone')) if (e.style.display !== 'none' && !e.getAttribute('aria-label')) out.push('زرٌّ شفّاف بلا وصف');
  for (const e of el.querySelectorAll('.mdl-pdu div.on, .mdl-pdu div.off')) if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) out.push('خانة وحدة البيانات تفيض: ' + TXT(e.textContent));
  const cv = el.querySelector('canvas'), g = cv.getContext('2d'), d = g.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 3; i < d.length; i += 400) if (d[i]) n++; if (n < 200) out.push('المسرح فارغ');
  if (el.lang === 'ar') {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let t;
    while ((t = w.nextNode())) {
      if (!t.parentElement.offsetParent || t.parentElement.closest('[dir=ltr],select')) continue;
      const s = t.data; let i = -1;
      if (/[\u0621-\u064A]/.test(s) && /[A-Za-z]/.test(s.replace(/\u2066[^\u2069]*\u2069/g, ''))) out.push('لاتينيٌّ غير معزول: «' + s.slice(0, 50) + '»');
      while ((i = s.indexOf('\u2066', i + 1)) >= 0) {
        const j = s.indexOf('\u2069', i); if (j < i + 3) continue; const q = (a, b) => { const r = document.createRange(); r.setStart(t, a); r.setEnd(t, b); return r.getClientRects()[0]; }, a = q(i + 1, i + 2), b = q(j - 1, j);
        if (a && b && Math.abs(a.top - b.top) < 4 && a.left >= b.left) out.push('اتّجاه مقلوب: «' + s.slice(i + 1, j) + '»');
      }
    }
  }
  return out;
}
"""

# الطرق: [العربية، الإنجليزية، زمن الانتظار بالحركة العادية]
WALK = {
    'cia': [("B('السريّة')", "B('Confidentiality')", 1500), ("B('التشفير')", "B('Encryption')", 1500), ("B('الواقعة التالية')", "B('Next')", 700), ("B('السريّة')", "B('Confidentiality')", 1500)],
    'depth': [("B('أطلق الهجوم')", "B('Launch the attack')", 3600), ("B('المصادقة متعددة العوامل')", "B('Multi-factor authentication')", 700), ("B('أطلق الهجوم')", "B('Launch the attack')", 3800), ("B('رسالة تصيّد')", "B('A phishing email')", 700), ("B('أطلق الهجوم')", "B('Launch the attack')", 3600), ("B('حاسوبٌ محمول')", "B('A stolen laptop')", 700), ("B('أطلق الهجوم')", "B('Launch the attack')", 3600)],
    'malware': [("B('أطلق العيّنة')", "B('Release the specimen')", 3900), ("B('التوعية')", "B('Awareness')", 700), ("B('المراقبة السلوكية')", "B('Behaviour monitoring')", 700), ("B('أطلق العيّنة')", "B('Release the specimen')", 3000), ("B('الحمولة:')", "B('Payload:')", 600), ("B('التوعية')", "B('Awareness')", 500), ("B('أطلق العيّنة')", "B('Release the specimen')", 3600)]
               + [(f"document.querySelectorAll('.mdl-seg.def [aria-pressed=true]').forEach(b=>b.click());B('{x}');B('{y}')", f"document.querySelectorAll('.mdl-seg.def [aria-pressed=true]').forEach(b=>b.click());B('{u}');B('{v}')", 700)
                  for x, y, u, v in (('التوعية', 'الترقيع', 'Awareness', 'Patching'), ('الترقيع', 'المراقبة السلوكية', 'Patching', 'Behaviour'), ('المراقبة السلوكية', 'النسخ الاحتياطي', 'Behaviour', 'Backups'), ('النسخ الاحتياطي', 'تشفير المخزّن', 'Backups', 'Encrypting'))],
    'keys': [(f"B('{a}');B('أرسل الصندوق')", f'B("{e}");B("Send the box")', 2500) for a, e in (('المفتاح المشترك', 'The shared key'), ('مفتاح بوب العام', "Bob's public key"), ('مفتاح أليس الخاص', "Alice's private key"), ('مفتاح أليس العام', "Alice's public key"))]
            + [("B('كم مفتاحاً')", "B('How many keys')", 700), ("B('30,000')", "B('30,000')", 500), ("B('غير متناظر')", "B('Asymmetric')", 900)],
    'layers': [("B('الطبقة التالية')", "B('Next layer')", 700)] * 6 + [("for(let i=0;i<7;i++)B('الطبقة التالية')", "for(let i=0;i<7;i++)B('Next layer')", 800), ("B('TCP/IP: أربع')", "B('TCP/IP: four')", 900), ("for(let i=0;i<3;i++)B('الطبقة التالية')", "for(let i=0;i<3;i++)B('Next layer')", 700),
               ("B('من يقرأ')", "B('Who reads')", 1300), ("B('الموجّه')", "B('Router')", 1300), ("B('جدار الحماية القائم على تصفية الحزم')", "B('Packet-filtering')", 1300), ("B('الفحص العميق')", "B('Deep packet')", 1400)],
    'access': [("PICK(0,'anon');B('أرسل الطلب')", "PICK(0,'anon');B('Send the request')", 1700), ("PICK(0,'reg');PICK(3,'no');B('أرسل الطلب')", "PICK(0,'reg');PICK(3,'no');B('Send the request')", 2800), ("PICK(3,'ok');PICK(0,'yousef');B('أرسل الطلب')", "PICK(3,'ok');PICK(0,'yousef');B('Send the request')", 4000), ("PICK(0,'bak');PICK(2,'s');B('أرسل الطلب')", "PICK(0,'bak');PICK(2,'s');B('Send the request')", 4600),
               ("B('تعريف السياسة')", "B('Defining the policy')", 700), ("B('عموداً عموداً')", "B('By column')", 900), ("B('صفّاً صفّاً')", "B('By row')", 900), ("B('كاملةً')", "B('Whole')", 900), ("B('الكتابة')", "B('Write')", 500)],
    'threatmap': [("B('التهديد التالي')", "B('Next threat')", 800), ("B('كلّ طلبٍ مشروع')", "B('Every request')", 300), ("B('لا أحد يسمع')", "B('Nobody hears')", 400), ("B('TLS وHTTPS')", "B('TLS and HTTPS')", 800), ("B('8. ')", "B('8. ')", 800), ("B('أظهر المصفوفة')", "B('Show the whole matrix')", 400)],
}


def logic(pg):
    """المنطق في مقابل الكتاب، بالحركة المخفّفة (النتيجة فوراً)."""
    bad = []
    def open_(m): pg.goto('about:blank'); pg.goto(PAGE + '#m=%s&ar' % m); pg.wait_for_timeout(250)
    # القسم 7.1: كلّ خلايا المصفوفة، ذاتاً وفعلاً وكائناً
    book = {'sara': {'g': 'rw', 'l': 'rw', 's': '', 'p': 'p'}, 'yousef': {'g': '', 'l': 'r', 's': '', 'p': 'p'}, 'reg': {'g': 'ra', 'l': '', 's': 'rw', 'p': 'p'}, 'bak': {'g': 'r', 'l': 'r', 's': 'r', 'p': ''}}
    open_('access'); n = 0
    for w in book:
        for o in book[w]:
            for k in 'rwap':
                pg.evaluate("([w,k,o])=>{PICK(0,w);PICK(1,k);PICK(2,o);B('أرسل الطلب')}", [w, k, o]); n += 1
                got = pg.evaluate('OUT()')[0]
                if (got == 'ok') != (k in book[w][o]): bad.append('access: %s %s %s أعطى %s' % (w, k, o, got))
    # القسمان 5.4 و5.5: من يفتح ماذا، وصيغة العدّ
    open_('keys')
    for key, want in (('المفتاح المشترك', ('✓', '✕')), ('مفتاح بوب العام', ('✓', '✕')), ('مفتاح أليس الخاص', ('✓', '✓')), ('مفتاح أليس العام', ('✕', '✕'))):
        pg.evaluate("k=>{B(k);B('أرسل الصندوق')}", key); pg.wait_for_timeout(60)
        got = tuple('✓' if '✓' in pg.evaluate("t=>TXT(document.querySelector('[data-tag='+t+']').textContent)", t) else '✕' for t in ('rB', 'rE'))
        if got != want: bad.append('keys: %s أعطى %s' % (key, got))
    pg.evaluate("B('كم مفتاحاً')")
    for u, want in (('100', '4,950'), ('30,000', '449,985,000')):
        pg.evaluate('u=>B(u)', u); pg.wait_for_timeout(60)
        got = pg.evaluate("TXT(document.querySelector('[data-tag=cnt] .mdl-big').textContent)")
        if got != want: bad.append('keys: %s مستخدم = %s' % (u, got))
    # القسم 6.2: التهديدات الاثنا عشر تُحلّ كلّها، وكلّ بديلٍ خاطئ يُردّ
    open_('threatmap')
    pg.evaluate("""() => { let guard = 0; while (guard++ < 200) { const o = [...document.querySelectorAll('.mdl-opts button:not(:disabled)')]; if (o.length && o[0].offsetParent) { o[o.length - 1].click(); continue; } const b = [...document.querySelectorAll('.mdl-btns .go')].filter(x => x.offsetParent)[0]; if (!b) break; b.click(); } }""")
    if 'اكتملت الخريطة' not in pg.evaluate("TXT(document.querySelector('.mdl-dots').textContent)"): bad.append('threatmap: لم تكتمل الخريطة')
    # القسم 3.5: كلّ عيّنةٍ مع كلّ مضادّين تعطي حكماً ونصّاً
    open_('malware'); seen = set()
    for a in range(5):
        for b in range(3):
            for c in range(4):
                for pair in (('التوعية', 'الترقيع'), ('المراقبة السلوكية', 'النسخ الاحتياطي'), ('تشفير المخزّن', 'النسخ الاحتياطي')):
                    pg.evaluate("p=>{p.forEach(x=>B(x));B('أطلق العيّنة')}", list(pair)); r = pg.evaluate('OUT()'); seen.add(r[1]); n += 1
                    if r[0] not in ('ok', 'bad') or len(r[1]) < 30: bad.append('malware: نتيجة ناقصة %s' % r)
                    pg.evaluate("p=>p.forEach(x=>B(x))", list(pair))
                pg.evaluate("B('الحمولة:')")
            pg.evaluate("B('المُحفِّز:')")
        pg.evaluate("B('آلية العدوى:')")
    print('منطق: %d حالة، ومن نتائج البرمجية الخبيثة %d نصّاً مختلفاً' % (n, len(seen)))
    return bad


def walk(job):
    """نموذجٌ واحد بلغةٍ وعرضٍ وحركة: يسير في طريقه ويفحص بعد كلّ خطوة."""
    m, lang, w, motion = job; problems, steps, errs = [], 0, []
    tag = '%s %s %d %s' % (m, lang, w, 'مخفّفة' if motion == 'reduce' else 'عادية')
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': w, 'height': 900 if w > 500 else 760}, reduced_motion=motion, device_scale_factor=1); ctx.add_init_script(HELP)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda x: errs.append(x.text) if x.type == 'error' else None)
        pg.goto(PAGE + '#m=%s&%s' % (m, lang)); pg.wait_for_timeout(1200 if motion != 'reduce' else 250)
        for i, s in enumerate([None] + WALK[m]):
            if s:
                try: pg.evaluate(s[0 if lang == 'ar' else 1])
                except Exception as e: problems.append('%s خطوة %d: %s' % (tag, i, str(e).split('\n')[0])); break
                pg.wait_for_timeout(s[2] if motion != 'reduce' else 120)
            steps += 1
            problems += ['%s خطوة %d: %s' % (tag, i, r) for r in pg.evaluate(PROBE)]
        br.close()
    return steps, problems + ['%s: خطأ في وحدة التحكّم: %s' % (tag, e) for e in errs]


def rules(_):
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 820, 'height': 900}, reduced_motion='reduce'); ctx.add_init_script(HELP); bad = logic(ctx.new_page()); br.close()
    return bad


def main():
    want = sys.argv[1:] or list(WALK)
    jobs = [(m, lang, w, motion) for motion in ('no-preference', 'reduce') for m in want for lang in ('ar', 'en') for w in WIDTHS]
    with ProcessPoolExecutor(max_workers=min(8, 2 * (os.cpu_count() or 2))) as ex:
        extra = ex.submit(rules, 0) if len(want) == len(WALK) else None
        done = list(ex.map(walk, jobs)); problems = [p for _, ps in done for p in ps] + (extra.result() if extra else [])
    print('خطوات فُحصت:', sum(n for n, _ in done)); print('عدد المشكلات:', len(problems))
    for p in dict.fromkeys(problems): print(p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
