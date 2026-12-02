(() => {
'use strict';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const BAND = {critical:'#c81e4a', high:'#e5662b', medium:'#d9a106', low:'#16a36a'};

const I18N = {
en:{dir:'ltr',app:'Qabool',tag:'Claim pre-check',sample:'Sample data',
 overview:'Overview',queue:'Review queue',check:'Check a claim',audit:'Audit trail',method:'How it works',more:'More',
 heroT:'Know why a claim will be rejected, before you send it.',
 heroP:'Qabool reads each claim like a careful reviewer: codes, medical necessity, duplicates, prices, approvals and the doctor\'s note. Every flag comes with the reason and the fix.',
 tryIt:'Check a claim now',openQ:'Open the review queue',
 k1:'Claims screened',k2:'Flagged before sending',k3:'Amount at risk',k4:'Fixable in one click',
 k3s:'of {t} EGP billed',k4s:'at-risk amount removed by suggested fixes',ofN:'of {n} claims',
 topReasons:'Top rejection reasons',claimsWord:'claims',riskDist:'Risk distribution',priority:'Fix these first',byProv:'Flagged share by provider',
 low:'Low',medium:'Medium',high:'High',critical:'Critical',info:'Note',
 search:'Search claim, member or provider',allBands:'All',allReasons:'All reasons',allStatus:'All statuses',sortBy:'Sort',sRisk:'Highest risk',sAmt:'Highest amount at risk',sDate:'Newest',
 cId:'Claim',cProv:'Provider',cDx:'Diagnosis',cTotal:'Billed (EGP)',cRisk:'Risk',cTop:'Main issue',cStatus:'Status',none:'None',
 st_new:'New',st_review:'In review',st_returned:'Returned to provider',st_ready:'Fixed, ready to send',st_sent:'Approved to send',
 unassigned:'Unassigned',
 back:'Back to queue',riskIndex:'Denial-risk index',billed:'Billed',atRiskAmt:'Amount at risk',flagsN:'Flags',
 member:'Member',
 tFlags:'Flags and fixes',tLines:'Claim lines',tNote:'Clinical note',tTrace:'Rule trace',tHist:'History',
 whyDenied:'Why it gets rejected',howFix:'How to fix',evidence:'Evidence',applyFix:'Apply fix and re-check',whatIf:'What-if applied',
 whatIfT:'Risk index {a} → {b}. This is a preview on a copy. The original claim is unchanged.',reset:'Back to original',
 addPA:'Add approval number',paPh:'PA-123456',
 noFlags:'No issues found by the 14 rules. This claim looks ready to send.',
 lineN:'#',code:'Code',service:'Service',qty:'Qty',unit:'Unit price',tariff:'Sample tariff',lineTotal:'Total',lineRisk:'Line risk',
 dxFound:'Diagnoses in the note',svcFound:'Services in the note',negated:'negated',
 noteMissed:'Possible diagnosis codes the claim does not carry',noteMissedWarn:'Suggestion only. The doctor must confirm any diagnosis before it is coded.',
 noteNone:'No clinical note on this claim.',noteHow:'Lexicon-based reader for Arabic (Egyptian and formal) and English. It finds known phrases and simple negation. It is not a language model.',
 passed:'Passed',flaggedN:'{n} flagged',checkedN:'{n} checked',
 reproducible:'Same input and same ruleset always give the same result.',ruleset:'Ruleset',inputHash:'Input fingerprint',
 histEmpty:'No reviewer actions yet.',
 copyMsg:'Copy message to provider',copied:'Copied',dl:'Download claim JSON',
 setStatus:'Status',assignTo:'Assign to',saved:'Saved',
 formT:'Claim details',fForm:'Form',fJson:'JSON / CSV',
 fMember:'Member ID',fProv:'Provider',fSex:'Sex',fAge:'Age',fDate:'Service date',fEmerg:'Emergency admission',fPA:'Pre-authorisation no.',
 fDx:'Diagnoses (ICD-10)',fDxPh:'Type a code or a name',fLines:'Services, tests and drugs',addLine:'Add line',fNote:'Doctor\'s note (Arabic or English)',
 readNote:'Read the note',suggest:'Suggested from note',
 run:'Run pre-check',examples:'Load an example',ex1:'Back pain with a costly MRI',ex2:'Surgery without approval',ex3:'Clean claim',ex4:'Wrong codes and old dates',
 male:'Male',female:'Female',select:'Select',remove:'Remove',
 pasteHint:'Paste one claim as JSON, or a CSV with columns claim_id, member_id, provider_id, service_date, sex, age, diagnoses (separated by ;), code, qty, unit_price, date. CSV with several claims runs as a batch.',
 uploadFile:'Upload .json or .csv',loadForm:'Load into form',runJson:'Run pre-check',
 resultsEmpty:'Results appear here',resultsEmptySub:'Load an example or fill in a claim, then run the pre-check.',
 batchT:'Batch result',openIt:'Open',
 auditT:'Audit trail',auditSub:'Every check, fix and reviewer action in this browser. Stored only on this device.',
 exportCsv:'Export CSV',clear:'Clear',cTime:'Time',cAction:'Action',cDetail:'Detail',cBy:'By',reviewer:'Reviewer (you)',engine:'Rule engine',
 a_check:'Pre-check run',a_fix:'Fix applied (preview)',a_status:'Status changed',a_assign:'Assigned',a_copy:'Message copied',a_note:'Note read',
 methodT:'How Qabool works',methodP:'A transparent rule engine, not a black box. Each decision can be traced to a rule, the evidence it used, and a fix.',
 s1:'Read',s1p:'Codes, dates, amounts, approvals and the doctor\'s note are read from the claim.',
 s2:'Check',s2p:'14 rules run, each one a plain statement a reviewer could write down. Each flag keeps its evidence.',
 s3:'Fix',s3p:'Every flag says why it is rejected and what to change. One-click fixes re-run the check so you see the effect.',
 rulesT:'The 14 rules in this demo',honestT:'What this demo is, and is not',
 honest:['All claims, members, providers, tariffs and notes are synthetic sample data made for this demo.','The code list, service catalogue, tariff and rules are samples. They are not any insurer\'s real rules or prices.','The risk index is a transparent combination of rule weights. It is not a probability of denial and no accuracy figure is claimed.','Nothing is connected to any insurer, provider or hospital system. Nothing you enter is stored on the server.'],
 liveT:'What a real pilot needs',live:['The insurer\'s own benefit schedule, tariff and pre-authorisation list','A set of past claims with their real outcomes, to tune and measure the rules','A secure feed of claims from the claims system, with the right agreements and privacy controls'],
 slow:'The server is waking up. Free hosting sleeps when idle, this takes up to a minute.',err:'Something went wrong. Try again.',
 copyHead:'Claim {id}: please correct before submission',copyLine:'Issue',copyFix:'Fix',
 skip:'Skip to content',lang:'العربية',theme:'Theme',fixesAvail:'one-click fixes available',amountShort:'EGP'},
ar:{dir:'rtl',app:'قبول',tag:'مراجعة المطالبات قبل الإرسال',sample:'بيانات تجريبية',
 overview:'نظرة عامة',queue:'قائمة المراجعة',check:'افحص مطالبة',audit:'سجل المراجعة',method:'إزاي بيشتغل',more:'المزيد',
 heroT:'اعرف ليه المطالبة هتترفض قبل ما تبعتها.',
 heroP:'قبول بيقرا كل مطالبة زي مراجع دقيق: الأكواد، الضرورة الطبية، التكرار، الأسعار، التصاريح وملاحظة الدكتور. وكل تنبيه معاه السبب والحل.',
 tryIt:'افحص مطالبة دلوقتي',openQ:'افتح قائمة المراجعة',
 k1:'مطالبات تم فحصها',k2:'اتعلّمت قبل الإرسال',k3:'مبلغ معرّض للرفض',k4:'ينحل بضغطة واحدة',
 k3s:'من {t} جنيه مطالب بيها',k4s:'من المبلغ المعرّض بتتشال بالحلول المقترحة',ofN:'من {n} مطالبة',
 topReasons:'أكتر أسباب الرفض',claimsWord:'مطالبة',riskDist:'توزيع الخطورة',priority:'ابدأ بالمطالبات دي',byProv:'نسبة التنبيهات حسب مقدم الخدمة',
 low:'منخفض',medium:'متوسط',high:'مرتفع',critical:'حرج',info:'ملحوظة',
 search:'ابحث برقم المطالبة أو المشترك أو مقدم الخدمة',allBands:'الكل',allReasons:'كل الأسباب',allStatus:'كل الحالات',sortBy:'الترتيب',sRisk:'الأعلى خطورة',sAmt:'الأعلى مبلغ معرّض',sDate:'الأحدث',
 cId:'المطالبة',cProv:'مقدم الخدمة',cDx:'التشخيص',cTotal:'المطالب بيه (جنيه)',cRisk:'الخطورة',cTop:'المشكلة الأساسية',cStatus:'الحالة',none:'لا يوجد',
 st_new:'جديدة',st_review:'قيد المراجعة',st_returned:'رجعت لمقدم الخدمة',st_ready:'اتصلحت وجاهزة',st_sent:'تمت الموافقة على الإرسال',
 unassigned:'بدون مسؤول',
 back:'الرجوع للقائمة',riskIndex:'مؤشر خطر الرفض',billed:'المطالب بيه',atRiskAmt:'المبلغ المعرّض',flagsN:'التنبيهات',
 member:'المشترك',
 tFlags:'التنبيهات والحلول',tLines:'بنود المطالبة',tNote:'الملاحظة الطبية',tTrace:'تتبع القواعد',tHist:'السجل',
 whyDenied:'ليه بتترفض',howFix:'إزاي تتصلح',evidence:'الدليل',applyFix:'طبّق الحل وأعد الفحص',whatIf:'تجربة حل',
 whatIfT:'مؤشر الخطر {a} ← {b}. ده معاينة على نسخة. المطالبة الأصلية ما اتغيرتش.',reset:'الرجوع للأصل',
 addPA:'أضف رقم الموافقة',paPh:'PA-123456',
 noFlags:'مفيش مشاكل من القواعد الـ14. المطالبة دي شكلها جاهزة للإرسال.',
 lineN:'#',code:'الكود',service:'الخدمة',qty:'الكمية',unit:'سعر الوحدة',tariff:'تعريفة العينة',lineTotal:'الإجمالي',lineRisk:'خطورة البند',
 dxFound:'تشخيصات في الملاحظة',svcFound:'خدمات في الملاحظة',negated:'منفي',
 noteMissed:'أكواد تشخيص محتملة مش موجودة في المطالبة',noteMissedWarn:'مجرد اقتراح. لازم الدكتور يأكد أي تشخيص قبل ما يتكوّد.',
 noteNone:'مفيش ملاحظة طبية على المطالبة دي.',noteHow:'قارئ بيعتمد على قاموس عبارات عربي (مصري وفصحى) وإنجليزي، بيلاقي العبارات المعروفة والنفي البسيط. مش نموذج لغوي.',
 passed:'سليمة',flaggedN:'{n} تنبيه',checkedN:'تم فحص {n}',
 reproducible:'نفس المدخلات ونفس القواعد بتدي نفس النتيجة دايماً.',ruleset:'إصدار القواعد',inputHash:'بصمة المدخلات',
 histEmpty:'لسه مفيش إجراءات من المراجع.',
 copyMsg:'انسخ رسالة لمقدم الخدمة',copied:'اتنسخت',dl:'نزّل المطالبة JSON',
 setStatus:'الحالة',assignTo:'إسناد إلى',saved:'اتحفظ',
 formT:'بيانات المطالبة',fForm:'نموذج',fJson:'JSON / CSV',
 fMember:'رقم المشترك',fProv:'مقدم الخدمة',fSex:'النوع',fAge:'السن',fDate:'تاريخ الخدمة',fEmerg:'دخول طوارئ',fPA:'رقم التصريح المسبق',
 fDx:'التشخيصات (ICD-10)',fDxPh:'اكتب كود أو اسم',fLines:'الخدمات والتحاليل والأدوية',addLine:'أضف بند',fNote:'ملاحظة الدكتور (عربي أو إنجليزي)',
 readNote:'اقرأ الملاحظة',suggest:'مقترح من الملاحظة',
 run:'شغّل الفحص',examples:'حمّل مثال',ex1:'ألم ظهر مع رنين غالي',ex2:'عملية من غير موافقة',ex3:'مطالبة سليمة',ex4:'أكواد غلط وتواريخ قديمة',
 male:'ذكر',female:'أنثى',select:'اختر',remove:'احذف',
 pasteHint:'الصق مطالبة واحدة بصيغة JSON، أو ملف CSV بالأعمدة: claim_id, member_id, provider_id, service_date, sex, age, diagnoses (يفصل بينهم ;), code, qty, unit_price, date. ملف CSV فيه أكتر من مطالبة بيتفحص كدفعة.',
 uploadFile:'ارفع ملف .json أو .csv',loadForm:'حمّل في النموذج',runJson:'شغّل الفحص',
 resultsEmpty:'النتيجة هتظهر هنا',resultsEmptySub:'حمّل مثال أو املا مطالبة وبعدين شغّل الفحص.',
 batchT:'نتيجة الدفعة',openIt:'افتح',
 auditT:'سجل المراجعة',auditSub:'كل فحص وحل وإجراء مراجع في المتصفح ده. محفوظ على الجهاز بس.',
 exportCsv:'صدّر CSV',clear:'مسح',cTime:'الوقت',cAction:'الإجراء',cDetail:'التفاصيل',cBy:'بواسطة',reviewer:'المراجع (أنت)',engine:'محرك القواعد',
 a_check:'تشغيل فحص',a_fix:'تطبيق حل (معاينة)',a_status:'تغيير الحالة',a_assign:'إسناد',a_copy:'نسخ رسالة',a_note:'قراءة ملاحظة',
 methodT:'إزاي بيشتغل قبول',methodP:'محرك قواعد واضح مش صندوق أسود. كل قرار تقدر توصله لقاعدة، والدليل اللي استخدمته، وحل.',
 s1:'يقرا',s1p:'بيقرا الأكواد والتواريخ والمبالغ والتصاريح وملاحظة الدكتور من المطالبة.',
 s2:'يفحص',s2p:'14 قاعدة بتشتغل، كل واحدة جملة بسيطة ممكن مراجع يكتبها. وكل تنبيه محتفظ بدليله.',
 s3:'يصلّح',s3p:'كل تنبيه بيقول ليه بتترفض وإيه اللي يتغير. الحلول بضغطة بتعيد الفحص عشان تشوف الأثر.',
 rulesT:'القواعد الـ14 في النسخة دي',honestT:'النسخة دي إيه وإيه مش هي',
 honest:['كل المطالبات والمشتركين ومقدمي الخدمة والتعريفات والملاحظات بيانات تجريبية متصنعة للنسخة دي.','قائمة الأكواد وكتالوج الخدمات والتعريفة والقواعد عينات. مش قواعد أو أسعار أي شركة تأمين حقيقية.','مؤشر الخطورة تجميع واضح لأوزان القواعد. مش احتمال رفض ومفيش أي رقم دقة بيتم ادعاؤه.','مفيش أي ربط مع شركة تأمين أو مقدم خدمة أو مستشفى. ومفيش حاجة بتدخلها بتتخزن على السيرفر.'],
 liveT:'اللي محتاجه التجربة الحقيقية',live:['جدول المنافع والتعريفة وقائمة التصاريح المسبقة الخاصة بشركة التأمين','مجموعة مطالبات سابقة بنتايجها الحقيقية لضبط وقياس القواعد','وصلة آمنة لاستقبال المطالبات من نظام المطالبات، مع الاتفاقيات وضوابط الخصوصية المناسبة'],
 slow:'السيرفر بيصحى. الاستضافة المجانية بتنام وقت الخمول، ممكن ياخد لحد دقيقة.',err:'حصلت مشكلة. جرّب تاني.',
 copyHead:'المطالبة {id}: برجاء التصحيح قبل الإرسال',copyLine:'المشكلة',copyFix:'التصحيح',
 skip:'تخطي للمحتوى',lang:'English',theme:'المظهر',fixesAvail:'حل بضغطة متاح',amountShort:'جنيه'}
};

const ST = {lang: localStorage.qb_lang || ((navigator.language||'').startsWith('en') ? 'en' : 'ar'),
  theme: localStorage.qb_theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'),
  meta:null, claims:null, stats:null, view:null, f:{band:'all',reason:'all',status:'all',q:'',sort:'risk'},
  tri: JSON.parse(localStorage.qb_tri || '{}'), audit: JSON.parse(localStorage.qb_audit || '[]'),
  detail:null, form:null, result:null, tab:'flags', ftab:'form'};
const t = (k, v) => { let s = (I18N[ST.lang][k] ?? I18N.en[k] ?? k); if (v && typeof s === 'string') for (const x in v) s = s.replace('{'+x+'}', v[x]); return s; };
const L = o => (o && typeof o === 'object') ? (o[ST.lang] ?? o.en ?? '') : (o ?? '');
const n0 = x => Math.round(x).toLocaleString('en-US');
const money = x => n0(x) + ' ' + t('amountShort');

const ICON = {
 home:'<path d="M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
 list:'<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
 check:'<path d="M12 3l8 3v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 audit:'<path d="M12 8v5l3 2"/><circle cx="12" cy="12" r="9"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
 sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 moon:'<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>',
 chev:'<path d="M9 6l6 6-6 6"/>',
};
const ic = (n, extra='') => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${extra}>${ICON[n]}</svg>`;
const LOGO = `<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14b8a6"/><stop offset="1" stop-color="#2563eb"/></linearGradient></defs><rect width="64" height="64" rx="16" fill="url(#lg)"/><path d="M32 12l16 6v12c0 10-7 18-16 22-9-4-16-12-16-22V18z" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><path d="M24 32l6 6 11-12" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

function toast(m){const e=$('#toast');e.textContent=m;e.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove('show'),2200)}
async function api(path, body){
  const slow = setTimeout(()=>toast(t('slow')), 6000);
  try{
    const r = await fetch(path, body ? {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)} : undefined);
    if(!r.ok) throw new Error((await r.json().catch(()=>({}))).detail || r.status);
    return await r.json();
  } finally { clearTimeout(slow); }
}
function logA(action, claim, detail){
  ST.audit.unshift({ts:new Date().toISOString(), action, claim:claim||'', detail:detail||'', by: action==='a_check'||action==='a_fix'||action==='a_note' ? 'engine':'user'});
  ST.audit = ST.audit.slice(0,300); localStorage.qb_audit = JSON.stringify(ST.audit);
}
const bandChip = b => `<span class="chip sev-${b}">${t(b)}</span>`;
const reasonName = k => L(ST.meta.reasons[k]) || k;
const provName = id => { const p = ST.meta.providers.find(x=>x.id===id); return p ? L(p) : (id || '—'); };
const dxName = c => { const d = ST.meta.icd.find(x=>x.code===c); return d ? L(d) : ''; };
const svcOf = c => ST.meta.services.find(x=>x.code===c);
const statusOf = id => (ST.tri[id]||{}).status || 'new';
const assignOf = id => (ST.tri[id]||{}).assignee || '';
const REVIEWERS = {en:['Mona','Karim','Nora'], ar:['منى','كريم','نورا']};
const STATUSES = ['new','review','returned','ready','sent'];

function gauge(index, band){
  const C = 2*Math.PI*54, off = C*(1-index/100);
  return `<div class="gauge" role="img" aria-label="${t('riskIndex')} ${index}"><svg viewBox="0 0 132 132"><circle cx="66" cy="66" r="54" fill="none" stroke="var(--soft)" stroke-width="13"/><circle cx="66" cy="66" r="54" fill="none" stroke="${BAND[band]}" stroke-width="13" stroke-linecap="round" stroke-dasharray="${C}" stroke-dashoffset="${off}"/></svg><div class="c"><div><b style="color:${BAND[band]}">${index}</b><small>${t(band)}</small></div></div></div>`;
}
const riskbar = (i, b) => `<span class="riskbar"><span class="b"><i style="width:${i}%;background:${BAND[b]}"></i></span><b>${i}</b></span>`;

/* ---------- chrome ---------- */
const NAV = [['overview','home'],['queue','list'],['check','check'],['audit','audit'],['method','info']];
function chrome(){
  const lg = ST.lang, I = I18N[lg];
  document.documentElement.lang = lg; document.documentElement.dir = I.dir; document.documentElement.dataset.theme = ST.theme;
  $('#skip').textContent = t('skip');
  $('#side').innerHTML = `<div class="brand">${LOGO}<div><b>${t('app')}${lg==='ar'?' <span style="opacity:.7;font-weight:500;font-size:15px">Qabool</span>':''}</b><small>${t('tag')}</small></div></div>
   <nav class="nav" aria-label="Primary">${NAV.map(([k,i])=>`<a href="#/${k}" data-k="${k}">${ic(i)}${t(k)}</a>`).join('')}</nav>
   <div class="foot">${t('sample')} · v${ST.meta?.version||''}<br>${ST.meta?.ruleset||''}</div>`;
  $('#tabbar').innerHTML = NAV.map(([k,i])=>`<a href="#/${k}" data-k="${k}">${ic(i)}<span>${t(k==='method'?'more':k)}</span></a>`).join('');
  $('#top').innerHTML = `<h1 id="ttl"></h1><span class="sp"></span><span class="pill">● ${t('sample')}</span>
   <button class="ibtn" id="bt" aria-label="${t('theme')}">${ic(ST.theme==='dark'?'sun':'moon')}</button>
   <button class="ibtn" id="bl" lang="${lg==='ar'?'en':'ar'}">${t('lang')}</button>`;
  $('#bt').onclick = () => { ST.theme = ST.theme==='dark'?'light':'dark'; localStorage.qb_theme = ST.theme; chrome(); route(); };
  $('#bl').onclick = () => { ST.lang = lg==='ar'?'en':'ar'; localStorage.qb_lang = ST.lang; chrome(); route(); };
}
function setActive(k){ $$('.nav a,.tabbar a').forEach(a=>{const on=a.dataset.k===k;a.classList.toggle('on',on);on?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current')}); }

/* ---------- overview ---------- */
function vOverview(){
  const s = ST.stats, rows = ST.claims;
  const pr = [...rows].filter(r=>r.flags>0).sort((a,b)=>b.index*b.at_risk-a.index*a.at_risk).slice(0,6);
  const maxR = Math.max(...s.reasons.map(r=>r.claims));
  const bandTot = s.bands.low+s.bands.medium+s.bands.high+s.bands.critical;
  const rec = s.at_risk - s.fixed_at_risk;
  return `<section class="hero"><span class="pill" style="margin-bottom:14px">● ${t('sample')}</span><h2>${t('heroT')}</h2><p>${t('heroP')}</p>
   <div class="cta"><a class="btn" href="#/check">${t('tryIt')}</a><a class="btn ghost" href="#/queue">${t('openQ')}</a></div></section>
   <div class="grid g4 mt">
    <div class="card kpi"><div class="l">${t('k1')}</div><div class="v">${n0(s.claims)}</div><div class="s">${money(s.total)}</div></div>
    <div class="card kpi"><div class="l">${t('k2')}</div><div class="v">${n0(s.flagged)}</div><div class="s">${t('ofN',{n:n0(s.claims)})} · ${Math.round(100*s.flagged/s.claims)}%</div></div>
    <div class="card kpi"><div class="l">${t('k3')}</div><div class="v">${n0(s.at_risk)}</div><div class="s">${t('k3s',{t:n0(s.total)})}</div></div>
    <div class="card kpi"><div class="l">${t('k4')}</div><div class="v">${n0(rec)} <span class="tag">${Math.round(100*rec/Math.max(1,s.at_risk))}%</span></div><div class="s">${t('k4s')}</div></div>
   </div>
   <div class="grid g2 mt">
    <div class="card"><h2>${t('topReasons')}</h2><div class="bars">${s.reasons.map(r=>`<a class="row" href="#/queue?reason=${r.key}" style="color:inherit"><span>${L(r)}</span><span class="bar"><i style="width:${Math.round(100*r.claims/maxR)}%"></i></span><span class="n">${r.claims}</span></a>`).join('')}</div></div>
    <div class="card"><h2>${t('riskDist')}</h2><div class="stack" role="img" aria-label="${t('riskDist')}">${['low','medium','high','critical'].map(b=>`<i style="width:${100*s.bands[b]/bandTot}%;background:${BAND[b]}" title="${t(b)} ${s.bands[b]}"></i>`).join('')}</div>
     <div class="legend">${['low','medium','high','critical'].map(b=>`<span style="--c:${BAND[b]}">${t(b)} <b>${s.bands[b]}</b></span>`).join('')}</div>
     <h2 style="margin-top:26px">${t('byProv')}</h2>
     <div class="bars">${s.providers.slice(0,5).map(p=>`<div class="row"><span>${L(p)}</span><span class="bar"><i style="width:${Math.round(100*p.flagged/p.claims)}%"></i></span><span class="n">${Math.round(100*p.flagged/p.claims)}%</span></div>`).join('')}</div></div>
   </div>
   <div class="card mt"><h2>${t('priority')}</h2><div class="list">${pr.map(r=>`<div class="it" tabindex="0" role="link" data-go="${r.id}"><div class="score sev-${r.band}">${r.index}</div><div><b>${r.id} · ${esc(provName(r.provider_id))}</b><small>${r.top?esc(L(r.top.title)):''}</small></div><div style="text-align:end"><b>${money(r.at_risk)}</b><br><small>${r.flags} ${t('flagsN')}</small></div></div>`).join('')}</div></div>
   <p class="disc">${t('honest')[0]} ${t('honest')[2]}</p>`;
}

/* ---------- queue ---------- */
function filtered(){
  const f = ST.f, q = f.q.trim().toLowerCase();
  let r = ST.claims.filter(c => (f.band==='all'||c.band===f.band) && (f.reason==='all'||c.reasons[f.reason]) && (f.status==='all'||statusOf(c.id)===f.status)
    && (!q || (c.id+' '+c.member_id+' '+provName(c.provider_id)+' '+c.dx.join(' ')).toLowerCase().includes(q)));
  r.sort((a,b)=> f.sort==='amt' ? b.at_risk-a.at_risk : f.sort==='date' ? b.date.localeCompare(a.date) : b.index-a.index || b.at_risk-a.at_risk);
  return r;
}
function vQueue(){
  const f = ST.f;
  return `<div class="toolbar"><input id="q" type="search" placeholder="${t('search')}" value="${esc(f.q)}" aria-label="${t('search')}">
   <select id="fr" aria-label="${t('allReasons')}"><option value="all">${t('allReasons')}</option>${Object.keys(ST.meta.reasons).map(k=>`<option value="${k}" ${f.reason===k?'selected':''}>${reasonName(k)}</option>`).join('')}</select>
   <select id="fs" aria-label="${t('allStatus')}"><option value="all">${t('allStatus')}</option>${STATUSES.map(k=>`<option value="${k}" ${f.status===k?'selected':''}>${t('st_'+k)}</option>`).join('')}</select>
   <select id="fo" aria-label="${t('sortBy')}"><option value="risk" ${f.sort==='risk'?'selected':''}>${t('sRisk')}</option><option value="amt" ${f.sort==='amt'?'selected':''}>${t('sAmt')}</option><option value="date" ${f.sort==='date'?'selected':''}>${t('sDate')}</option></select></div>
   <div class="chips" style="margin-bottom:14px" role="group">${['all','critical','high','medium','low'].map(b=>`<button class="chipb ${f.band===b?'on':''}" data-band="${b}" aria-pressed="${f.band===b}">${b==='all'?t('allBands'):t(b)}${b==='all'?'':' '+ST.claims.filter(c=>c.band===b).length}</button>`).join('')}</div>
   <div class="card" style="padding:6px 8px"><div id="qt"></div></div>`;
}
function qTable(){
  const rows = filtered();
  $('#qt').innerHTML = rows.length ? `<table class="rt"><thead><tr><th>${t('cId')}</th><th>${t('cProv')}</th><th>${t('cDx')}</th><th>${t('cTotal')}</th><th>${t('cRisk')}</th><th>${t('cTop')}</th><th>${t('cStatus')}</th></tr></thead><tbody>${rows.slice(0,150).map(r=>`<tr class="click" tabindex="0" data-go="${r.id}">
   <td data-l="${t('cId')}"><b>${r.id}</b><br><small class="mono" style="color:var(--muted)">${esc(r.member_id||'—')}</small></td>
   <td data-l="${t('cProv')}">${esc(provName(r.provider_id))}</td>
   <td data-l="${t('cDx')}">${r.dx.map(esc).join(', ')||'—'}</td>
   <td data-l="${t('cTotal')}">${n0(r.total)}</td>
   <td data-l="${t('cRisk')}">${riskbar(r.index,r.band)}</td>
   <td data-l="${t('cTop')}" style="max-width:280px">${r.top?`<span class="chip sev-${r.top.severity}">${t(r.top.severity)}</span> ${esc(L(r.top.title))}`:'<span class="ok">✓</span>'}</td>
   <td data-l="${t('cStatus')}"><span class="chip">${t('st_'+statusOf(r.id))}</span></td></tr>`).join('')}</tbody></table>` : `<div class="empty"><div class="big">🔎</div>${t('none')}</div>`;
  $$('#qt [data-go]').forEach(e=>{e.onclick=()=>location.hash='#/claim/'+e.dataset.go;e.onkeydown=ev=>{if(ev.key==='Enter')e.click()}});
}
function bindQueue(){
  $('#q').oninput = e => { ST.f.q = e.target.value; qTable(); };
  $('#fr').onchange = e => { ST.f.reason = e.target.value; qTable(); };
  $('#fs').onchange = e => { ST.f.status = e.target.value; qTable(); };
  $('#fo').onchange = e => { ST.f.sort = e.target.value; qTable(); };
  $$('.chipb').forEach(b=>b.onclick=()=>{ST.f.band=b.dataset.band;$$('.chipb').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});qTable()});
  qTable();
}

/* ---------- result renderer (shared) ---------- */
function flagHTML(f, i, ctx){
  const open = i < 2 ? 'open' : '';
  const c = f.severity==='info' ? 'var(--info)' : BAND[f.severity];
  const fixBtn = f.fix_op ? (f.fix_op.needs_input
    ? `<input id="pa${i}" placeholder="${t('paPh')}" data-pa="${i}" dir="ltr" aria-label="${t('addPA')}"><button class="btn sm green" data-fix="${i}">${t('addPA')}</button>`
    : `<button class="btn sm green" data-fix="${i}">⚡ ${t('applyFix')}</button>`) : '';
  return `<article class="flag ${open}" style="--c:${c}"><div class="h" tabindex="0" role="button" aria-expanded="${!!open}" data-tg><span class="chip sev-${f.severity}">${t(f.severity)}</span><div class="t">${esc(L(f.title))}<div class="m"><span class="chip">${f.rule}</span><span class="chip">${esc(reasonName(f.reason))}</span>${f.amount?`<span class="chip">${money(f.amount)}</span>`:''}${f.lines.length?`<span class="chip">${t('lineN')}${f.lines.map(x=>x+1).join(', ')}</span>`:''}</div></div></div>
   <div class="bd"><div class="sec"><b>${t('whyDenied')}</b>${esc(L(f.why))}</div>
   ${f.evidence.length?`<div class="sec"><b>${t('evidence')}</b>${f.evidence.map(e=>`<div class="ev"><span>${esc(L(e.label))}:</span><span class="mono">${esc(L(e.value))}</span></div>`).join('')}</div>`:''}
   <div class="fixbox"><b>${t('howFix')}</b><div>${esc(L(f.fix))}</div>${fixBtn && ctx.canFix ? `<div class="acts">${fixBtn}</div>`:''}</div></div></article>`;
}
function linesHTML(res){
  const c = res.claim;
  return `<div style="overflow-x:auto"><table class="rt"><thead><tr><th>${t('lineN')}</th><th>${t('service')}</th><th>${t('qty')}</th><th>${t('unit')}</th><th>${t('tariff')}</th><th>${t('lineTotal')}</th><th>${t('lineRisk')}</th></tr></thead><tbody>${c.lines.map((l,i)=>{const s=svcOf(l.code);const lr=res.risk.line_risk[i]||0;const b=lr>=75?'critical':lr>=45?'high':lr>=20?'medium':'low';
   return `<tr><td data-l="${t('lineN')}">${i+1}</td><td data-l="${t('service')}"><b>${esc(s?L(s):l.code)}</b><br><small class="mono" style="color:var(--muted)">${esc(l.code)} · ${esc(l.date)}</small></td><td data-l="${t('qty')}">${l.qty}</td><td data-l="${t('unit')}">${n0(l.unit_price)}</td><td data-l="${t('tariff')}">${s?n0(s.price):'—'}</td><td data-l="${t('lineTotal')}">${n0(l.qty*l.unit_price)}</td><td data-l="${t('lineRisk')}">${lr?riskbar(lr,b):'<span class="ok">✓</span>'}</td></tr>`}).join('')}</tbody></table></div>`;
}
function noteHTML(res){
  const nr = res.note, txt = res.claim.note;
  if(!nr || !txt) return `<div class="empty">${t('noteNone')}</div>`;
  const mark = {};
  nr.spans.forEach(s=>{for(let i=s.start;i<s.end;i++)mark[i]={s,first:i===s.start,last:i===s.end-1}});
  let html='';
  nr.words.forEach((w,i)=>{
    const m = mark[i];
    if(m && m.first){const cls=m.s.negated?'neg':m.s.kind;html+=`<mark class="${cls}" title="${esc(m.s.code)}">`}
    html+=esc(w);
    if(m && m.last) html+='</mark>';
    html+= nr.breaks[i] ? '. ' : ' ';
  });
  const coded = new Set(res.claim.diagnoses);
  const missed = nr.diagnoses.filter(d=>!d.negated && !coded.has(d.code));
  return `<div class="note" dir="auto">${html}</div><p style="color:var(--muted);font-size:12.5px">${t('noteHow')}</p>
   <div class="grid g2b mt"><div><b>${t('dxFound')}</b><div class="nr">${nr.diagnoses.map(d=>`<span class="chip sev-${d.negated?'critical':'info'}">${esc(d.code)} · ${esc(L(d.name))}${d.negated?' ('+t('negated')+')':''}</span>`).join('')||'—'}</div></div>
   <div><b>${t('svcFound')}</b><div class="nr">${nr.services.map(d=>`<span class="chip sev-${d.negated?'critical':'low'}">${esc(L(d.name))}${d.negated?' ('+t('negated')+')':''}</span>`).join('')||'—'}</div></div></div>
   ${missed.length?`<div class="fixbox mt" style="background:var(--info-bg)"><b>${t('noteMissed')}</b><div class="nr">${missed.map(d=>`<span class="chip sev-info">${esc(d.code)} · ${esc(L(d.name))}</span>`).join('')}</div><small>${t('noteMissedWarn')}</small></div>`:''}`;
}
function traceHTML(res){
  return `<div class="trace">${res.trace.map(r=>`<div class="tr"><span class="id">${r.rule}</span><span>${esc(L(r.title))}<br><small style="color:var(--muted)">${t('checkedN',{n:r.checked})}</small></span>${r.flags?`<span class="bad">${t('flaggedN',{n:r.flags})}</span>`:`<span class="ok">✓ ${t('passed')}</span>`}</div>`).join('')}</div>
   <p class="disc">${t('reproducible')}<br>${t('ruleset')}: <span class="mono">${esc(res.ruleset)}</span> · ${t('inputHash')}: <span class="mono">${esc(res.input_hash)}</span></p>`;
}
function summaryHTML(res){
  const r = res.risk;
  const fixable = res.flags.filter(f=>f.fix_op&&!f.fix_op.needs_input).length;
  return `<div class="card"><div class="sum">${gauge(r.index, r.band)}<div class="kv">
   <div><small>${t('billed')}</small><b>${money(r.total)}</b></div><div><small>${t('atRiskAmt')}</small><b style="color:${r.at_risk?BAND.high:'var(--low)'}">${money(r.at_risk)}</b></div>
   <div><small>${t('flagsN')}</small><b>${r.flag_count}</b></div><div><small>${t('riskIndex')}</small><b>${bandChip(r.band)}</b></div>
   ${fixable?`<div style="grid-column:1/-1"><span class="chip sev-low">⚡ ${fixable} ${t('fixesAvail')}</span></div>`:''}</div></div></div>`;
}
function resultHTML(res, ctx){
  const tabs = [['flags',t('tFlags')+' ('+res.flags.length+')'],['lines',t('tLines')],['note',t('tNote')],['trace',t('tTrace')]];
  if(ctx.hist) tabs.push(['hist',t('tHist')]);
  const body = ST.tab==='flags' ? (res.flags.length ? res.flags.map((f,i)=>flagHTML(f,i,ctx)).join('') : `<div class="empty"><div class="big">✅</div>${t('noFlags')}</div>`)
    : ST.tab==='lines' ? linesHTML(res) : ST.tab==='note' ? noteHTML(res) : ST.tab==='trace' ? traceHTML(res) : histHTML(res.claim.claim_id);
  return `${ctx.whatif||''}${summaryHTML(res)}<div class="tabs" role="tablist">${tabs.map(([k,l])=>`<button role="tab" aria-selected="${ST.tab===k}" class="${ST.tab===k?'on':''}" data-tab="${k}">${l}</button>`).join('')}</div><div class="tabbody" style="padding-top:8px">${body}</div>`;
}
function bindResult(root, getRes, onFix, rerender){
  $$('[data-tab]',root).forEach(b=>b.onclick=()=>{ST.tab=b.dataset.tab;rerender()});
  $$('[data-tg]',root).forEach(h=>{const tg=()=>{const a=h.parentElement;a.classList.toggle('open');h.setAttribute('aria-expanded',a.classList.contains('open'))};h.onclick=tg;h.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();tg()}}});
  $$('[data-fix]',root).forEach(b=>b.onclick=()=>{
    const f = getRes().flags[+b.dataset.fix]; let op = {...f.fix_op};
    if(op.needs_input){const inp=$('[data-pa="'+b.dataset.fix+'"]',root);const v=inp.value.trim();if(!v){inp.focus();return}op.value=v}
    onFix(op,f);
  });
}

/* ---------- claim detail ---------- */
function histHTML(id){
  const ev = ST.audit.filter(a=>a.claim===id);
  return ev.length ? `<table><thead><tr><th>${t('cTime')}</th><th>${t('cAction')}</th><th>${t('cDetail')}</th></tr></thead><tbody>${ev.map(a=>`<tr><td class="mono">${new Date(a.ts).toLocaleString('en-GB')}</td><td>${t(a.action)}</td><td>${esc(a.detail)}</td></tr>`).join('')}</tbody></table>` : `<div class="empty">${t('histEmpty')}</div>`;
}
function providerMsg(res){
  const id = res.claim.claim_id || '';
  const items = res.flags.filter(f=>f.severity!=='info');
  return t('copyHead',{id}) + '\n\n' + items.map((f,i)=>`${i+1}. ${t('copyLine')}: ${L(f.title)}\n   ${t('copyFix')}: ${L(f.fix)}`).join('\n');
}
async function vClaim(id){
  const orig = await api('/api/claims/'+encodeURIComponent(id));
  ST.detail = {orig, cur: orig};
  drawClaim();
}
function drawClaim(){
  const d = ST.detail, res = d.cur, c = res.claim, id = c.claim_id;
  const changed = d.cur !== d.orig;
  const whatif = changed ? `<div class="whatif"><span>⚡</span><div style="flex:1"><b>${t('whatIf')}</b><div>${t('whatIfT',{a:d.orig.risk.index,b:res.risk.index})}</div></div><button class="btn sm sec" id="rst">${t('reset')}</button></div>` : '';
  const st = statusOf(id), as = assignOf(id);
  $('#main').innerHTML = `<button class="crumb" id="bk">${ic('chev','style="transform:scaleX(-1);width:16px;height:16px"')} ${t('back')}</button>
   <div class="card" style="margin-bottom:16px"><div style="display:flex;gap:14px;flex-wrap:wrap;align-items:center;justify-content:space-between"><div><h2 style="margin:0 0 4px;font-size:20px">${esc(id)}</h2><div style="color:var(--muted)">${esc(provName(c.provider_id))} · ${t('member')} <span class="mono">${esc(c.member_id||'—')}</span> · ${esc(c.service_date)}</div>
   <div class="dxs" style="margin-top:8px">${c.diagnoses.map(x=>`<span class="chip" title="${esc(dxName(x))}">${esc(x)}${dxName(x)?' · '+esc(dxName(x)):''}</span>`).join('')}</div></div>
   <div style="display:flex;gap:8px;flex-wrap:wrap" class="f"><div><label for="ss">${t('setStatus')}</label><select id="ss">${STATUSES.map(k=>`<option value="${k}" ${st===k?'selected':''}>${t('st_'+k)}</option>`).join('')}</select></div>
   <div><label for="sa">${t('assignTo')}</label><select id="sa"><option value="">${t('unassigned')}</option>${REVIEWERS[ST.lang].map((n,i)=>`<option value="${REVIEWERS.en[i]}" ${as===REVIEWERS.en[i]?'selected':''}>${n}</option>`).join('')}</select></div></div></div>
   <div class="row-actions"><button class="btn sm sec" id="cp">📋 ${t('copyMsg')}</button><a class="btn sm sec" href="/api/export/${encodeURIComponent(id)}" download="${esc(id)}.json">⬇ ${t('dl')}</a></div></div>
   <div id="rs">${resultHTML(res,{canFix:true,hist:true,whatif})}</div>`;
  $('#bk').onclick = () => (location.hash='#/queue');
  $('#ss').onchange = e => { ST.tri[id]={...(ST.tri[id]||{}),status:e.target.value}; localStorage.qb_tri=JSON.stringify(ST.tri); logA('a_status',id,t('st_'+e.target.value)); toast(t('saved')); };
  $('#sa').onchange = e => { ST.tri[id]={...(ST.tri[id]||{}),assignee:e.target.value}; localStorage.qb_tri=JSON.stringify(ST.tri); logA('a_assign',id,e.target.value||t('unassigned')); toast(t('saved')); };
  $('#cp').onclick = async () => { const m=providerMsg(res); try{await navigator.clipboard.writeText(m)}catch(e){const ta=document.createElement('textarea');ta.value=m;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove()} logA('a_copy',id,''); toast(t('copied')); };
  if($('#rst')) $('#rst').onclick = () => { d.cur = d.orig; drawClaim(); };
  bindResult($('#rs'), () => d.cur, async (op,f) => {
    const out = await api('/api/fix',{claim:d.cur.claim, op});
    d.cur = {...out.after, claim:{...out.claim, claim_id:id}}; logA('a_fix',id,`${f.rule}: ${L(f.title)} (${out.before.index}→${out.after.risk.index})`); drawClaim();
  }, drawClaim);
}

/* ---------- check a claim ---------- */
const EXAMPLES = {
 ex1:{member_id:'MBR-318420',provider_id:'PRV-03',sex:'M',age:38,service_date:'2026-11-26',diagnoses:['M54.5'],preauth_no:'',emergency:false,
  lines:[{code:'S-CON-SP',qty:1,unit_price:450,date:'2026-11-26'},{code:'S-RAD-MLS',qty:1,unit_price:4900,date:'2026-11-26'},{code:'S-RAD-MLS',qty:1,unit_price:4900,date:'2026-11-26'}],history:[{code:'S-RAD-MLS',date:'2026-10-05'}],
  note:'مريض بيشتكي من ألم أسفل الظهر من أسبوعين بدون تنميل أو ضعف. تم الكشف وإعطاء مسكن وجلسات علاج طبيعي. لا يوجد كسر.'},
 ex2:{member_id:'MBR-550192',provider_id:'PRV-07',sex:'F',age:67,service_date:'2026-11-22',diagnoses:['H25.9'],preauth_no:'',emergency:false,
  lines:[{code:'S-CON-SP',qty:1,unit_price:450,date:'2026-11-22'},{code:'S-SUR-CAT',qty:1,unit_price:11000,date:'2026-11-22'}],history:[],
  note:'مياه بيضاء في العين اليمنى مع ضعف في النظر. تم عمل عملية مياه بيضاء مع عدسة.'},
 ex3:{member_id:'MBR-120874',provider_id:'PRV-02',sex:'M',age:54,service_date:'2026-11-25',diagnoses:['I10'],preauth_no:'',emergency:false,
  lines:[{code:'S-CON-SP',qty:1,unit_price:450,date:'2026-11-25'},{code:'S-CAR-ECG',qty:1,unit_price:120,date:'2026-11-25'},{code:'S-DRG-AML',qty:1,unit_price:70,date:'2026-11-25'}],history:[],
  note:'مريض ارتفاع ضغط، القياس 160/100. تم عمل رسم قلب وصرف أملوديبين.'},
 ex4:{member_id:'MBR-91',provider_id:'PRV-05',sex:'M',age:31,service_date:'2026-07-20',diagnoses:['O80','E11.99'],preauth_no:'',emergency:false,
  lines:[{code:'S-SUR-ND',qty:1,unit_price:9100,date:'2026-07-20'},{code:'S-LAB-CBC',qty:4,unit_price:150,date:'2026-07-20'},{code:'S-LAB-XX1',qty:1,unit_price:350,date:'2026-07-20'}],history:[],
  note:'ولادة طبيعية بدون مضاعفات. صورة دم.'}
};
const blank = () => ({member_id:'',provider_id:'',sex:'',age:'',service_date:'2026-11-28',diagnoses:[],lines:[{code:'',qty:1,unit_price:'',date:''}],preauth_no:'',emergency:false,note:'',history:[]});
function vCheck(){
  if(!ST.form) ST.form = blank();
  return `<div class="twocol"><div class="card f" id="fm"></div><div id="cr"></div></div>`;
}
function drawForm(){
  const F = ST.form, m = ST.meta;
  $('#fm').innerHTML = `<div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:center"><h2 style="margin:0">${t('formT')}</h2>
   <select id="ex" style="width:auto;min-width:150px" aria-label="${t('examples')}"><option value="">${t('examples')}…</option>${Object.keys(EXAMPLES).map(k=>`<option value="${k}">${t(k)}</option>`).join('')}</select></div>
   <div class="tabs" style="margin-top:12px"><button class="${ST.ftab!=='json'?'on':''}" data-ft="form">${t('fForm')}</button><button class="${ST.ftab==='json'?'on':''}" data-ft="json">${t('fJson')}</button></div>
   ${ST.ftab==='json' ? `<p style="color:var(--muted);font-size:13px">${t('pasteHint')}</p><textarea class="json" id="jt" spellcheck="false" aria-label="JSON">${esc(ST.jsonText ?? JSON.stringify(cleanForm(),null,2))}</textarea>
   <div class="row-actions"><label class="btn sec sm" for="up" style="cursor:pointer">${t('uploadFile')}</label><input id="up" type="file" accept=".json,.csv,application/json,text/csv" hidden><button class="btn sm sec" id="lf">${t('loadForm')}</button><button class="btn sm" id="rj">${t('runJson')}</button></div>` : `
   <div class="r2"><div><label for="fmid">${t('fMember')}</label><input id="fmid" value="${esc(F.member_id)}" placeholder="MBR-123456" dir="ltr"></div>
   <div><label for="fpr">${t('fProv')}</label><select id="fpr"><option value="">${t('select')}</option>${m.providers.map(p=>`<option value="${p.id}" ${F.provider_id===p.id?'selected':''}>${L(p)}</option>`).join('')}</select></div></div>
   <div class="r3"><div><label for="fsx">${t('fSex')}</label><select id="fsx"><option value="">${t('select')}</option><option value="M" ${F.sex==='M'?'selected':''}>${t('male')}</option><option value="F" ${F.sex==='F'?'selected':''}>${t('female')}</option></select></div>
   <div><label for="fag">${t('fAge')}</label><input id="fag" type="number" inputmode="numeric" min="0" max="110" value="${esc(F.age)}"></div>
   <div><label for="fdt">${t('fDate')}</label><input id="fdt" type="date" value="${esc(F.service_date)}"></div></div>
   <div class="r2"><div><label for="fpa">${t('fPA')}</label><input id="fpa" value="${esc(F.preauth_no)}" placeholder="PA-123456" dir="ltr"></div>
   <div style="display:flex;align-items:end"><label style="display:flex;gap:8px;align-items:center;margin:0 0 10px"><input type="checkbox" id="fem" ${F.emergency?'checked':''} style="width:20px;min-height:20px"> ${t('fEmerg')}</label></div></div>
   <label for="fdx">${t('fDx')}</label><input id="fdx" list="dxl" placeholder="${t('fDxPh')}" autocomplete="off" dir="auto"><datalist id="dxl">${m.icd.map(d=>`<option value="${d.code}">${esc(L(d))}</option>`).join('')}</datalist>
   <div class="dxs" id="dxc">${F.diagnoses.map((x,i)=>`<span class="chip" tabindex="0" role="button" data-rdx="${i}" title="${t('remove')}">${esc(x)} ${dxName(x)?'· '+esc(dxName(x)):''} ✕</span>`).join('')}</div>
   <label>${t('fLines')}</label><datalist id="sl">${m.services.map(s=>`<option value="${s.code}">${esc(L(s))} — ${s.price}</option>`).join('')}</datalist>
   ${F.lines.map((l,i)=>`<div class="lrow"><input class="svc" list="sl" data-l="${i}" data-k="code" value="${esc(l.code)}" placeholder="S-LAB-CBC" dir="ltr" aria-label="${t('code')}"><input type="number" min="0" data-l="${i}" data-k="qty" value="${esc(l.qty)}" aria-label="${t('qty')}"><input type="number" min="0" data-l="${i}" data-k="unit_price" value="${esc(l.unit_price)}" placeholder="${t('unit')}" aria-label="${t('unit')}"><span style="font-size:12px;color:var(--muted)">${svcOf(l.code)?esc(L(svcOf(l.code))):''}</span><button class="btn sm sec" data-rl="${i}" aria-label="${t('remove')}">✕</button></div>`).join('')}
   <div class="row-actions"><button class="btn sm sec" id="al">＋ ${t('addLine')}</button></div>
   <label for="fnt">${t('fNote')}</label><textarea id="fnt" rows="4" dir="auto">${esc(F.note)}</textarea>
   <div class="row-actions"><button class="btn sm sec" id="rn">${t('readNote')}</button></div><div id="sg"></div>
   <div class="row-actions" style="margin-top:20px"><button class="btn" id="rp" style="flex:1">${ic('check','style="width:18px;height:18px"')} ${t('run')}</button></div>`}`;
  bindForm();
}
function cleanForm(){const F=ST.form;return {member_id:F.member_id,provider_id:F.provider_id,sex:F.sex,age:F.age===''||F.age==null?null:+F.age,service_date:F.service_date,diagnoses:F.diagnoses,lines:F.lines.filter(l=>l.code).map(l=>({code:l.code,qty:+l.qty||0,unit_price:+l.unit_price||0,date:l.date||F.service_date})),preauth_no:F.preauth_no,emergency:F.emergency,note:F.note,history:F.history||[],claim_id:F.claim_id||''}}
function readInputs(){
  const F = ST.form, g = id => $('#'+id); if(!g('fmid')) return;
  F.member_id=g('fmid').value.trim();F.provider_id=g('fpr').value;F.sex=g('fsx').value;F.age=g('fag').value;F.service_date=g('fdt').value;F.preauth_no=g('fpa').value.trim();F.emergency=g('fem').checked;F.note=g('fnt').value;
  $$('[data-l]',$('#fm')).forEach(i=>{if(i.dataset.k) F.lines[+i.dataset.l][i.dataset.k]=i.value});
}
function bindForm(){
  const F = ST.form;
  $$('[data-ft]').forEach(b=>b.onclick=()=>{readInputs();if(b.dataset.ft==='json')ST.jsonText=JSON.stringify(cleanForm(),null,2);ST.ftab=b.dataset.ft;drawForm()});
  $('#ex').onchange = e => { if(!e.target.value) return; const x=EXAMPLES[e.target.value]; ST.form={...blank(),...JSON.parse(JSON.stringify(x))}; ST.jsonText=null; ST.ftab='form'; drawForm(); runCheck(); };
  if(ST.ftab==='json'){
    $('#lf').onclick=()=>{try{loadClaim(JSON.parse($('#jt').value));ST.ftab='form';drawForm()}catch(e){toast(t('err'))}};
    $('#rj').onclick=()=>runUpload($('#jt').value);
    $('#up').onchange=async e=>{const f=e.target.files[0];if(!f)return;const txt=await f.text();ST.jsonText=txt;$('#jt').value=txt;runUpload(txt)};
    return;
  }
  const addDx = v => { v=v.trim().toUpperCase().split(/\s|·/)[0]; if(v && !F.diagnoses.includes(v)){F.diagnoses.push(v)} };
  $('#fdx').onchange = e => { readInputs(); addDx(e.target.value); drawForm(); $('#fdx').focus(); };
  $('#fdx').onkeydown = e => { if(e.key==='Enter'){e.preventDefault();readInputs();addDx(e.target.value);drawForm();$('#fdx').focus()} };
  $$('[data-rdx]').forEach(c=>{const f=()=>{readInputs();F.diagnoses.splice(+c.dataset.rdx,1);drawForm()};c.onclick=f;c.onkeydown=e=>{if(e.key==='Enter')f()}});
  $$('.lrow input').forEach(i=>i.onchange=()=>{readInputs();const l=F.lines[+i.dataset.l];if(i.dataset.k==='code'){l.code=l.code.toUpperCase();const s=svcOf(l.code);if(s&&!l.unit_price)l.unit_price=s.price}drawForm()});
  $$('[data-rl]').forEach(b=>b.onclick=()=>{readInputs();F.lines.splice(+b.dataset.rl,1);if(!F.lines.length)F.lines.push({code:'',qty:1,unit_price:'',date:''});drawForm()});
  $('#al').onclick=()=>{readInputs();F.lines.push({code:'',qty:1,unit_price:'',date:''});drawForm()};
  $('#rn').onclick=async()=>{readInputs();if(!F.note.trim())return;const r=await api('/api/note',{text:F.note});logA('a_note',F.claim_id||'',`${r.diagnoses.length} dx, ${r.services.length} services`);
    const coded=new Set(F.diagnoses);const sg=r.diagnoses.filter(d=>!d.negated&&!coded.has(d.code));
    $('#sg').innerHTML=`<div class="fixbox" style="background:var(--info-bg)"><b>${t('suggest')}</b><div class="nr">${sg.map(d=>`<span class="chip sev-info" style="cursor:pointer" tabindex="0" role="button" data-sg="${d.code}">＋ ${esc(d.code)} · ${esc(L(d.name))}</span>`).join('')||'—'}</div><small>${t('noteMissedWarn')}</small></div>`;
    $$('[data-sg]').forEach(c=>{const f=()=>{F.diagnoses.push(c.dataset.sg);drawForm()};c.onclick=f;c.onkeydown=e=>{if(e.key==='Enter')f()}})};
  $('#rp').onclick=()=>{readInputs();runCheck()};
}
function loadClaim(o){ST.form={...blank(),...o,age:o.age??'',lines:(o.lines&&o.lines.length?o.lines:blank().lines).map(l=>({code:l.code||'',qty:l.qty??1,unit_price:l.unit_price??'',date:l.date||''})),diagnoses:o.diagnoses||[],history:o.history||[],note:o.note||''}}
function parseCSV(txt){
  const rows=[];let cur=[],f='',q=false;
  for(let i=0;i<txt.length;i++){const c=txt[i];if(q){if(c==='"'){if(txt[i+1]==='"'){f+='"';i++}else q=false}else f+=c}else if(c==='"')q=true;else if(c===','){cur.push(f);f=''}else if(c==='\n'||c==='\r'){if(c==='\r'&&txt[i+1]==='\n')i++;cur.push(f);f='';if(cur.some(x=>x!==''))rows.push(cur);cur=[]}else f+=c}
  if(f!==''||cur.length){cur.push(f);rows.push(cur)}
  const h=rows.shift().map(x=>x.trim().toLowerCase()), by={};
  rows.forEach(r=>{const o={};h.forEach((k,i)=>o[k]=(r[i]||'').trim());const id=o.claim_id||'CLM-UP-1';
    const c=by[id]||(by[id]={claim_id:id,member_id:o.member_id,provider_id:o.provider_id,service_date:o.service_date,sex:o.sex,age:o.age===''?null:+o.age,diagnoses:(o.diagnoses||'').split(';').map(x=>x.trim()).filter(Boolean),lines:[],note:o.note||'',history:[]});
    if(o.code)c.lines.push({code:o.code,qty:+o.qty||1,unit_price:+o.unit_price||0,date:o.date||o.service_date})});
  return Object.values(by);
}
async function runUpload(txt){
  let list; try{ list = txt.trim().startsWith('{') ? [JSON.parse(txt)] : txt.trim().startsWith('[') ? JSON.parse(txt) : parseCSV(txt) }catch(e){toast(t('err'));return}
  list = list.slice(0,30);
  if(list.length===1){loadClaim(list[0]);ST.ftab='form';drawForm();runCheck();return}
  const outs=[];for(const c of list){const r=await api('/api/check',{claim:c});outs.push([c,r]);logA('a_check',c.claim_id||'',`index ${r.risk.index}`)}
  $('#cr').innerHTML=`<div class="card"><h2>${t('batchT')} <small>${outs.length}</small></h2><table class="rt"><thead><tr><th>${t('cId')}</th><th>${t('cRisk')}</th><th>${t('atRiskAmt')}</th><th></th></tr></thead><tbody>${outs.map(([c,r],i)=>`<tr><td data-l="${t('cId')}">${esc(c.claim_id||'#'+(i+1))}</td><td data-l="${t('cRisk')}">${riskbar(r.risk.index,r.risk.band)}</td><td data-l="${t('atRiskAmt')}">${money(r.risk.at_risk)}</td><td class="full"><button class="btn sm sec" data-ob="${i}">${t('openIt')}</button></td></tr>`).join('')}</tbody></table></div>`;
  $$('[data-ob]').forEach(b=>b.onclick=()=>{loadClaim(outs[+b.dataset.ob][0]);ST.ftab='form';drawForm();runCheck()});
}
async function runCheck(){
  const claim = cleanForm();
  const cr = $('#cr'); cr.innerHTML = `<div class="card"><div class="empty">…</div></div>`;
  try{
    const res = await api('/api/check',{claim});
    ST.result = {orig:res, cur:res}; logA('a_check',res.claim.claim_id||'',`index ${res.risk.index}, ${res.risk.flag_count} flags`); ST.tab='flags'; drawResult();
    if(matchMedia('(max-width:1000px)').matches) cr.scrollIntoView({behavior:'smooth',block:'start'});
  }catch(e){ cr.innerHTML=`<div class="card"><div class="empty">${t('err')}<br><small>${esc(e.message)}</small></div></div>` }
}
function drawResult(){
  const d = ST.result, cr = $('#cr'); if(!d) { cr.innerHTML=`<div class="card"><div class="empty"><div class="big">🛡️</div><b>${t('resultsEmpty')}</b><br>${t('resultsEmptySub')}</div></div>`; return; }
  const changed = d.cur!==d.orig;
  const whatif = changed ? `<div class="whatif"><span>⚡</span><div style="flex:1"><b>${t('whatIf')}</b><div>${t('whatIfT',{a:d.orig.risk.index,b:d.cur.risk.index})}</div></div><button class="btn sm sec" id="rst">${t('reset')}</button></div>`:'';
  cr.innerHTML = resultHTML(d.cur,{canFix:true,whatif});
  if($('#rst',cr)) $('#rst',cr).onclick=()=>{d.cur=d.orig;loadClaim(d.orig.claim);drawForm();drawResult()};
  bindResult(cr, ()=>d.cur, async (op,f)=>{const out=await api('/api/fix',{claim:d.cur.claim,op});d.cur={...out.after};logA('a_fix','',`${f.rule}: ${L(f.title)} (${out.before.index}→${out.after.risk.index})`);loadClaim(out.claim);drawForm();drawResult()}, drawResult);
}

/* ---------- audit ---------- */
function vAudit(){
  return `<div class="card"><div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center"><div><h2 style="margin:0">${t('auditT')}</h2><div style="color:var(--muted);font-size:13.5px">${t('auditSub')}</div></div>
   <div class="row-actions" style="margin:0"><button class="btn sm sec" id="exb">${t('exportCsv')}</button><button class="btn sm sec" id="clb">${t('clear')}</button></div></div>
   <div style="margin-top:12px">${ST.audit.length?`<table class="rt"><thead><tr><th>${t('cTime')}</th><th>${t('cId')}</th><th>${t('cAction')}</th><th>${t('cDetail')}</th><th>${t('cBy')}</th></tr></thead><tbody>${ST.audit.map(a=>`<tr><td data-l="${t('cTime')}" class="mono">${new Date(a.ts).toLocaleString('en-GB')}</td><td data-l="${t('cId')}">${esc(a.claim||'—')}</td><td data-l="${t('cAction')}">${t(a.action)}</td><td data-l="${t('cDetail')}">${esc(a.detail)}</td><td data-l="${t('cBy')}">${a.by==='engine'?t('engine'):t('reviewer')}</td></tr>`).join('')}</tbody></table>`:`<div class="empty"><div class="big">🕘</div>${t('histEmpty')}</div>`}</div></div>`;
}
function bindAudit(){
  $('#exb').onclick=()=>{const rows=[['time','claim','action','detail','by'],...ST.audit.map(a=>[a.ts,a.claim,a.action,a.detail,a.by])];const csv=rows.map(r=>r.map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(',')).join('\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='qabool-audit.csv';a.click()};
  $('#clb').onclick=()=>{ST.audit=[];localStorage.qb_audit='[]';route()};
}

/* ---------- method ---------- */
function vMethod(){
  return `<div class="card"><h2>${t('methodT')}</h2><p style="margin-top:-6px;color:var(--muted)">${t('methodP')}</p>
   <div class="steps"><div class="st"><b>${t('s1')}</b><p>${t('s1p')}</p></div><div class="st"><b>${t('s2')}</b><p>${t('s2p')}</p></div><div class="st"><b>${t('s3')}</b><p>${t('s3p')}</p></div></div></div>
   <div class="grid g2b mt"><div class="card"><h2>${t('rulesT')}</h2><div class="trace">${ST.meta.rules.map(r=>`<div class="tr"><span class="id">${r.id}</span><span>${esc(L(r))}</span><span class="chip">${esc(reasonName(r.reason))}</span></div>`).join('')}</div></div>
   <div><div class="card"><h2>${t('honestT')}</h2><ul style="padding-inline-start:20px;margin:0">${t('honest').map(x=>`<li style="margin:8px 0">${x}</li>`).join('')}</ul></div>
   <div class="card mt"><h2>${t('liveT')}</h2><ul style="padding-inline-start:20px;margin:0">${t('live').map(x=>`<li style="margin:8px 0">${x}</li>`).join('')}</ul></div></div></div>`;
}

/* ---------- router ---------- */
const TITLES = {overview:'overview',queue:'queue',check:'check',audit:'audit',method:'method',claim:'queue'};
async function route(){
  const h = location.hash.replace(/^#\/?/,'') || 'overview'; const [pathq, qs] = h.split('?'); const [k, arg] = pathq.split('/');
  const view = TITLES[k] ? k : 'overview'; ST.view = view; setActive(TITLES[view]);
  $('#ttl').textContent = t(TITLES[view]);
  const m = $('#main');
  try{
    if(!ST.meta){ m.innerHTML = `<div class="loading">${t('slow')}</div>`; const [meta, cl] = await Promise.all([api('/api/meta'), api('/api/claims')]); ST.meta = meta; ST.claims = cl.claims; ST.stats = cl.stats; chrome(); $('#ttl').textContent=t(TITLES[view]); setActive(TITLES[view]); }
    if(view==='overview'){ m.innerHTML = vOverview(); }
    else if(k==='claim'){ ST.tab='flags'; m.innerHTML=`<div class="loading">…</div>`; await vClaim(arg); }
    else if(view==='queue'){ if(qs){const p=new URLSearchParams(qs);if(p.get('reason'))ST.f.reason=p.get('reason')} m.innerHTML = vQueue(); bindQueue(); }
    else if(view==='check'){ m.innerHTML = vCheck(); drawForm(); drawResult(); }
    else if(view==='audit'){ m.innerHTML = vAudit(); bindAudit(); }
    else if(view==='method'){ m.innerHTML = vMethod(); }
    $$('#main [data-go]').forEach(e=>{e.onclick=()=>location.hash='#/claim/'+e.dataset.go;e.onkeydown=ev=>{if(ev.key==='Enter')e.click()}});
  }catch(e){ m.innerHTML = `<div class="empty">${t('err')}<br><small>${esc(e.message)}</small></div>`; }
  window.scrollTo(0,0);
}
addEventListener('hashchange', route);
document.documentElement.dir = I18N[ST.lang].dir; document.documentElement.dataset.theme = ST.theme;
chrome(); route();
})();
