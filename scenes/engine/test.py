#!/usr/bin/env python3
"""اختبار المشهدين آلياً: اللغتان × العروض 820 و390 و360 × الحركة العادية والمخفّفة.
يفحص التراكب، واتّساع النصّ، والفيض، ومجال النظر، والاتجاه، وأخطاء وحدة التحكّم،
ويلتقط صوراً ثابتة لكلّ خطوة. يطبع كلّ مشكلة سطراً كاملاً، ولا يختصر شيئاً.
"""
import sys, os, json
from playwright.sync_api import sync_playwright

# الاستعمال: python3 test.py <مجلّد المشهد>  (فيه index.html المبنيّ)، وتُحفظ الصور في <المجلّد>/shots
DIR = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
PAGE = 'file://' + os.path.join(DIR, 'index.html')
SHOTS = os.path.join(DIR, 'shots')
os.makedirs(SHOTS, exist_ok=True)
WIDTHS = [820, 390, 360]

PROBE = r"""
() => {
  const el = document.querySelector('.scn'), svg = el.querySelector('.scn-svg'), out = [];
  const R = e => e.getBoundingClientRect();
  const hit = (a, b, m = 0) => a.left < b.right - m && b.left < a.right - m && a.top < b.bottom - m && b.top < a.bottom - m;
  const vis = e => { for (let x = e; x && x !== svg; x = x.parentNode) { const cs = getComputedStyle(x); if (cs.display === 'none' || +cs.opacity === 0 || x.classList.contains('gone')) return false; } return true; };
  // الشارات واللوحات الظاهرة في الحالة النهائية للخطوة
  const pills = [...svg.querySelectorAll('g.fx.on')].filter(g => /-b-/.test(g.id)).map(g => ({ id: g.id, r: R(g.querySelector('rect') || g), g }));
  const plates = [...svg.querySelectorAll('g.tag')].filter(vis).map(g => ({ id: g.id, r: R(g.querySelector('path')), g }));
  const objs = [...svg.querySelectorAll('g.obj')].filter(vis).map(g => ({ id: g.id, r: R(g), g }));
  const labels = pills.concat(plates);
  for (let i = 0; i < labels.length; i++) for (let j = i + 1; j < labels.length; j++)
    if (hit(labels[i].r, labels[j].r, 1)) out.push('تراكب: ' + labels[i].id + ' مع ' + labels[j].id);
  // شارةٌ على جسم شخصيةٍ أو جهاز: نقيس قرص الشخصية ومجسّمها لا ظلّها
  for (const p of pills) for (const o of objs) {
    const body = [...o.g.querySelectorAll('ellipse,path,circle,polygon,rect')].filter(x => !(x.getAttribute('filter') || '').includes('soft') && x.getAttribute('opacity') !== '.2' && x.getAttribute('opacity') !== '.07');
    for (const b of body) { if (hit(p.r, R(b), 1)) { out.push('شارة على جسم: ' + p.id + ' فوق ' + o.id); break; } }
  }
  // لافتات الحزم الثابتة (الحركة المخفّفة): لا تتراكب ولا تغطّي لافتةً أو نصّ السحابة
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const pk = [...svg.querySelectorAll('[id$="pkl"] rect')].filter(r => r.getAttribute('height') === '15').map((r, i) => ({ id: 'حزمة' + (i + 1) + ' «' + r.parentNode.textContent + '»', r: R(r) }));
    const toks = objs.filter(o => o.g.querySelector('text') && o.g.querySelector('text').textContent.length === 1).map(o => ({ id: 'شخصية ' + o.id, r: R(o.g) }));
    const cloud = [...svg.querySelectorAll('[id$="o-C"] text')].map(t => ({ id: 'نصّ السحابة', r: R(t) }));
    for (let i = 0; i < pk.length; i++) {
      for (let j = i + 1; j < pk.length; j++) if (hit(pk[i].r, pk[j].r, 1)) out.push('تراكب حزمتين: ' + pk[i].id + ' مع ' + pk[j].id);
      for (const o of labels.concat(cloud, toks)) if (hit(pk[i].r, o.r, 1)) out.push('لافتة حزمة تغطّي: ' + pk[i].id + ' ← ' + o.id);
    }
  }
  // لافتةٌ أو شارة تتجاوز حدود الرسم فتُقصّ
  const box = R(svg);
  for (const l of labels) if (l.r.left < box.left - .5 || l.r.right > box.right + .5 || l.r.top < box.top - .5 || l.r.bottom > box.bottom + .5) out.push('لافتة مقصوصة عند حافة الرسم: ' + l.id);
  // أسهم الاتّجاه: موجودةٌ حيث توجد حزم، ولا تقع تحت شارة أو لافتة أو علامة إسقاط
  const dirs = [...svg.querySelectorAll('path.dir')].map(d => ({ id: 'سهم', r: R(d) }));
  if (svg.querySelector('[id$="pk"]').children.length && !dirs.length) out.push('خطوةٌ فيها حزم بلا سهم اتّجاه');
  const drops = [...svg.querySelectorAll('[id$="b-drop"] circle')].map(c => ({ id: 'علامة ✕', r: R(c) }));
  for (const d of dirs) for (const o of labels.concat(drops)) if (hit(d.r, o.r, 3)) out.push('سهم اتّجاه تحت: ' + o.id);
  // اتّساع النصّ داخل إطاره
  for (const l of labels) for (const t of l.g.querySelectorAll('text')) {
    const tr = R(t), fr = l.r;
    if (tr.left < fr.left + 1 || tr.right > fr.right - 1) out.push('نصّ يفيض عن إطاره: ' + l.id + ' «' + t.textContent + '»');
  }
  // الفيض الأفقيّ في الصفحة والبطاقات والجداول
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) out.push('تمرير أفقيّ للصفحة: ' + document.documentElement.scrollWidth + ' > ' + document.documentElement.clientWidth);
  for (const c of el.querySelectorAll('.ac')) if (c.scrollWidth > c.clientWidth + 1) out.push('بطاقة أعرض من حاويتها: ' + c.querySelector('.ac-h').textContent);
  for (const c of el.querySelectorAll('.ac td, .ac th')) { const cr = R(c); for (const k of c.children) { const kr = R(k); if (kr.width && (kr.right > cr.right + 1 || kr.left < cr.left - 1)) out.push('خلية يفيض محتواها: «' + c.textContent.slice(0, 40) + '»'); } }
  // الاتجاه: في كلّ مقطعٍ لاتيني معزول يقع أوّل محرفٍ يسار آخر محرف
  if (el.getAttribute('lang') === 'ar') {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let n, checked = 0;
    while ((n = w.nextNode())) {
      const s = n.data; let i = -1;
      if (/\d\u2069,\u2066\d/.test(s) || (/[\u0621-\u064A]/.test(s) && /\d,\d/.test(s.replace(/\u2066[^\u2069]*\u2069/g, '')))) out.push('عددٌ قسمته الفاصلة فانقلب: «' + s.slice(0, 60) + '»');
      while ((i = s.indexOf('\u2066', i + 1)) >= 0) {
        const j = s.indexOf('\u2069', i); if (j < 0) break;
        const seg = s.slice(i + 1, j); if (seg.replace(/[\s.…]/g, '').length < 2) continue;
        const r1 = document.createRange(); r1.setStart(n, i + 1); r1.setEnd(n, i + 2);
        const r2 = document.createRange(); r2.setStart(n, j - 1); r2.setEnd(n, j);
        const a = r1.getClientRects()[0], b = r2.getClientRects()[0];
        if (!a || !b) continue;
        checked++;
        if (Math.abs(a.top - b.top) < 4 && !(a.left < b.left)) out.push('اتّجاه مقلوب: «' + seg + '»');
        if (Math.abs(a.top - b.top) >= 4) out.push('مقطع لاتيني منقسم على سطرين: «' + seg + '»');
      }
    }
    out.push('#bidi ' + checked);
  }
  // مجال النظر: الرسم كاملٌ فوق شريط الأزرار
  const fig = R(el.querySelector('.scn-fig')), nav = R(el.querySelector('.scn-nav'));
  if (window.__afterNext && (fig.top < -1 || fig.bottom > nav.top + 2)) out.push('الرسم خارج مجال النظر: أعلاه ' + Math.round(fig.top) + '، أسفله ' + Math.round(fig.bottom) + '، شريط الأزرار ' + Math.round(nav.top));
  return out;
}
"""


def main():
    problems, bidi = [], 0
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        _p = br.new_page(); _p.goto(PAGE); scenes = _p.evaluate('Object.keys(SCENES)'); _p.close()
        print('المشاهد:', scenes)
        for lang in ('ar', 'en'):
            for w in WIDTHS:
                for motion in ('no-preference', 'reduce'):
                    ctx = br.new_context(viewport={'width': w, 'height': 820 if w > 500 else 760}, reduced_motion=motion, device_scale_factor=1)
                    for sc in scenes:
                        pg = ctx.new_page(); errs = []
                        pg.on('pageerror', lambda e: errs.append(str(e)))
                        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
                        pg.goto(PAGE)
                        pg.evaluate("([l, s]) => { localStorage.setItem('scn:lang', l); localStorage.setItem('scn:scene', s); localStorage.removeItem('scn:' + s + ':step'); }", [lang, sc])
                        pg.reload(); pg.wait_for_timeout(200)
                        n = pg.evaluate('SCENES["%s"].steps.length' % sc)
                        for i in range(n):
                            if i: pg.click('.scn-next'); pg.wait_for_timeout(750); pg.evaluate('window.__afterNext = true')
                            res = pg.evaluate(PROBE)
                            tag = '%s %s %d %s خطوة %d' % (sc, lang, w, 'مخفّفة' if motion == 'reduce' else 'عادية', i + 1)
                            for r in res:
                                if r.startswith('#bidi'): bidi += int(r.split()[1])
                                else: problems.append(tag + ': ' + r)
                            if w == 820 or (w == 360 and motion == 'reduce'):
                                svg = pg.locator('.scn-svg')
                                if motion == 'reduce':
                                    svg.screenshot(path='%s/%s_%s_%d_reduced_s%d.png' % (SHOTS, sc, lang, w, i + 1))
                                else:
                                    P = pg.evaluate("(() => { const s = document.querySelector('.scn-svg'); const a = s.querySelector('animate,animateMotion'); return a ? parseFloat(a.getAttribute('dur')) : 0; })()")
                                    for nm, t in (('mid', None), ('end', P - 0.05 if P else 0)):
                                        if nm == 'mid':
                                            # منتصف طيران الحزمة الأولى
                                            t = pg.evaluate("(() => { const m = document.querySelector('.scn-svg animateMotion'); if (!m) return 0; const k = m.getAttribute('keyTimes').split(';').map(Number), d = parseFloat(m.getAttribute('dur')); return (k[1] + k[2]) / 2 * d; })()")
                                        pg.evaluate("t => { const s = document.querySelector('.scn-svg'); s.pauseAnimations(); s.setCurrentTime(t); }", t)
                                        pg.wait_for_timeout(60)
                                        svg.screenshot(path='%s/%s_%s_%d_%s_s%d.png' % (SHOTS, sc, lang, w, nm, i + 1))
                                    pg.evaluate("() => document.querySelector('.scn-svg').unpauseAnimations()")
                                    if lang == 'ar':
                                        pg.locator('.scn').screenshot(path='%s/%s_%s_%d_full_s%d.png' % (SHOTS, sc, lang, w, i + 1))
                        # الأسهم وحفظ الموضع
                        if w == 820 and motion == 'no-preference':
                            pg.click('.scn-prev'); pg.wait_for_timeout(300)
                            back = pg.evaluate("document.querySelector('.scn').__scnCur()")
                            pg.keyboard.press('ArrowLeft' if lang == 'ar' else 'ArrowRight'); pg.wait_for_timeout(600)
                            fwd = pg.evaluate("document.querySelector('.scn').__scnCur()")
                            if not (back == n - 2 and fwd == n - 1): problems.append('%s %s: الأسهم لا تعمل (%s، %s)' % (sc, lang, back, fwd))
                            pg.reload(); pg.wait_for_timeout(500)
                            if pg.evaluate("document.querySelector('.scn').__scnCur()") != n - 1: problems.append('%s %s: لم تُستعَد الخطوة بعد إعادة التحميل %s' % (sc, lang, pg.evaluate("[document.querySelector('.scn').__scnCur(), localStorage.getItem('scn:%s:step'), sessionStorage.getItem('t'), document.querySelector('.scn').getAttribute('data-scene')]" % sc)))
                        for e in errs: problems.append('%s %s %d: خطأ في وحدة التحكّم: %s' % (sc, lang, w, e))
                        pg.close()
                    ctx.close()
        br.close()
    print('مقاطع لاتينية فُحص اتّجاهها:', bidi)
    print('عدد المشكلات:', len(problems))
    for p in problems: print(p)   # كلّ سطرٍ كاملاً، بلا تلخيص
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
