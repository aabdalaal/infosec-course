#!/usr/bin/env python3
"""One-time conversion of the Cyber Security Course app (index.html) into the engine template
for the «أساسيات أمن المعلومات» companion app.

It keeps the original engine (screens, quiz, exam, labs, diagrams, simulator) and:
  * replaces every data block with a /*@@NAME@@*/ placeholder filled by tools/build.py;
  * re-themes the palette to the book's colours;
  * adds PWA hooks (manifest, icons, service worker);
  * generalises the lab tab (several labs per chapter, sorter / ordering / calculator labs,
    the chapter's activities from the book, the lab card with its QR code);
  * samples the final exam per chapter from a larger pool;
  * replaces the lab-based assessment exemplar with a case-study reader.
usage: make_template.py <original index.html> <out template.html>
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read().replace('\r\n', '\n')


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit('anchor count %d (expected %d): %r' % (n, count, old[:90]))
    s = s.replace(old, new)


def block(start_line_prefix, end_line, replacement):
    """Replace from the line starting with start_line_prefix to the first following line == end_line."""
    global s
    lines = s.split('\n')
    i = next(k for k, l in enumerate(lines) if l.startswith(start_line_prefix))
    j = next(k for k in range(i, len(lines)) if lines[k] == end_line)
    lines[i:j + 1] = [replacement]
    s = '\n'.join(lines)


def line_replace(prefix, replacement):
    global s
    lines = s.split('\n')
    idx = [k for k, l in enumerate(lines) if l.startswith(prefix)]
    if len(idx) != 1:
        raise SystemExit('line prefix count %d: %s' % (len(idx), prefix))
    lines[idx[0]] = replacement
    s = '\n'.join(lines)


# ---------------------------------------------------------------- head & PWA
rep('<title>Cyber Security Course</title>', '''<title>أساسيات أمن المعلومات</title>
<meta name="description" content="التطبيق المرافق لكتاب «أساسيات أمن المعلومات»: دروس الفصول الأحد عشر ومعاملها الحية واختباراتها، ثنائي اللغة ويعمل بلا إنترنت.">
<meta name="theme-color" content="#1B365D">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/svg+xml" href="icon.svg">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="أمن المعلومات">''')

# ---------------------------------------------------------------- palette (book colours)
for old, new in [
    ('--primary: #1F3864;', '--primary: #1B365D;'),
    ('--primary-d: #16294a;', '--primary-d: #12263F;'),
    ('--primary-l: #E4ECF6;', '--primary-l: #E3EAF3;'),
    ('--secondary: #10B981;', '--secondary: #16938F;'),
    ('--secondary-d: #059669;', '--secondary-d: #0E6B68;'),
    ('--secondary-l: #D1FAE5;', '--secondary-l: #D9F0EE;'),
    ('--accent: #C79A3A;', '--accent: #F2A900;'),
    ('--accent-l: #FEF3C7;', '--accent-l: #FFF4D1;'),
    ('--danger: #EF4444;', '--danger: #A51D24;'),
    ('--danger-l: #FEE2E2;', '--danger-l: #F8E3E4;'),
    ('--bg: #F0F4FF;', '--bg: #F7F1E3;'),
    ('--surface2: #F8FAFF;', '--surface2: #FBF8F0;'),
    ('--border: #E2E8F0;', '--border: #E4DECE;'),
    ('--accent-d: #92400E;', '--accent-d: #7A4E00;'),
    ('--navy-text: #1F3864;', '--navy-text: #1B365D;'),
]:
    rep(old, new)
s = s.replace('#1F3864', '#1B365D').replace('#16294a', '#12263F').replace('#0F172A,#1B365D', '#12263F,#1B365D')
rep("--font: 'Outfit', sans-serif;", "--font: 'Tajawal', 'Outfit', 'Segoe UI', Tahoma, sans-serif;")

# ---------------------------------------------------------------- extra CSS
EXTRA_CSS = r'''
/* ===== إضافات تطبيق «أساسيات أمن المعلومات» ===== */
.part-head{grid-column:1/-1;display:flex;align-items:center;gap:10px;margin:14px 0 2px;font-size:13.5px;font-weight:800;color:var(--primary)}
.part-head:first-child{margin-top:0}
.part-head .pk{background:var(--primary);color:#fff;border-radius:100px;padding:3px 11px;font-size:11px;letter-spacing:.02em}
.part-head .pd{font-weight:600;color:var(--text2);font-size:12px}
.uhero-sub{font-size:12px;color:rgba(255,255,255,.72);margin-top:6px;direction:ltr;text-align:start;unicode-bidi:plaintext}
.concept-box.cb-goals{background:var(--surface);border-color:var(--primary)}
.concept-box.cb-goals ol{margin:6px 0 0;padding-inline-start:20px}
.concept-box.cb-goals li{margin:4px 0;line-height:1.7}
.concept-box.cb-pivot{background:linear-gradient(135deg,var(--secondary-l),#F2FAF9);border-color:var(--secondary)}
.concept-box.cb-pivot .concept-box-title{color:var(--secondary-d)}
.concept-box.cb-paradox{background:linear-gradient(135deg,var(--accent-l),#FFFBEF);border-color:var(--accent)}
.concept-box.cb-paradox .concept-box-title{color:var(--accent-d)}
.concept-box.cb-rule{background:linear-gradient(135deg,var(--danger-l),#FDF6F6);border-color:var(--danger)}
.concept-box.cb-rule .concept-box-title{color:var(--danger)}
.concept-box.cb-case{background:var(--surface);border-style:dashed;border-color:var(--primary)}
.concept-box .cb-ref{font-size:11px;color:var(--text3);font-weight:700;margin-inline-start:6px}
.concept-box-title{text-transform:none;letter-spacing:0;font-size:12.5px}
.idea-list{display:flex;flex-direction:column;gap:8px;margin:10px 0 18px}
.idea{display:flex;gap:10px;align-items:flex-start;background:var(--surface);border:1.5px solid var(--border);border-radius:var(--radius-xs);padding:11px 12px}
.idea-n{flex-shrink:0;min-width:38px;text-align:center;background:var(--primary);color:#fff;border-radius:8px;padding:3px 6px;font-size:12px;font-weight:800;direction:ltr}
.idea-b b{display:block;font-size:13.5px;color:var(--text);margin-bottom:3px}
.idea-b p{margin:0;font-size:13px;color:var(--text2);line-height:1.75}
.lesson-content code,.act-text code{font-family:var(--mono);font-size:.9em;background:var(--primary-l);color:var(--primary-d);padding:1px 5px;border-radius:5px;direction:ltr;unicode-bidi:isolate}
.labcard{display:flex;gap:14px;align-items:center;background:linear-gradient(135deg,#FFF6DA,#FFFBF0);border:2px solid var(--accent);border-radius:var(--radius-sm);padding:14px;margin:4px 0 16px}
.labcard .qr{flex-shrink:0;width:92px;height:92px;background:#fff;border-radius:8px;padding:4px;cursor:zoom-in}
.labcard .qr svg{width:100%;height:100%;display:block}
.labcard .lk{font-size:11px;font-weight:800;color:var(--accent-d);margin-bottom:3px}
.labcard h3{font-size:15px;color:var(--primary);margin-bottom:4px}
.labcard .ld{font-size:12.5px;color:var(--text2);line-height:1.6}
.labcard .ll{font-family:var(--mono);font-size:11px;color:var(--primary);direction:ltr;unicode-bidi:isolate;word-break:break-all;margin-top:6px;display:block}
.labcard .lbtn{margin-top:8px;font-size:11.5px;font-weight:700;background:var(--surface);border:1px solid var(--accent);color:var(--accent-d);border-radius:100px;padding:4px 12px;cursor:pointer;font-family:var(--font)}
.qr-big{position:fixed;inset:0;background:rgba(18,38,63,.82);display:flex;align-items:center;justify-content:center;z-index:99;cursor:zoom-out}
.qr-big .qb{background:#fff;border-radius:16px;padding:18px;width:min(84vw,360px);text-align:center}
.qr-big svg{width:100%;height:auto}
.qr-big .qt{font-family:var(--mono);font-size:12px;color:var(--primary);direction:ltr;margin-top:8px;word-break:break-all}
details.lab-acc{background:var(--surface);border:1.5px solid var(--border);border-radius:var(--radius-sm);margin:10px 0;overflow:hidden}
details.lab-acc>summary{list-style:none;cursor:pointer;padding:13px 14px;display:flex;align-items:center;gap:10px;font-weight:800;font-size:14px;color:var(--primary)}
details.lab-acc>summary::-webkit-details-marker{display:none}
details.lab-acc>summary .ln{background:var(--primary-l);color:var(--primary);border-radius:8px;padding:2px 8px;font-size:11px}
details.lab-acc>summary .lt{flex:1}
details.lab-acc>summary .chev{transition:.2s;color:var(--text3)}
details.lab-acc[open]>summary .chev{transform:rotate(90deg)}
details.lab-acc .lab-body{padding:0 14px 14px}
details.lab-acc.done>summary .ln{background:var(--secondary);color:#fff}
.sim-pick{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 6px}
.sim-pick button{font-family:var(--font);font-size:12px;font-weight:700;border:1.5px solid var(--border);background:var(--surface);color:var(--text2);border-radius:100px;padding:6px 12px;cursor:pointer}
.sim-pick button.on{border-color:var(--primary);background:var(--primary-l);color:var(--primary)}
.srt-row{border:1.5px solid var(--border);border-radius:var(--radius-xs);padding:10px 12px;margin:8px 0;background:var(--surface)}
.srt-row .st{font-size:13.5px;line-height:1.65;margin-bottom:8px;color:var(--text)}
.srt-row select{width:100%;font-family:var(--font);font-size:13px;padding:8px 10px;border-radius:8px;border:1.5px solid var(--border);background:var(--surface2);color:var(--text)}
.srt-row.ok{border-color:var(--secondary);background:var(--secondary-l)}
.srt-row.bad{border-color:var(--danger);background:var(--danger-l)}
.srt-row .sw{font-size:12.5px;margin-top:7px;color:var(--text2);display:none;line-height:1.6}
.srt-row.ok .sw,.srt-row.bad .sw{display:block}
.srt-score{font-weight:800;margin-top:10px;font-size:14px}
.ord-row{display:flex;align-items:center;gap:8px;border:1.5px solid var(--border);border-radius:var(--radius-xs);padding:9px 10px;margin:7px 0;background:var(--surface)}
.ord-row .on{flex-shrink:0;width:26px;height:26px;border-radius:50%;background:var(--primary-l);color:var(--primary);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px}
.ord-row .ot{flex:1;font-size:13px;line-height:1.6}
.ord-row .ow{display:none;font-size:12px;color:var(--text2);margin-top:4px}
.ord-row.ok{border-color:var(--secondary);background:var(--secondary-l)}
.ord-row.ok .ow{display:block}
.ord-row.bad{border-color:var(--danger);background:var(--danger-l)}
.ord-row .ob{display:flex;flex-direction:column;gap:3px}
.ord-row .ob button{border:1px solid var(--border);background:var(--surface2);border-radius:6px;width:30px;height:24px;cursor:pointer;font-size:12px;color:var(--primary)}
.calc-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media(max-width:520px){.calc-grid{grid-template-columns:1fr}}
.calc-out{background:var(--primary-l);border-radius:var(--radius-xs);padding:12px 14px;margin-top:10px;font-size:13.5px;line-height:1.9}
.calc-out b{color:var(--primary);font-variant-numeric:tabular-nums}
.calc-chal{border:1.5px dashed var(--accent);border-radius:var(--radius-xs);padding:12px;margin-top:12px;background:#FFFBF0}
.calc-chal .cq{font-size:13.5px;font-weight:700;margin-bottom:8px;line-height:1.7}
.calc-chal .crow{display:flex;gap:8px}
.calc-chal .crow input{flex:1}
.calc-chal .cfb{margin-top:8px;font-size:13px;font-weight:700}
.bio-chart{width:100%;height:auto;background:var(--surface);border:1px solid var(--border);border-radius:8px;margin-top:8px}
.acts-head{display:flex;align-items:center;gap:8px;margin:22px 0 8px;font-size:15px;font-weight:800;color:var(--primary)}
.act-card{background:var(--surface);border:1.5px solid var(--border);border-inline-start:5px solid var(--accent);border-radius:var(--radius-xs);padding:12px 14px;margin:10px 0;scroll-margin-top:120px}
.act-card.flash{box-shadow:0 0 0 3px var(--accent)}
.act-card .ah{display:flex;align-items:center;gap:8px;margin-bottom:6px;flex-wrap:wrap}
.act-card .ac{background:var(--accent);color:var(--primary-d);font-weight:800;font-size:11.5px;border-radius:100px;padding:2px 10px}
.act-card .as{font-size:11px;color:var(--text3);font-weight:700}
.act-card .act-text{font-size:13.5px;line-height:1.8;color:var(--text)}
.act-card .af{display:flex;align-items:center;gap:10px;margin-top:10px;flex-wrap:wrap}
.act-card .af label{display:flex;align-items:center;gap:6px;font-size:12.5px;font-weight:700;color:var(--text2);cursor:pointer}
.act-card .af input{width:17px;height:17px}
.act-card.done{border-inline-start-color:var(--secondary)}
.cc-btn{font-family:var(--font);font-size:12px;font-weight:700;color:var(--primary);background:var(--primary-l);border:1px solid var(--primary);border-radius:100px;padding:4px 12px;text-decoration:none}
.quiz-opt .ql{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;background:var(--primary-l);color:var(--primary);font-weight:800;font-size:12px;margin-inline-end:8px;flex-shrink:0}
.quiz-opt{display:flex;align-items:center}
.case-note{font-size:12.5px;color:var(--text2);background:var(--accent-l);border-radius:var(--radius-xs);padding:10px 12px;margin:8px 0}
.about-card{background:var(--surface);border:1.5px solid var(--border);border-radius:var(--radius-sm);padding:14px;margin-top:14px;font-size:12.5px;color:var(--text2);line-height:1.8}
.about-card b{color:var(--primary)}
.ucard .en{font-family:inherit;font-size:11.5px;direction:auto;unicode-bidi:plaintext;text-align:start}
.asub-ar{text-align:right;direction:rtl}
.cc-links{display:flex;flex-wrap:wrap;gap:6px}
.asub-ar p{margin:0 0 8px}
.asub table{width:100%;border-collapse:collapse;font-size:12.5px;margin:8px 0}
.asub td,.asub th{border:1px solid var(--border);padding:6px 8px;vertical-align:top}
.asub ul,.asub ol{padding-inline-start:20px;margin:6px 0 12px}
.asub li{font-size:14px;color:var(--text2);line-height:1.8;margin:0 0 4px}
.asub li b,.asub p b{color:var(--text)}
.asub li{margin:4px 0;line-height:1.7}
'''
rep('</style>', EXTRA_CSS + '</style>')

# ---------------------------------------------------------------- body texts (defaults; applyI18n overrides)
rep('<h1><span data-i18n="app">مساق الأمن السيبراني</span></h1>', '<h1><span data-i18n="app">أساسيات أمن المعلومات</span></h1>')
rep('<div class="sub" data-i18n="tag">مساقٌ تفاعليّ · يعمل بلا إنترنت</div>', '<div class="sub" data-i18n="tag">التطبيق المرافق للكتاب · يعمل بلا إنترنت</div>')
rep('<span id="xp-done">0 / 11 وحدة</span>', '<span id="xp-done">0 / 11 فصلاً</span>')
rep('data-i18n="latest">أحدث الوحدات</div>', 'data-i18n="latest">ابدأ من هنا</div>')
rep('<div class="screen-title" data-i18n="modules">الوحدات</div>', '<div class="screen-title" data-i18n="modules">الفصول</div>')
rep('<div class="screen-sub" data-i18n="modules_sub">إحدى عشرة وحدة · Modules</div>', '<div class="screen-sub" data-i18n="modules_sub">أحد عشر فصلاً في ثلاثة أجزاء</div>')
rep('<h1 style="font-size:20px"><span data-i18n="assess">التقييم المخبري</span></h1>', '<h1 style="font-size:20px"><span data-i18n="assess">التقييم</span></h1>')
rep('<div class="sub" data-i18n="assess_sub">نموذج إجابةٍ مرجعيّ · ستّة أقسام تطبيقية</div>', '<div class="sub" data-i18n="assess_sub">الاختبار النهائي ودراسات الحالة</div>')
rep('data-i18n="back" onclick="goHome()">→ عودة إلى الوحدات</button>', 'data-i18n="back" onclick="goHome()">→ عودة إلى الفصول</button>')
rep('data-i18n="tab_lab" onclick="showStage(\'lab\')">⚗️ مختبر · Lab</button>', 'data-i18n="tab_lab" onclick="showStage(\'lab\')">⚗️ معمل · Lab</button>')
rep('data-i18n="labLocked" style="margin-top:16px" onclick="showStage(\'quiz\')">أكمل المختبر لفتح الاختبار</button>', 'data-i18n="labLocked" style="margin-top:16px" onclick="showStage(\'quiz\')">أكمل معملاً تفاعلياً لفتح الاختبار</button>')
rep('data-i18n="assess_back" onclick="closeAssessSection()">→ عودة إلى أقسام التقييم</button>', 'data-i18n="assess_back" onclick="closeAssessSection()">→ عودة إلى دراسات الحالة</button>')
rep('<h1 style="font-size:20px" id="exam-intro-title">امتحان ICT التجريبيّ</h1>', '<h1 style="font-size:20px" id="exam-intro-title">الاختبار النهائي التجريبي</h1>')
rep('<span class="nav-label" data-i18n="nav_modules">الوحدات</span>', '<span class="nav-label" data-i18n="nav_modules">الفصول</span>')
# about card in profile
rep('''    <div class="ver-card">''', '''    <div class="about-card" id="about-card"></div>
    <div class="ver-card">''')

# ---------------------------------------------------------------- data placeholders
line_replace("var APP_VERSION = {", "/*@@APP_VERSION@@*/")
line_replace("var MODULES = [", "/*@@MODULES@@*/")
line_replace("var I18N = {", "/*@@I18N@@*/")
line_replace("var BANK = {", "/*@@BANK@@*/")
block("var EXAM = {", "};", "/*@@EXAM@@*/")
block("var ASSESS = [", "];", "/*@@CASES@@*/")
block("var ASSESS_CODE = {", "};", "var ASSESS_CODE = {};")
block("var UNIT_NAMES = {", "};", "/*@@UNIT_NAMES@@*/")
block("var SIMLABS = {", "};", "/*@@SIMLABS@@*/")
block("var VIDEOS = {", "};", """/* محاضرات الفصول المرئية (اختيارية): المفتاح رقم الفصل ناقص واحد (0–10)، والقيمة مصفوفة { url, title_ar, title_en }.
   مثال: VIDEOS[0] = [{ url:"https://youtu.be/XXXXXXXXXXX", title_ar:"الفصل الأول", title_en:"Chapter 1" }]; */
var VIDEOS = {};""")

# storage keys (do not collide with the Cyber Security Course on the same origin)
s = s.replace("localStorage.setItem('csc_state'", "localStorage.setItem('isf_state'")
rep("localStorage.getItem('csc_state')", "localStorage.getItem('isf_state')")
s = s.replace("'csc_update_v1'", "'isf_update_v1'")
rep("a.download='cyber-security-course-'", "a.download='infosec-fundamentals-'")

# ---------------------------------------------------------------- diagrams: re-key to chapters
rep('''/* ===== تعليق المدرّس الصوتيّ لكلّ مخطّط/خطوة''', '''/* ===== إعادة توزيع المخطّطات التفاعلية على فصول الكتاب (الفهرس = رقم الفصل ناقص واحد) ===== */
(function(){
  var D = DIAGRAMS, N = {};
  function pick(i, id){ return (D[i]||[]).filter(function(d){ return d.id===id; })[0]; }
  var MAP = /*@@DIAGRAM_MAP@@*/{};
  Object.keys(MAP).forEach(function(k){ N[k] = MAP[k].map(function(p){ return pick(p[0], p[1]); }).filter(Boolean); });
  DIAGRAMS = N;
})();

/* ===== تعليق المدرّس الصوتيّ لكلّ مخطّط/خطوة''')

# ---------------------------------------------------------------- chrome: chapters & parts
rep("""document.getElementById('xp-done').textContent=doneCount()+' / 11 '+(state.language==='en'?'modules':'وحدة'); }""",
    """document.getElementById('xp-done').textContent=(state.language==='en'?(doneCount()+' / 11 chapters'):(doneCount()+' من 11 فصلاً')); }""")
rep("""function renderModules(){ document.getElementById('ugrid').innerHTML=MODULES.map(cardHTML).join(''); }""",
    """function renderModules(){
  var ar=state.language==='ar', html='';
  MODULES.forEach(function(m,i){
    var p=(window.PARTS||[]).filter(function(x){ return x.first===i; })[0];
    if(p) html+='<div class="part-head"><span class="pk">'+(ar?p.k_ar:p.k_en)+'</span><span>'+(ar?p.ar:p.en)+'</span></div>';
    html+=cardHTML(m,i);
  });
  document.getElementById('ugrid').innerHTML=html;
}""")
rep("""    +'<h3>'+(state.language==='ar'?m.ar:m.en)+'</h3><div class="d">'+LF(m,'desc')+'</div></div>';
}""", """    +'<h3>'+(state.language==='ar'?m.ar:m.en)+'</h3><div class="en">'+(state.language==='ar'?m.en:m.ar)+'</div><div class="d">'+LF(m,'desc')+'</div></div>';
}""")
rep("""  document.getElementById('home-grid').innerHTML=MODULES.slice(0,4).map(cardHTML).join('');""",
    """  var start = nextIdx>=0 ? Math.min(nextIdx+1, MODULES.length-4) : 0; if(start<0) start=0;
  document.getElementById('home-grid').innerHTML=MODULES.slice(start,start+4).map(function(m){ return cardHTML(m, m.id); }).join('');""")
rep("""  if(typeof renderVersionInfo==='function') renderVersionInfo();
}""", """  var ab=document.getElementById('about-card'); if(ab) ab.innerHTML=T('about_html');
  if(typeof renderVersionInfo==='function') renderVersionInfo();
}""")
rep("""  document.getElementById('m-sub').textContent='';""", """  document.getElementById('m-sub').textContent=(ar?'الفصل ':'Chapter ')+(id+1)+' · '+(ar?m.en:m.ar);""")

# ---------------------------------------------------------------- lab tab: several labs + activities + lab card
LAB_ENGINE = r'''/* ===== المعامل حسب النوع: لكل فصل معامل تفاعلية، ثم أنشطة الكتاب العملية ===== */
function _labTitle(lab, L){
  var t = { rsa_hash:[ 'RSA والاختزال وأثر الانهيار', 'RSA, hashing and the avalanche effect' ],
            blockmodes:[ 'أنماط التشغيل: ECB مقابل CBC', 'Modes of operation: ECB vs CBC' ],
            dread:[ 'حاسبة DREAD لخطورة التهديد', 'DREAD threat-severity calculator' ],
            sqli:[ 'حقن SQL والاستعلام المُعلَّم', 'SQL injection and the parameterised query' ],
            crack:[ 'كسر الاختزال والتمليح وعامل الكلفة', 'Hash cracking, salting and the cost factor' ] };
  if(lab.type==='sim'){ var ids=lab.ids||[]; return ids.length>1 ? (L?'محاكيات الطرفية ('+ids.length+')':'Terminal simulators ('+ids.length+')') : (L?SIMLABS[ids[0]].title_ar:SIMLABS[ids[0]].title_en); }
  if(lab.type==='calc'){ var c=CALC_TITLES[lab.id]||['','']; return L?c[0]:c[1]; }
  if(lab.type==='sort'||lab.type==='order'){ var d=LABSETS[lab.key]; return d ? (L?d.title_ar:d.title_en) : lab.id; }
  var x=t[lab.type]; return x ? (L?x[0]:x[1]) : lab.type;
}
function _labIcon(lab){ return {rsa_hash:'🔑',blockmodes:'🐧',dread:'🎯',sqli:'💉',crack:'🧂',sim:'⬛',calc:'🧮',sort:'🗂️',order:'🔢'}[lab.type]||'🧪'; }
function _labBodyHTML(m, lab){
  if(lab.type==='rsa_hash') return getRSALabHTML();
  if(lab.type==='dread') return getDreadLabHTML();
  if(lab.type==='blockmodes') return getBlockLabHTML();
  if(lab.type==='sqli') return getSqliLabHTML();
  if(lab.type==='crack') return getCrackLabHTML();
  if(lab.type==='sim') return _simPickHTML(lab.ids||[]) + '<div id="sim-mount">'+getSimLabHTML((lab.ids||[])[0])+'</div>';
  if(lab.type==='calc') return getCalcHTML(lab.id);
  if(lab.type==='sort') return getSortHTML(lab.key);
  if(lab.type==='order') return getOrderHTML(lab.key);
  return '';
}
function _labInit(m, lab){
  if(lab.type==='rsa_hash'){ runHashLab(); runAvalanche(); }
  else if(lab.type==='dread') dreadCalc();
  else if(lab.type==='blockmodes') _pengDrawSource();
  else if(lab.type==='crack') runCostCalc();
  else if(lab.type==='sim') _simInit((lab.ids||[])[0], true);
  else if(lab.type==='calc') calcRun(lab.id);
  else if(lab.type==='order') orderRender(lab.key);
}
function _labCardHTML(m){
  var L=state.language==='ar', n=m.id+1, url=_labLink(n), acts=(m.acts||[]);
  var nInt=(m.labs||[]).length;
  var desc = L
    ? ('يفتح رمز QR في بطاقة معمل الفصل '+n+' هذه الصفحة. فيها '+nInt+' '+(nInt===1?'معمل تفاعلي':'معامل تفاعلية')+' تعمل في المتصفح بلا إنترنت، و'+acts.length+' أنشطة عملية من الكتاب.')
    : ('The QR code on the Chapter '+n+' lab card opens this page. It holds '+nInt+' interactive lab'+(nInt===1?'':'s')+' that run offline in the browser, and '+acts.length+' practical activities from the book.');
  return '<div class="labcard"><div class="qr" onclick="_qrZoom('+m.id+')" title="QR">'+((window.QR||{})[n]||'')+'</div><div>'
    +'<div class="lk">'+(L?'بطاقة المعمل':'Lab card')+'</div>'
    +'<h3>'+(L?'معمل الفصل ':'Chapter lab ')+n+'</h3>'
    +'<div class="ld">'+desc+'</div>'
    +'<span class="ll">'+url+'</span>'
    +'<button class="lbtn" onclick="_copyLink(\''+url+'\')">'+(L?'📋 انسخ الرابط':'📋 Copy link')+'</button></div></div>';
}
function _labLink(n){ var b=(APP_VERSION.site||_verSiteURL()); return b+'l/'+(n<10?'0':'')+n+'/'; }
function _copyLink(u){ try{ navigator.clipboard.writeText(u).then(function(){ showToast(state.language==='ar'?'نُسخ الرابط':'Link copied'); }); }catch(e){ prompt('', u); } }
function _qrZoom(id){ var n=id+1, d=document.createElement('div'); d.className='qr-big'; d.onclick=function(){ d.remove(); };
  d.innerHTML='<div class="qb">'+((window.QR||{})[n]||'')+'<div class="qt">'+_labLink(n)+'</div></div>'; document.body.appendChild(d); }
function _activitiesHTML(m){
  var L=state.language==='ar', acts=m.acts||[]; if(!acts.length) return '';
  state.acts=state.acts||{};
  var cc = '<a class="cc-btn" href="https://aabdalaal.github.io/crypto-course/" target="_blank" rel="noopener">🔐 '+(L?'افتح Crypto-Course':'Open Crypto-Course')+'</a>';
  return '<div class="acts-head">📘 '+(L?'أنشطة الفصل العملية من الكتاب':'The chapter\'s practical activities from the book')+'</div>'
    +'<div class="note" style="margin-bottom:6px">'+(L?'تُنفَّذ في المختبر الافتراضي المعزول (الملحق د)، أو على أجهزتك وحدها، ولا يُفحص نظام لا تملكه إلا بإذن مكتوب من مالكه.':'Carried out in the isolated virtual lab (Appendix D) or on your own devices only; never test a system you do not own without its owner\'s written permission.')+'</div>'
    + acts.map(function(a){
      var done=!!state.acts[a.code], aid='act-'+a.code.replace('.','-');
      return '<div class="act-card'+(done?' done':'')+'" id="'+aid+'"><div class="ah"><span class="ac">'+(L?'النشاط ':'Activity ')+a.code+'</span><span class="as">'+(L?'القسم ':'Section ')+a.sec+'</span></div>'
        +'<div class="act-text" dir="'+(L?'rtl':'ltr')+'">'+(L?a.ar:a.en)+'</div>'
        +'<div class="af"><label><input type="checkbox" '+(done?'checked ':'')+'onchange="_actToggle(\''+a.code+'\',this)"> '+(L?'أنجزت هذا النشاط':'I have done this activity')+'</label>'
        +(Array.isArray(a.cc)&&a.cc.length ? '<span class="cc-links">'+a.cc.map(function(x){ return '<a class="cc-btn" href="'+x.u+'" target="_blank" rel="noopener">🔐 Crypto-Course · '+(L?'معمل ':'Lab ')+_escHtml(L?x.l:x.l.replace(/،\s*/g,', '))+'</a>'; }).join('')+'</span>' : (a.cc?cc:''))+'</div></div>';
    }).join('');
}
function _actToggle(code, el){ state.acts=state.acts||{}; state.acts[code]=!!el.checked; saveState();
  var c=document.getElementById('act-'+code.replace('.','-')); if(c) c.classList.toggle('done', !!el.checked); }
function renderLab(m){
  var el = document.getElementById('m-lab');
  var nb = document.getElementById('lesson-next-btn');
  nb.disabled = !state.done[m.id];
  var L=state.language==='ar', labs=m.labs||[];
  var html=_labCardHTML(m);
  html += labs.map(function(lab,i){
    return '<details class="lab-acc" id="labacc-'+i+'"'+(i===0?' open':'')+'><summary><span class="ln">'+_labIcon(lab)+' '+(i+1)+'</span><span class="lt">'+_labTitle(lab,L)+'</span><span class="chev">›</span></summary>'
      +'<div class="lab-body">'+_labBodyHTML(m,lab)+'</div></details>';
  }).join('');
  html += _activitiesHTML(m);
  el.innerHTML = html;
  requestAnimationFrame(function(){ labs.forEach(function(lab){ try{ _labInit(m,lab); }catch(e){} }); });
}
'''
s = re.sub(r"/\* ===== المختبرات حسب النوع ===== \*/\nfunction renderLab\(m\)\{.*?\n\}\n", lambda _: LAB_ENGINE, s, count=1, flags=re.S)
assert 'function _labCardHTML' in s, 'renderLab replacement failed'

# ---------------------------------------------------------------- simulator: string ids, chooser, shared out text
rep("""function _simInit(id){
  _sim={ id:id, step:0, done:false };""", """function _simPickHTML(ids){
  if(!ids || ids.length<2) return '';
  var L=state.language==='ar';
  return '<div class="sim-pick" id="sim-pick">'+ids.map(function(id,i){ var lab=SIMLABS[id];
    return '<button class="'+(i===0?'on':'')+'" data-id="'+id+'" onclick="_simSwitch(\\''+id+'\\')">'+(L?lab.title_ar:lab.title_en)+'</button>'; }).join('')+'</div>';
}
function _simSwitch(id){
  var mnt=document.getElementById('sim-mount'); if(!mnt) return;
  mnt.innerHTML=getSimLabHTML(id);
  document.querySelectorAll('#sim-pick button').forEach(function(b){ b.classList.toggle('on', b.getAttribute('data-id')===id); });
  _simInit(id);
}
function _simInit(id, noFocus){
  _sim={ id:id, step:0, done:false };""")
rep("""  var st=document.getElementById('sim-status'); if(st) st.textContent='';
  _simFocus();
}""", """  var st=document.getElementById('sim-status'); if(st) st.textContent='';
  if(!noFocus) _simFocus();
}""")
rep("""    (L?st.out_ar:st.out_en).split('\\n').forEach(function(line){ _simPrint(line, _simLineCls(line)); });""",
    """    (L?(st.out_ar||st.out):(st.out_en||st.out)).split('\\n').forEach(function(line){ _simPrint(line, _simLineCls(line)); });""")
rep("""onclick="_simInit('+_sim.id+')">""", """onclick="_simInit(\\''+_sim.id+'\\')">""")
rep("""  _simPrint((L?'# بيئةٌ معزولة — ':'# isolated lab — ')+(L?lab.title_ar:lab.title_en), 'muted');""",
    """  _simPrint((L?'# بيئة معزولة: ':'# isolated lab: ')+(L?lab.title_ar:lab.title_en), 'muted');""")

# ---------------------------------------------------------------- unit quiz: letters (book order)
rep("""  opts.innerHTML=it.opts.map(function(o){ return '<button class="quiz-opt" data-ok="'+o.ok+'" dir="'+(it.bank?'ltr':'auto')+'" onclick="answerQuizItem(this,'+o.ok+')">'+o.t+'</button>'; }).join('');""",
    """  var LT=state.language==='ar'?['أ','ب','ج','د','هـ']:['A','B','C','D','E'];
  opts.innerHTML=it.opts.map(function(o,i){ return '<button class="quiz-opt" data-ok="'+o.ok+'" dir="'+(it.bank?'ltr':'auto')+'" onclick="answerQuizItem(this,'+o.ok+')"><span class="ql">'+LT[i]+'</span><span>'+_escHtml(o.t)+'</span></button>'; }).join('');""")

# lab-complete wording + My Work output for the new lab kinds
rep("""  var _nb=document.getElementById('lesson-next-btn'); if(_nb) _nb.textContent = state.language==='ar'?'✅ اكتمل المختبر — افتح الاختبار':'✅ Lab complete — open the quiz';""",
    """  var _nb=document.getElementById('lesson-next-btn'); if(_nb) _nb.textContent = state.language==='ar'?'✅ اكتمل المعمل: افتح الاختبار':'✅ Lab complete: open the quiz';""")

# ---------------------------------------------------------------- exam: sample per chapter, score the drawn questions only
rep("""function _examMarksTotal(){ return EXAM.q.reduce(function(s,q){return s+q.m;},0); }""",
    """function _examMarksTotal(){ var e=state.exam; if(e && e.order && !e.finished && e.deadline) return e.order.reduce(function(s,qi){ return s+EXAM.q[qi].m; },0); return EXAM.size||EXAM.q.length; }
function _examDraw(){
  var by={}; EXAM.q.forEach(function(q,i){ (by[q.u]=by[q.u]||[]).push(i); });
  var pick=[]; Object.keys(by).forEach(function(u){ pick=pick.concat(_shuffle(by[u]).slice(0, EXAM.perUnit||by[u].length)); });
  return _shuffle(pick);
}""")
rep("""  var ar=state.language==='ar', n=EXAM.q.length, m=_examMarksTotal(), tmin=EXAM.minutes, p=EXAM.pass;""",
    """  var ar=state.language==='ar', n=EXAM.size||EXAM.q.length, m=_examMarksTotal(), tmin=EXAM.minutes, p=EXAM.pass;""")
rep("""  var n=EXAM.q.length;
  var order=_shuffle(EXAM.q.map(function(_,i){return i;}));""", """  var order=_examDraw();""")
rep("""  EXAM.q.forEach(function(q, qi){
    max+=q.m;""", """  e.order.forEach(function(qi){ var q=EXAM.q[qi];
    max+=q.m;""")
rep("""  e.score={got:got,max:max,correct:correct,total:EXAM.q.length,perUnit:perUnit,""",
    """  e.score={got:got,max:max,correct:correct,total:e.order.length,perUnit:perUnit,""")
rep("""  EXAM.q.forEach(function(q, qi){
    var chosen=e.answers[qi];""", """  e.order.forEach(function(qi, pos){ var q=EXAM.q[qi];
    var chosen=e.answers[qi];""")
rep("""      + '<div class="rvq"><span class="rvn">'+(qi+1)+'.</span>'+_escHtml(ar?q.ar:q.en)+'</div>';""",
    """      + '<div class="rvq"><span class="rvn">'+(pos+1)+'.</span>'+_escHtml(ar?q.ar:q.en)+'</div>';""")
rep("""    + '<span class="exam-qunit">'+T('exam_unit_tag')+' '+q.u+'</span>';""",
    """    + '<span class="exam-qunit">'+T('exam_unit_tag')+' '+q.u.slice(1)+'</span>';""")
rep("""    return '<div class="exam-unit-row"><div class="exam-unit-lbl">'+u+' · '+_unitName(u,ar)+'</div>'""",
    """    return '<div class="exam-unit-row"><div class="exam-unit-lbl">'+(ar?'الفصل ':'Ch. ')+u.slice(1)+' · '+_unitName(u,ar)+'</div>'""")
rep("""function _unitWeek(id){ return 'W'+id; }""", """function _unitWeek(id){ return 'C'+(id+1); }""")

# ---------------------------------------------------------------- assessment hub: final exam + case studies
rep("""          + '<span class="exam-chip warn">⏱️ '+tmin+' '+T('exam_mins')+'</span>'""",
    """          + '<span class="exam-chip warn">⏱️ '+tmin+' '+T('exam_mins')+'</span>'
          + '<span class="exam-chip">'+(ar?('من بنك فيه '+EXAM.q.length+' سؤالاً'):('from a bank of '+EXAM.q.length))+'</span>'""")
rep("""  var n=EXAM.q.length, tmin=EXAM.minutes;""", """  var n=EXAM.size||EXAM.q.length, tmin=EXAM.minutes;""")
rep("""        + '<div class="ek">'+(ar?'نموذج مرجعيّ':'Reference exemplar')+'</div>'""",
    """        + '<div class="ek">'+(ar?'تحليل موجّه':'Guided analysis')+'</div>'""")
rep("""          + '<span class="exam-chip">'+(ar?'ستّ أدوات Kali':'Kali toolchain')+'</span></div>'""",
    """          + '<span class="exam-chip">'+(ar?'على نسق مهام العمل الفصلي':'in the coursework task format')+'</span></div>'""")
rep("""        + '<div class="emeta"><span class="exam-chip">'+ASSESS.length+' '+(ar?'أقسام':'sections')+'</span>'""",
    """        + '<div class="emeta"><span class="exam-chip">'+ASSESS.length+' '+(ar?'حالة':'cases')+'</span>'""")
rep("""        + '<div class="akk">'+(ar?('القسم '+s.id):('Section '+s.id))+' <span class="alo-badge">'+s.lo+'</span></div>'""",
    """        + '<div class="akk">'+(ar?('الفصل '+s.id):('Chapter '+s.id))+' <span class="alo-badge">'+(ar?s.lo_ar:s.lo_en)+'</span></div>'""")

# ---------------------------------------------------------------- case-study reader (reuses the assessment reader)
rep("""  document.getElementById('as-title').textContent = (ar?('القسم '+s.id+' · '+s.ar):('Section '+s.id+' · '+s.en));""",
    """  document.getElementById('as-title').textContent = (ar?('الفصل '+s.id+' · '+s.ar):('Chapter '+s.id+' · '+s.en));""")
rep("""  body += '<div class="ameta-card">'
    + '<div class="ameta-row"><b>'+T('assess_tools')+'</b><span>'+(s.tools||[]).map(function(t){return '<span class="atool">'+_escHtml(t)+'</span>';}).join(' ')+'</span></div>'
    + '<div class="ameta-row"><b>CyBOK</b><span>'+(ar?s.cybok_ar:s.cybok_en)+'</span></div>'
    + '<div class="ameta-row"><b>'+(ar?'المخرَج':'Outcome')+'</b><span class="alo-badge">'+s.lo+'</span></div>'
  + '</div>';""", """  body += '<div class="ameta-card">'
    + '<div class="ameta-row"><b>'+(ar?'الفصل':'Chapter')+'</b><span>'+s.id+' · '+(ar?s.lo_ar:s.lo_en)+'</span></div>'
    + '<div class="ameta-row"><b>'+(ar?'المنهج':'Method')+'</b><span>'+(ar?'تحليل موجّه على نسق مهام العمل الفصلي في المقرر':'Guided analysis in the format of the module coursework tasks')+'</span></div>'
    + '<div class="ameta-row"><b>'+(ar?'في التطبيق':'In the app')+'</b><span><button class="cc-btn" onclick="openModule('+(s.id-1)+')">'+(ar?'افتح الفصل':'Open the chapter')+'</button></span></div>'
  + '</div>'
  + (ar?'':'<div class="case-note">The guided analysis below is the book\\'s Arabic text. The incident is summarised in English first, and each part keeps its English heading.</div>');""")
s = s.replace("""forEach(function(p){ h += '<p dir="'+(ar?'rtl':'ltr')+'">'+p+'</p>'; });""",
              """forEach(function(p){ h += /^\\s*</.test(p) ? p : '<p dir="'+(ar?'rtl':'ltr')+'">'+p+'</p>'; });""")

# English mode without an English text: show the Arabic paragraphs as one right-to-left block (no duplicate data)
rep("""  (ar?(b.p_ar||[]):(b.p_en||[])).forEach(function(p){ h += /^\\s*</.test(p) ? p : '<p dir="'+(ar?'rtl':'ltr')+'">'+p+'</p>'; });""",
    """  if(!ar && !b.p_en && b.p_ar){ h += '<div dir="rtl" lang="ar" class="asub-ar">'+b.p_ar.map(function(p){ return /^\\s*</.test(p) ? p : '<p>'+p+'</p>'; }).join('')+'</div>'; }
  else (ar?(b.p_ar||[]):(b.p_en||[])).forEach(function(p){ h += /^\\s*</.test(p) ? p : '<p dir="'+(ar?'rtl':'ltr')+'">'+p+'</p>'; });""")
# diagram section heading in the reader's language
rep("""📊 Diagram' + (diagrams.length > 1 ? 's' : '') + '</h3>'""",
    """📊 ' + (state.language==='ar' ? (diagrams.length > 1 ? 'مخططات تفاعلية' : 'مخطط تفاعلي') : ('Interactive diagram' + (diagrams.length > 1 ? 's' : ''))) + '</h3>'""")
# narration and lab labels that still spoke of «units» or «مختبر»
rep("""فسنعود إليه في كلّ وحدةٍ تقريباً""", """فسنعود إليه في كلّ فصلٍ تقريباً""")
rep("""return to it in almost every unit.""", """return to it in almost every chapter.""")
rep("""{ ar: "هذه الوحدة مراجعة، وهدف هذا المخطّط أن يعلّمكم""", """{ ar: "هدف هذا المخطّط أن يعلّمكم""")
rep("""en: "This unit is a review, and the goal of this diagram is to teach you""", """en: "The goal of this diagram is to teach you""")
rep("""(L?'🎬 محاضرة الوحدة':'🎬 Unit lecture')""", """(L?'🎬 محاضرة الفصل':'🎬 Chapter lecture')""")
rep("""(L?'مختبر RSA بأرقامٍ صغيرة':'RSA with small numbers')""", """(L?'RSA بأرقامٍ صغيرة':'RSA with small numbers')""")
rep("""(L?'مختبر الاختزال الحيّ (SHA-256)':'Live hashing lab (SHA-256)')""", """(L?'الاختزال الحيّ (SHA-256)':'Live hashing (SHA-256)')""")
rep("""(L?'شغّل المختبر…':'Run the lab…')""", """(L?'شغّل المعمل…':'Run the lab…')""")
rep("""تُغذّي مباشرةً مختبر «كسر الاختزال» في وحدة""", """تُغذّي مباشرةً معمل «كسر الاختزال» في وحدة""")
rep("""_blkRow('🔴 ECB — '""", """_blkRow('🔴 ECB: '""")
rep("""_blkRow('🔵 CBC — '""", """_blkRow('🔵 CBC: '""")
rep("""data-i18n="mywork_sub">My Work · مخرجات مختبراتك واختباراتك</div>""", """data-i18n="mywork_sub">مخرجات معاملك واختباراتك</div>""")
# update check: read version.json written by the build next to the app (same origin on the live site),
# instead of the GitHub commits API: no rate limit on shared campus networks, works with a private repo,
# and compares build ids rather than the build date with the push date
_i = s.index("function checkForUpdate(force){")
_k = s.index("\n}\n", s.index("function _renderUpd(", _i)) + 3
s = s[:_i] + """function checkForUpdate(force){
  var up=document.getElementById('ver-update'); if(!up) return;
  var KEY='isf_update_v2', TTL=30*60*1000, now=Date.now();
  if(!force){
    try{ var c=JSON.parse(localStorage.getItem(KEY)||'null');
      if(c && c.v && (now-c.t)<TTL){ _renderUpd(c.v); return; }
    }catch(e){}
  }
  up.innerHTML='<span class="note">'+T('ver_checking')+'</span>';
  /* version.json يكتبه البناء بجانب التطبيق: بلا واجهة GitHub ولا حدّ لعدد الطلبات، ويعمل والمستودع خاص */
  fetch((APP_VERSION.site||_verSiteURL())+'version.json?t='+now, {cache:'no-store'})
    .then(function(r){ if(!r.ok) throw new Error('http '+r.status); return r.json(); })
    .then(function(v){
      try{ localStorage.setItem(KEY, JSON.stringify({t:now,v:v})); }catch(e){}
      _renderUpd(v);
    })
    .catch(function(){ up.innerHTML='<span class="note" style="color:var(--text2)">'+T('ver_offline')+'</span>'; });
}

function _renderUpd(v){
  var up=document.getElementById('ver-update'); if(!up || !v) return;
  var newer = !!(v.build && v.build!==APP_VERSION.build);   /* نسخة منشورة غير التي تعمل الآن */
  var meta = T('ver_ghupdate')+': '+(v.ver||'')+(v.built?(' · '+v.built):'');
  var status = newer
    ? '<span onclick="forceUpdate()" role="button" tabindex="0" style="color:var(--accent-d);font-weight:700;cursor:pointer">'+T('ver_update')+'</span>'
    : '<span style="color:var(--secondary-d);font-weight:600">'+T('ver_latest')+'</span>';
  up.innerHTML='<div class="note" dir="auto" style="margin-top:6px;color:var(--text2)">'+meta+'</div>'
             + '<div style="margin-top:4px">'+status+'</div>';
}
""" + s[_k:]
rep("""try{ localStorage.removeItem('isf_update_v1'); }catch(e){}""", """try{ localStorage.removeItem('isf_update_v2'); }catch(e){}""")
rep("""  ver_ghupdate:'آخر تحديث على GitHub',
  ver_force:'⬇️ سحب آخر نسخة من GitHub',
  ver_force_confirm:'سيُعاد تحميل التطبيق لجلب آخر نسخة من GitHub (مع تجاوز الذاكرة المؤقّتة). تقدّمك محفوظٌ ولن يُفقَد. متابعة؟'""",
    """  ver_ghupdate:'النسخة المنشورة',
  ver_force:'⬇️ تحميل آخر نسخة منشورة',
  ver_force_confirm:'سيُعاد تحميل التطبيق لجلب آخر نسخة منشورة (مع تجاوز الذاكرة المؤقّتة). تقدّمك محفوظٌ ولن يُفقَد. متابعة؟'""")
rep("""  ver_ghupdate:'Latest update on GitHub',
  ver_force:'⬇️ Pull latest from GitHub',
  ver_force_confirm:'The app will reload to fetch the latest version from GitHub (bypassing the cache). Your progress is saved and will not be lost. Continue?'""",
    """  ver_ghupdate:'Published version',
  ver_force:'⬇️ Load the latest published version',
  ver_force_confirm:'The app will reload to fetch the latest published version (bypassing the cache). Your progress is saved and will not be lost. Continue?'""")
# ---------------------------------------------------------------- text fixes inside lab builders
rep("""في وحدة التحكّم بالوصول — سلسلةٌ""", """في الفصل السابع (التحكّم بالوصول)، سلسلةٌ""")
rep("""in the access-control unit — a chain""", """in the Chapter 7 lab (access control): a chain""")

# ---------------------------------------------------------------- deep links: #u=<1..11>&tab=concept|lab|quiz&a=<activity>
rep("""    var u = parseInt(pr.u, 10);""", """    var u = parseInt(pr.u || pr.c || pr.ch, 10);""")
rep("""    showStage(tab);
    window.scrollTo(0,0);
    return true;""", """    if(pr.a){ tab='lab'; }
    showStage(tab);
    window.scrollTo(0,0);
    if(pr.a){ setTimeout(function(){ var el=document.getElementById('act-'+String(pr.a).replace('.','-')); if(el){ el.scrollIntoView({behavior:'smooth',block:'start'}); el.classList.add('flash'); setTimeout(function(){ el.classList.remove('flash'); },2400); } }, 250); }
    return true;""")

rep("""/* الإقلاع */""", """/*@@I18N_OVERRIDES@@*/

/* الإقلاع */""")
# ---------------------------------------------------------------- service worker + new lab engines + extra i18n
rep("""window.addEventListener('hashchange', function(){ _applyDeepLink(); });
if(!_applyDeepLink()) navigate('home');""", """window.addEventListener('hashchange', function(){ _applyDeepLink(); });
if(!_applyDeepLink()) navigate('home');

/* ===== العمل بلا إنترنت (Service Worker) والتثبيت على الشاشة الرئيسية ===== */
if('serviceWorker' in navigator && (location.protocol==='https:' || location.hostname==='localhost' || location.hostname==='127.0.0.1')){
  window.addEventListener('load', function(){ navigator.serviceWorker.register('sw.js').catch(function(){}); });
}""")

rep("""/* ===== لغة/تصدير/استيراد ===== */""", """/*@@LAB_ENGINES@@*/

/* ===== لغة/تصدير/استيراد ===== */""")

rep("""٪)</b> — """, """٪)</b>: """)

# ---------------------------------------------------------------- em dashes in Arabic UI strings: the book's style avoids them
s = re.sub(r'(?<=[\u0600-\u06FF\u0750-\u077F])\s+—\s+(?=[\u0600-\u06FF«(])', '، ', s)
s = re.sub(r'(?<=[\u0600-\u06FF\u0750-\u077F])\s*—\s*$', '', s, flags=re.M)
s = re.sub(r'(?<=[\u0600-\u06FF\)»])\s+—\s+(?=[\u0600-\u06FF«(])', '، ', s)
s = re.sub(r'(?<=[A-Za-z0-9/\)])\s+—\s+(?=[\u0600-\u06FF«])', ': ', s)
s = re.sub(r'(?<=[\u0600-\u06FF])\s+—\s+(?=[A-Za-z0-9])', '، ', s)

open(dst, 'w', encoding='utf-8').write(s)
print('template written:', dst, len(s), 'chars')
