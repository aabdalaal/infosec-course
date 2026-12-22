#!/usr/bin/env python3
"""يدمج المشاهد المتدرّجة في مصادر التطبيق: src/template.html وtools/build.py.

يُشغَّل بعد سكربتات build.py في مجلّدات المشاهد، ثمّ يُبنى التطبيق كالمعتاد (tools/build.py في الجذر).
كلّ تعديلٍ محصورٌ بين علامتين، فإعادة التشغيل تستبدل الكتل ولا تكرّرها.
ومع --check-html <مسار> يطبّق التعديلات نفسها على نسخةٍ من index.html المبنيّ للاختبار فقط.
"""
import os, re, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
# ملفّات بيانات المشاهد، نسبةً إلى مجلّد scenes/
SCENE_FILES = ['diffie-hellman/scene_data_dh_ch5.js', 'diffie-hellman/scene_data_mitm_ch5.js', 'tls13/scene_data_tls13_ch5.js', 'arp/scene_data_arp_ch6.js', 'tcp/scene_data_tcp_ch6.js', 'reflection/scene_data_reflect_ch6.js', 'sqli/scene_data_sqli_ch8.js', 'kerberos/scene_data_kerb_ch7.js', 'passkeys/scene_data_passkey_ch7.js', 'xss/scene_data_xss_ch8.js', 'csrf/scene_data_csrf_ch8.js']
# [موضع المخطّط في DIAGRAMS، معرّفه، المشهد]: إن وُجد مخطّطٌ بالمعرّف نفسه حلّ المشهد محلّه، وإلّا أُضيف
SLOTS = [[4, 'dh_exchange', 'dh_ch5'], [4, 'dh_mitm', 'mitm_ch5'], [8, 'tls_handshake', 'tls13_ch5'], [2, 'arp_mitm', 'arp_ch6'], [1, 'tcp_handshake', 'tcp_ch6'], [2, 'dos_reflection', 'reflect_ch6'], [6, 'sqli_flow', 'sqli_ch8'], [9, 'kerberos_flow', 'kerb_ch7'], [9, 'passkey_phishing', 'passkey_ch7'], [6, 'xss_flow', 'xss_ch8'], [6, 'csrf_flow', 'csrf_ch8']]
# المشاهد التي لا مخطّط قديماً لها: موضعها في DIAGRAM_MAP بعد ما يسبقها في الفصل
MAP = [("[4, 'dh_exchange'], ", "[4, 'dh_exchange'], [4, 'dh_mitm'], "),
       ("[2, 'arp_mitm']]", "[2, 'arp_mitm'], [2, 'dos_reflection']]"),
       ("[[9, 'aaa_flow'], [9, 'kerberos_flow']]", "[[9, 'aaa_flow'], [9, 'passkey_phishing'], [9, 'kerberos_flow']]"),
       ("[[6, 'sqli_flow'], ", "[[6, 'sqli_flow'], [6, 'xss_flow'], "),
       ("[6, 'xss_flow'], [5, ", "[6, 'xss_flow'], [6, 'csrf_flow'], [5, ")]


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


def once(text, old, new):
    """تعديلٌ صغير يُطبَّق مرّة واحدة: إن كان مطبَّقاً تُرك."""
    if new in text: return text
    assert text.count(old) == 1, 'يُتوقَّع موضعٌ واحد بالضبط: %r (وُجد %d)' % (old[:70], text.count(old))
    return text.replace(old, new, 1)


def patch_template(t):
    css = read(os.path.join(HERE, 'scene_css.css'))
    js = read(os.path.join(HERE, 'scene_engine.js')) + '\n' + ''.join(read(os.path.join(HERE, '..', f)) for f in SCENE_FILES)
    # 1) التنسيق والمحرّك والبيانات: كتلتان معرَّفتان قبل شيفرة التطبيق
    t = block(t, '<style id="scene-css">\n', '</style><!-- /scene-css -->\n', css, '</head>')
    t = block(t, '<script id="scene-engine">\n', '</script><!-- /scene-engine -->\n', js, '<script>\n/* ===== معلومات النسخة')
    # 2) تسجيل المشاهد في DIAGRAMS قبل إعادة توزيع المخطّطات على الفصول؛ يبقى المخطّط القديم إن تعذّر تحميل المحرّك
    reg = ('(function(){\n'
           '  if (typeof SCENES === \'undefined\' || typeof SceneUI === \'undefined\') return;\n'
           '  ' + json.dumps(SLOTS) + '.forEach(function(s){\n'
           '    var D = SCENES[s[2]]; if (!D) return;\n'
           '    var list = DIAGRAMS[s[0]] || (DIAGRAMS[s[0]] = []);\n'
           '    var def = { id: s[1], type: \'scene\', scene: s[2], title_ar: D.title, title_en: D.title_en || D.title };\n'
           '    var i = -1; list.forEach(function(d, k){ if (d.id === s[1]) i = k; });\n'
           '    if (i >= 0) list[i] = def; else list.push(def);\n'
           '  });\n'
           '})();\n')
    t = block(t, '/* ===== مشاهد متدرّجة (scenes/): تحلّ محلّ المخطّط المقابل إن حُمّل المحرّك ===== */\n',
              '/* ===== /مشاهد متدرّجة ===== */\n', reg, '/* ===== إعادة توزيع المخطّطات التفاعلية')
    # 3) النوع scene يمرّ في دالّة التحميل
    t = once(t, "return { id:d.id, title:(L?d.title_ar:d.title_en), type:'interactive', steps:d.steps,",
                "return { id:d.id, title:(L?d.title_ar:d.title_en), type:(d.type==='scene'?'scene':'interactive'), scene:d.scene, steps:d.steps,")
    # 4) فرعٌ في دالّة العرض يضع العنصر النائب
    t = once(t, "    } else if (d.type === 'steps' || d.type === 'legacy' || !d.type) {",
                "    } else if (d.type === 'scene' && typeof SceneUI !== 'undefined') {\n      html += SceneUI.placeholder(key, d);\n\n"
                "    } else if (d.type === 'steps' || d.type === 'legacy' || !d.type) {")
    # 5) تركيب المشاهد بعد إدراج الدرس (ويُعاد عند تبديل اللغة، لأنّ toggleLang يستدعي openModule)
    t = once(t, "document.getElementById('diagram-mount').innerHTML=renderDiagramsInLesson(id);",
                "document.getElementById('diagram-mount').innerHTML=renderDiagramsInLesson(id);\n"
                "  if(typeof SceneUI!=='undefined') SceneUI.mountAll(document.getElementById('diagram-mount'));")
    return t


def patch_build(b):
    for old, new in MAP: b = once(b, old, new)
    return b


def patch_built_html(h):
    """للاختبار فقط: index.html المبنيّ فيه DIAGRAM_MAP بصيغة JSON."""
    h = patch_template(h)
    for old, new in MAP: h = once(h, old.replace("'", '"'), new.replace("'", '"'))
    return h


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--check-html':
        out = patch_built_html(read(sys.argv[2]))
        open(sys.argv[3], 'w', encoding='utf-8').write(out)
        print('نسخة اختبار:', sys.argv[3]); sys.exit(0)
    tp, bp = os.path.join(ROOT, 'src', 'template.html'), os.path.join(ROOT, 'tools', 'build.py')
    # يُقرأ الملفّ ويُعدَّل كاملاً قبل أن يُفتح للكتابة
    t, b = patch_template(read(tp)), patch_build(read(bp))
    open(tp, 'w', encoding='utf-8').write(t)
    open(bp, 'w', encoding='utf-8').write(b)
    print('دُمج المشهدان في', tp, 'و', bp)
