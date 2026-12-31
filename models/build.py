#!/usr/bin/env python3
"""يبني صفحة مراجعة النماذج التفاعلية: models/index.html، وفيها النماذج كلّها مرتّبةً على فصولها، وزرٌّ لتبديل اللغة.

الاستعمال: python3 models/build.py
ثمّ: python3 models/engine/integrate.py  لدمجها في src/template.html، و python3 tools/build.py لبناء التطبيق.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda *p: open(os.path.join(HERE, *p), encoding='utf-8').read()
# ترتيب النماذج: (الملفّ، معرّفه في MODELS، الفصل)
FILES = [('cia', 'cia', 1), ('depth', 'depth', 1), ('malware', 'malware', 3), ('keys', 'keys', 5), ('layers', 'layers', 6), ('access', 'access', 7), ('threatmap', 'threatmap', 8)]


def sources():
    """المحرّك ثمّ ملفّات النماذج الموجودة، بالترتيب."""
    return read('engine', 'model_engine.js') + '\n' + ''.join(read(f + '.js') + '\n' for f, _, _ in FILES if os.path.exists(os.path.join(HERE, f + '.js')))


def check(js):
    """قواعد الكتاب والمسرد في نصوص النماذج: لا شرطة طويلة، ولا مرادف مرفوض."""
    bad = [('—', 'شرطة طويلة'), ('ضابط', 'مرادف مرفوض: التدبير'), ('ضوابط', 'مرادف مرفوض: التدابير'), ('الرجل في', 'مرادف مرفوض: هجوم الوسيط'), ('الإتاحة', 'مرادف مرفوض: التوافر'),
           ('أقل الصلاحيات', 'مرادف مرفوض: الامتياز الأدنى'), ('التوثيق', 'مرادف مرفوض: المصادقة'), ('التفويض', 'مرادف مرفوض: التخويل'), ('الجدار الناري', 'مرادف مرفوض: جدار الحماية'), ('المتماثل', 'مرادف مرفوض: المتناظر')]
    text = re.sub(r'/\*.*?\*/', '', js, flags=re.S)
    out = ['%s: «%s»' % (why, text[max(0, m.start() - 30):m.end() + 20].replace('\n', ' ')) for w, why in bad for m in re.finditer(re.escape(w), text)]
    if out:
        raise SystemExit('نصوصٌ تخالف قواعد الكتاب:\n  ' + '\n  '.join(out))


if __name__ == '__main__':
    js = sources()
    check(js)
    scene = open(os.path.join(HERE, '..', 'scenes', 'engine', 'scene_engine.js'), encoding='utf-8').read()
    have = [(i, ch) for f, i, ch in FILES if os.path.exists(os.path.join(HERE, f + '.js'))]
    page = read('engine', 'review_template.html').replace('/*CSS*/', read('engine', 'model_css.css')).replace('/*SCENE*/', scene).replace('/*MODELS*/', js).replace('/*LIST*/', json.dumps(have))
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page)
    print('صفحة المراجعة: models/index.html، النماذج:', '، '.join(i for i, _ in have), '·', len(page.encode('utf-8')) // 1024, 'KB')
