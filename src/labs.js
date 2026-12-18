/* ============================================================================
 * معامل التصنيف والترتيب والحاسبات (تُحقن في القالب عند البناء)
 * LABSETS: بيانات التصنيف والترتيب لكل فصل (من content/en/chNN.json)، والمفتاح "رقم الفصل:المعرّف".
 * كل معمل يستدعي completeLabStage() عند النجاح، فيُفتح اختبار الفصل.
 * ==========================================================================*/

/* ---------- معمل التصنيف: اختر لكل عنصر فئته ثم «تحقّق» ---------- */
function getSortHTML(key){
  var d=LABSETS[key]; if(!d) return '';
  var L=state.language==='ar';
  var opts='<option value="">'+(L?'اختر…':'Choose…')+'</option>'+d.cats.map(function(c){ return '<option value="'+c.k+'">'+_escHtml(L?c.ar:c.en)+'</option>'; }).join('');
  var order=_shuffle(d.items.map(function(_,i){return i;}));
  return '<div class="lab-scenario">'+_escHtml(L?d.intro_ar:d.intro_en)+'</div>'
    +'<div id="srt-'+_kid(key)+'">'
    + order.map(function(i){ var it=d.items[i];
        return '<div class="srt-row" data-i="'+i+'"><div class="st" dir="auto">'+_escHtml(L?it.ar:it.en)+'</div>'
          +'<select aria-label="'+(L?'الفئة':'Category')+'">'+opts+'</select>'
          +'<div class="sw" dir="auto"></div></div>'; }).join('')
    +'</div>'
    +'<button class="btn btn-primary" style="margin-top:8px" onclick="sortCheck(\''+key+'\')">✓ '+(L?'تحقّق':'Check')+'</button>'
    +'<div class="srt-score" id="srt-s-'+_kid(key)+'"></div>';
}
function _kid(key){ return String(key).replace(/[^A-Za-z0-9_-]/g,'_'); }
function sortCheck(key){
  var d=LABSETS[key], L=state.language==='ar', box=document.getElementById('srt-'+_kid(key)); if(!d||!box) return;
  var rows=box.querySelectorAll('.srt-row'), ok=0, answered=0;
  rows.forEach(function(r){
    var it=d.items[+r.getAttribute('data-i')], v=r.querySelector('select').value, w=r.querySelector('.sw');
    r.classList.remove('ok','bad');
    if(!v) return;
    answered++;
    var right = v===it.k, cat=d.cats.filter(function(c){return c.k===it.k;})[0];
    if(right) ok++;
    r.classList.add(right?'ok':'bad');
    w.innerHTML=(right?'✅ ':'❌ '+(L?'الصواب: ':'Correct: ')+'<b>'+_escHtml(L?cat.ar:cat.en)+'</b>. ')+_escHtml(L?(it.why_ar||''):(it.why_en||''));
  });
  var total=rows.length, sc=document.getElementById('srt-s-'+_kid(key));
  if(answered<total){ sc.style.color='var(--accent-d)'; sc.textContent=(L?'صنّف العناصر كلها أولاً ('+answered+' من '+total+').':'Classify every item first ('+answered+' of '+total+').'); return; }
  var pct=Math.round(ok/total*100), pass=pct>=80;
  sc.style.color=pass?'var(--secondary-d)':'var(--danger)';
  sc.textContent=(L?'النتيجة: ':'Score: ')+ok+' / '+total+(pass?(L?' · أحسنت، اكتمل المعمل.':' · Well done, lab complete.'):(L?' · راجع الأخطاء وأعد المحاولة (المطلوب 80٪).':' · Review the errors and try again (80% needed).'));
  if(pass){ lessonState.labRecallValue=(L?'تصنيف: ':'Sorting: ')+(L?d.title_ar:d.title_en)+' ('+ok+'/'+total+')'; _labDoneMark(box); completeLabStage(); }
}
function _labDoneMark(el){ var o=(el && el.closest) ? el.closest('details.lab-acc') : null; if(o) o.classList.add('done'); }

/* ---------- معمل الترتيب: رتّب العناصر بالسهمين ثم «تحقّق» ---------- */
var _ordState={};
function getOrderHTML(key){
  var d=LABSETS[key]; if(!d) return '';
  var L=state.language==='ar';
  var idx=d.items.map(function(_,i){return i;}), sh=_shuffle(idx), guard=0;
  while(sh.every(function(v,i){return v===i;}) && guard++<5) sh=_shuffle(idx);
  _ordState[key]=sh;
  return '<div class="lab-scenario">'+_escHtml(L?d.intro_ar:d.intro_en)+'</div>'
    +'<div id="ord-'+_kid(key)+'"></div>'
    +'<button class="btn btn-primary" style="margin-top:8px" onclick="orderCheck(\''+key+'\')">✓ '+(L?'تحقّق من الترتيب':'Check the order')+'</button>'
    +'<div class="srt-score" id="ord-s-'+_kid(key)+'"></div>';
}
function orderRender(key, marks){
  var d=LABSETS[key], L=state.language==='ar', box=document.getElementById('ord-'+_kid(key)); if(!d||!box) return;
  var o=_ordState[key]||[];
  box.innerHTML=o.map(function(i,pos){ var it=d.items[i], cls=marks?(marks[pos]?' ok':' bad'):'';
    return '<div class="ord-row'+cls+'"><span class="on">'+(pos+1)+'</span><div class="ot" dir="auto">'+_escHtml(L?it.ar:it.en)
      +((it.why_ar||it.why_en)?'<div class="ow">'+_escHtml(L?(it.why_ar||''):(it.why_en||''))+'</div>':'')+'</div>'
      +'<div class="ob"><button aria-label="up" onclick="orderMove(\''+key+'\','+pos+',-1)" '+(pos===0?'disabled':'')+'>▲</button>'
      +'<button aria-label="down" onclick="orderMove(\''+key+'\','+pos+',1)" '+(pos===o.length-1?'disabled':'')+'>▼</button></div></div>';
  }).join('');
}
function orderMove(key,pos,dir){ var o=_ordState[key], j=pos+dir; if(!o||j<0||j>=o.length) return; var t=o[pos]; o[pos]=o[j]; o[j]=t; orderRender(key); var s=document.getElementById('ord-s-'+_kid(key)); if(s) s.textContent=''; }
function orderCheck(key){
  var d=LABSETS[key], L=state.language==='ar', o=_ordState[key]; if(!d||!o) return;
  var marks=o.map(function(v,i){ return v===i; }), ok=marks.filter(Boolean).length, total=o.length;
  orderRender(key, marks);
  var sc=document.getElementById('ord-s-'+_kid(key)), pass=ok===total;
  sc.style.color=pass?'var(--secondary-d)':'var(--danger)';
  sc.textContent=pass?((L?'ترتيب صحيح: ':'Correct order: ')+ok+' / '+total+(L?' · اكتمل المعمل.':' · lab complete.'))
    :((L?'في مكانه الصحيح: ':'In the right place: ')+ok+' / '+total+(L?' · حرّك المعلَّم بالأحمر وأعد التحقّق.':' · move the items marked in red and check again.'));
  if(pass){ lessonState.labRecallValue=(L?'ترتيب: ':'Ordering: ')+(L?d.title_ar:d.title_en); _labDoneMark(sc); completeLabStage(); }
}

/* ---------- الحاسبات ---------- */
var CALC_TITLES={
  avail:['حاسبة التوافر واتفاقية مستوى الخدمة','Availability and SLA calculator'],
  risk:['حاسبة الخطر الكمي: SLE وARO وALE','Quantitative risk calculator: SLE, ARO and ALE'],
  bio:['القياسات الحيوية: FAR وFRR ومعدل الخطأ المتقاطع','Biometrics: FAR, FRR and the crossover error rate']
};
function _num(id){ var e=document.getElementById(id); return e?parseFloat(String(e.value).replace(/,/g,'')):NaN; }
function _fmt(x,d){ if(!isFinite(x)) return '—'; return x.toLocaleString(state.language==='ar'?'en-GB':'en-GB',{maximumFractionDigits:(d==null?2:d)}); }
function _money(x,L){ return L ? _fmt(x,0)+' جنيه' : '£'+_fmt(x,0); }
function _hrs(h,L){ if(!isFinite(h)) return '—'; if(h>=48) return _fmt(h/24,1)+(L?' يوم':' days'); if(h>=1) return _fmt(h,2)+(L?' ساعة':' h'); return _fmt(h*60,1)+(L?' دقيقة':' min'); }
function getCalcHTML(id){
  var L=state.language==='ar';
  if(id==='avail') return '<div class="lab-scenario">'+(L?'التوافر = MTBF ÷ (MTBF + MTTR). غيّر القيم وراقب الأثر في التعطّل السنوي، ثم حلّ التحدّي.':'Availability = MTBF ÷ (MTBF + MTTR). Change the values, watch the effect on yearly downtime, then solve the challenge.')+'</div>'
    +'<div class="calc-grid"><div class="lab-field"><label class="lab-label">MTBF ('+(L?'ساعة':'hours')+')</label><input class="lab-input" id="av-mtbf" type="number" min="1" value="1000" oninput="calcRun(\'avail\')"></div>'
    +'<div class="lab-field"><label class="lab-label">MTTR ('+(L?'ساعة':'hours')+')</label><input class="lab-input" id="av-mttr" type="number" min="0" step="0.1" value="2" oninput="calcRun(\'avail\')"></div></div>'
    +'<div class="lab-field"><label class="lab-label">'+(L?'هدف اتفاقية مستوى الخدمة':'SLA target')+'</label><select class="lab-input" id="av-sla" onchange="calcRun(\'avail\')"><option value="99">99%</option><option value="99.9" selected>99.9%</option><option value="99.99">99.99%</option><option value="99.999">99.999%</option></select></div>'
    +'<div class="calc-out" id="av-out"></div>'
    +'<div class="calc-chal"><div class="cq">🎯 '+(L?'تحدٍّ: نظام التسجيل متوسط الزمن بين إخفاقاته 1000 ساعة، وتشترط الاتفاقية توافراً قدره 99.9٪. ما أقصى متوسط زمن إصلاح (MTTR) بالساعات يحقق الشرط؟':'Challenge: the registration system has an MTBF of 1,000 hours and the SLA requires 99.9% availability. What is the maximum MTTR, in hours, that meets it?')+'</div>'
    +'<div class="crow"><input class="lab-input" id="av-ans" type="number" step="0.01" placeholder="'+(L?'بالساعات':'hours')+'"><button class="btn btn-primary" style="width:auto" onclick="calcCheck(\'avail\')">✓</button></div><div class="cfb" id="av-fb"></div></div>';
  if(id==='risk') return '<div class="lab-scenario">'+(L?'SLE = قيمة الأصل × معامل التعرّض، وALE = SLE × ARO. ثم قارن ALE قبل التدبير وبعده بكلفته السنوية.':'SLE = asset value × exposure factor, and ALE = SLE × ARO. Then compare ALE before and after the control with its annual cost.')+'</div>'
    +'<div class="calc-grid"><div class="lab-field"><label class="lab-label">'+(L?'قيمة الأصل AV (جنيه)':'Asset value AV (£)')+'</label><input class="lab-input" id="rk-av" type="number" value="200000" oninput="calcRun(\'risk\')"></div>'
    +'<div class="lab-field"><label class="lab-label">'+(L?'معامل التعرّض EF (٪)':'Exposure factor EF (%)')+'</label><input class="lab-input" id="rk-ef" type="number" min="0" max="100" value="25" oninput="calcRun(\'risk\')"></div>'
    +'<div class="lab-field"><label class="lab-label">'+(L?'المعدل السنوي للحدوث ARO (مرة في السنة)':'Annualised rate of occurrence ARO (per year)')+'</label><input class="lab-input" id="rk-aro" type="number" step="0.05" min="0" value="0.2" oninput="calcRun(\'risk\')"></div>'
    +'<div class="lab-field"><label class="lab-label">'+(L?'ARO بعد التدبير':'ARO after the control')+'</label><input class="lab-input" id="rk-aro2" type="number" step="0.05" min="0" value="0.05" oninput="calcRun(\'risk\')"></div>'
    +'<div class="lab-field"><label class="lab-label">'+(L?'الكلفة السنوية للتدبير (جنيه)':'Annual cost of the control (£)')+'</label><input class="lab-input" id="rk-cost" type="number" min="0" value="4000" oninput="calcRun(\'risk\')"></div></div>'
    +'<div class="calc-out" id="rk-out"></div>'
    +'<div class="calc-chal"><div class="cq">🎯 '+(L?'تحدٍّ (السؤال 3): أصل قيمته 200,000 جنيه، تُتلف الحادثة الواحدة 25٪ منه، ويُتوقّع وقوعها مرة كل خمس سنوات. ما الخسارة السنوية المتوقعة بالجنيه؟':'Challenge (Question 3): an asset is worth £200,000, one incident destroys 25% of it, and it is expected once every five years. What is the annualised loss expectancy in pounds?')+'</div>'
    +'<div class="crow"><input class="lab-input" id="rk-ans" type="number" placeholder="ALE"><button class="btn btn-primary" style="width:auto" onclick="calcCheck(\'risk\')">✓</button></div><div class="cfb" id="rk-fb"></div></div>';
  if(id==='bio') return '<div class="lab-scenario">'+(L?'حرّك عتبة التشابه في قارئ البصمة وراقب المعدلين: رفع العتبة يقلّل قبول الغرباء (FAR) ويزيد رفض أصحاب البصمات (FRR). ابحث عن النقطة التي يتساويان عندها.':'Move the fingerprint reader\'s similarity threshold and watch both rates: raising it lowers false acceptance (FAR) and raises false rejection (FRR). Find the point where they are equal.')+'</div>'
    +'<div class="lab-field"><label class="lab-label">'+(L?'عتبة التشابه':'Similarity threshold')+': <b id="bio-tv">30</b></label><input type="range" id="bio-t" min="0" max="100" value="30" oninput="calcRun(\'bio\')" style="width:100%"></div>'
    +'<svg class="bio-chart" id="bio-svg" viewBox="0 0 320 150" role="img" aria-label="FAR / FRR"></svg>'
    +'<div class="calc-out" id="bio-out"></div>'
    +'<button class="btn btn-primary" style="margin-top:10px" onclick="calcCheck(\'bio\')">✓ '+(L?'سجّل هذه النقطة معدلَ الخطأ المتقاطع':'Record this point as the crossover error rate')+'</button><div class="cfb" id="bio-fb" style="margin-top:8px;font-weight:700"></div>';
  return '';
}
function _far(t){ return 100/(1+Math.exp((t-35)/6)); }
function _frr(t){ return 100/(1+Math.exp((65-t)/6)); }
function calcRun(id){
  var L=state.language==='ar';
  if(id==='avail'){
    var b=_num('av-mtbf'), r=_num('av-mttr'), sla=_num('av-sla'), o=document.getElementById('av-out'); if(!o) return;
    var A=b/(b+r), down=(1-A)*8760, allowY=(1-sla/100)*8760, allowM=allowY/12;
    o.innerHTML=(L?'التوافر: ':'Availability: ')+'<b>'+_fmt(A*100,3)+'%</b><br>'
      +(L?'التعطّل المتوقع في السنة: ':'Expected downtime per year: ')+'<b>'+_hrs(down,L)+'</b><br>'
      +(L?'المسموح به في الاتفاقية ('+sla+'٪): ':'Allowed by the SLA ('+sla+'%): ')+'<b>'+_hrs(allowY,L)+(L?' في السنة':' per year')+'</b> · <b>'+_hrs(allowM,L)+(L?' في الشهر':' per month')+'</b><br>'
      +(A*100>=sla?'✅ '+(L?'يحقق النظام الهدف.':'The system meets the target.'):'⚠️ '+(L?'لا يحقق النظام الهدف.':'The system misses the target.'));
  }
  if(id==='risk'){
    var av=_num('rk-av'), ef=_num('rk-ef')/100, aro=_num('rk-aro'), aro2=_num('rk-aro2'), cost=_num('rk-cost'), o2=document.getElementById('rk-out'); if(!o2) return;
    var sle=av*ef, ale=sle*aro, ale2=sle*aro2, val=ale-ale2-cost, rosi=cost>0?(ale-ale2-cost)/cost:NaN;
    o2.innerHTML='<span dir="ltr">SLE = '+_fmt(av,0)+' × '+_fmt(ef*100,1)+'% = <b>'+_money(sle,L)+'</b></span><br>'
      +'<span dir="ltr">ALE = SLE × ARO = '+_fmt(sle,0)+' × '+_fmt(aro,2)+' = <b>'+_money(ale,L)+'</b></span><br>'
      +(L?'ALE بعد التدبير = ':'ALE after the control = ')+'<b>'+_money(ale2,L)+'</b><br>'
      +(L?'قيمة التدبير = ALE قبل − ALE بعد − الكلفة = ':'Value of the safeguard = ALE before − ALE after − cost = ')+'<b style="color:'+(val>=0?'var(--secondary-d)':'var(--danger)')+'">'+_money(val,L)+'</b>'
      +(isFinite(rosi)?' · ROSI = <b>'+_fmt(rosi*100,0)+'%</b>':'')
      +'<br><span class="note">'+(L?'الرقم لا يكون أصدق من تقديراته، ولا يقيس السمعة ولا الأثر على الناس (القسم 4.4).':'The figure is no truer than its estimates, and it measures neither reputation nor the impact on people (Section 4.4).')+'</span>';
  }
  if(id==='bio'){
    var t=_num('bio-t'), far=_far(t), frr=_frr(t), svg=document.getElementById('bio-svg'); if(!svg) return;
    document.getElementById('bio-tv').textContent=t;
    var X=function(v){ return 30+v*2.8; }, Y=function(p){ return 130-p*1.15; }, pf='', pr='';
    for(var i=0;i<=100;i+=2){ pf+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(_far(i)).toFixed(1)+' '; pr+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(_frr(i)).toFixed(1)+' '; }
    svg.innerHTML='<line x1="30" y1="130" x2="310" y2="130" stroke="#A7B1BC"/><line x1="30" y1="15" x2="30" y2="130" stroke="#A7B1BC"/>'
      +'<path d="'+pf+'" fill="none" stroke="#A51D24" stroke-width="2.2" stroke-dasharray="6 3"/>'
      +'<path d="'+pr+'" fill="none" stroke="#16938F" stroke-width="2.2"/>'
      +'<line x1="'+X(t)+'" y1="12" x2="'+X(t)+'" y2="130" stroke="#1B365D" stroke-width="1.4"/>'
      +'<text x="40" y="24" font-size="10" fill="#A51D24" font-family="Tajawal,sans-serif">FAR</text>'
      +'<text x="280" y="24" font-size="10" fill="#16938F" font-family="Tajawal,sans-serif">FRR</text>'
      +'<text x="'+X(t)+'" y="144" font-size="9" fill="#1B365D" text-anchor="middle">'+t+'</text>';
    document.getElementById('bio-out').innerHTML='FAR = <b>'+_fmt(far,1)+'%</b> · FRR = <b>'+_fmt(frr,1)+'%</b><br><span class="note">'
      +(L?'المنحنى المتقطع للقبول الخاطئ، والمتصل للرفض الخاطئ؛ فالفرق بينهما لا يعتمد على اللون وحده.':'The dashed curve is false acceptance and the solid one false rejection, so the difference does not rely on colour alone.')+'</span>';
  }
}
function calcCheck(id){
  var L=state.language==='ar';
  if(id==='avail'){
    var v=_num('av-ans'), fb=document.getElementById('av-fb'), right=1000*0.001/0.999;
    if(Math.abs(v-right)<=0.05){ fb.style.color='var(--secondary-d)'; fb.textContent='✅ '+(L?'صحيح: MTTR ≤ 1000 × 0.001 ÷ 0.999 ≈ 1.0 ساعة؛ أي نحو 8.76 ساعات تعطّل في السنة.':'Correct: MTTR ≤ 1000 × 0.001 ÷ 0.999 ≈ 1.0 hour, i.e. about 8.76 hours of downtime a year.');
      lessonState.labRecallValue=(L?'التوافر: أقصى MTTR ≈ 1 ساعة لهدف 99.9٪':'Availability: max MTTR ≈ 1 h for 99.9%'); _labDoneMark(fb); completeLabStage(); }
    else { fb.style.color='var(--danger)'; fb.textContent='❌ '+(L?'ليس بعد. حُلّ المعادلة 1000 ÷ (1000 + MTTR) = 0.999 بالنسبة إلى MTTR.':'Not yet. Solve 1000 ÷ (1000 + MTTR) = 0.999 for MTTR.'); }
  }
  if(id==='risk'){
    var a=_num('rk-ans'), fb2=document.getElementById('rk-fb');
    if(Math.abs(a-10000)<=1){ fb2.style.color='var(--secondary-d)'; fb2.textContent='✅ '+(L?'صحيح: SLE = 50,000، وARO = 0.2، فـALE = 10,000 جنيه.':'Correct: SLE = 50,000 and ARO = 0.2, so ALE = £10,000.');
      lessonState.labRecallValue='ALE = £10,000'; _labDoneMark(fb2); completeLabStage(); }
    else { fb2.style.color='var(--danger)'; fb2.textContent='❌ '+(L?'ليس بعد. احسب SLE أولاً، ثم اضربه في ARO = 1 ÷ 5.':'Not yet. Compute SLE first, then multiply by ARO = 1 ÷ 5.'); }
  }
  if(id==='bio'){
    var t=_num('bio-t'), fb3=document.getElementById('bio-fb');
    if(Math.abs(t-50)<=2){ fb3.style.color='var(--secondary-d)'; fb3.textContent='✅ '+(L?'عند العتبة '+t+' يتساوى المعدلان تقريباً ('+_fmt(_far(t),1)+'٪): هذا معدل الخطأ المتقاطع، مقياس دقة النظام لا موضع العتبة المختار.':'At threshold '+t+' the two rates are roughly equal ('+_fmt(_far(t),1)+'%): this is the crossover error rate, a measure of the system\'s accuracy rather than the chosen threshold.');
      lessonState.labRecallValue='CER ≈ '+_fmt(_far(t),1)+'%'; _labDoneMark(fb3); completeLabStage(); }
    else { fb3.style.color='var(--danger)'; fb3.textContent='❌ '+(L?'المعدلان غير متساويين بعد؛ حرّك العتبة نحو نقطة تقاطع المنحنيين.':'The rates are not equal yet; move the threshold towards where the curves cross.'); }
  }
}
