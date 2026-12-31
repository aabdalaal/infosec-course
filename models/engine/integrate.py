#!/usr/bin/env python3
"""يدمج النماذج التفاعلية في قالب التطبيق: src/template.html.

يُشغَّل بعد models/build.py (وفيه فحص النصوص)، ثمّ يُبنى التطبيق كالمعتاد (tools/build.py في الجذر).
كلّ ما يكتبه محصورٌ بين علامتين، فإعادة التشغيل تستبدل الكتل ولا تكرّرها.
ومواضع النماذج في الفصول من DIAGRAM_MAP في tools/build.py.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..'))
import build as models  # noqa: E402  (models/build.py)

# [الفهرس الداخليّ في DIAGRAMS، معرّف المخطّط في DIAGRAM_MAP، النموذج]
SLOTS = [[0, 'cia_triad', 'cia'], [10, 'defense_depth', 'depth'], [7, 'malware_lifecycle', 'malware'], [3, 'sym_asym_m4', 'keys'],
         [1, 'osi_stack', 'layers'], [9, 'aaa_flow', 'access'], [5, 'integrative_matrix', 'threatmap']]
# ما يجب أن يكون في القالب حتى تعمل النماذج: فرع العرض، والتركيب، وصورة الشخصية من محرّك المشاهد
NEEDS = ["else if (d.type === 'model') html += ModelUI.placeholder(key, d);", "ModelUI.mountAll(document.getElementById('diagram-mount'));", 'charSVG: charSVG']


def read(p): return open(p, encoding='utf-8').read()


def block(text, start, end, body, before):
    """يستبدل الكتلة بين start وend إن وُجدت، وإلّا يدرجها قبل before."""
    new = start + body + end
    i = text.find(start)
    if i >= 0:
        j = text.index(end, i) + len(end)
        return text[:i] + new + text[j:]
    assert text.count(before) >= 1, 'لم يُعثر على موضع الإدراج: %r' % before[:60]
    return text.replace(before, new + before, 1)


def patch(t):
    js = models.sources()
    models.check(js)
    missing = [s[2] for s in SLOTS if not re.search(r'^MODELS\.%s = \{' % s[2], js, re.M)]
    assert not missing, 'نماذج لا ملفّ لها: %s' % missing
    t = block(t, '<style id="model-css">\n', '</style><!-- /model-css -->\n', read(os.path.join(HERE, 'model_css.css')), '</head>')
    t = block(t, '<script id="model-engine">\n', '</script><!-- /model-engine -->\n', js, '<script>\n/* ===== معلومات النسخة')
    reg = ('(function(){\n'
           '  ' + json.dumps(SLOTS) + '.forEach(function(s){\n'
           '    var D = MODELS[s[2]];\n'
           '    (DIAGRAMS[s[0]] || (DIAGRAMS[s[0]] = [])).push({ id: s[1], type: \'model\', model: s[2], title_ar: D.title, title_en: D.title_en });\n'
           '  });\n'
           '})();\n')
    t = block(t, '/* ===== نماذج تفاعلية (models/) ===== */\n', '/* ===== /نماذج تفاعلية ===== */\n', reg, '/* ===== إعادة توزيع المخطّطات التفاعلية')
    for s in NEEDS:
        assert s in t, 'ينقص القالب: %s (شغّل scenes/engine/integrate.py أوّلاً إن كان الناقص من محرّك المشاهد)' % s
    return t


if __name__ == '__main__':
    tp = os.path.join(ROOT, 'src', 'template.html')
    mp = read(os.path.join(ROOT, 'tools', 'build.py'))
    lost = [s[1] for s in SLOTS if "'%s'" % s[1] not in mp]
    assert not lost, 'معرّفات ليست في DIAGRAM_MAP: %s' % lost
    out = patch(read(tp))
    open(tp, 'w', encoding='utf-8').write(out)
    print('دُمج %d نماذج في %s (%d KB)' % (len(SLOTS), os.path.relpath(tp, ROOT), len(out.encode('utf-8')) // 1024))
