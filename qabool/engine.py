"""Explainable claim pre-check engine.

Every rule is plain Python. Each flag carries the rule id, the evidence it used, an explanation
in English and Arabic, and a suggested fix. The risk index is a transparent combination of the
flag weights. It is a rule-based index, not a probability of denial and not a measured accuracy.
"""
import copy
import hashlib
import json
import re
from datetime import date

from . import data
from .data import ICD_MAP, SVC_MAP, REASONS

RULESET_VERSION = "demo-rules-2026.12"

SEV_WEIGHT = {"critical": 0.8, "high": 0.5, "medium": 0.25, "low": 0.08, "info": 0.0}
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}

RULES = [
    ("R01", "incomplete", "Required claim fields are present", "الحقول الأساسية للمطالبة موجودة"),
    ("R02", "coding", "Diagnosis codes are valid ICD-10 codes", "أكواد التشخيص صحيحة (ICD-10)"),
    ("R03", "coding", "Service codes exist in the catalogue", "أكواد الخدمات موجودة في الكتالوج"),
    ("R04", "necessity", "Each service is supported by a diagnosis on the claim", "كل خدمة مدعومة بتشخيص في المطالبة"),
    ("R05", "duplicate", "No duplicated or over-quantity lines", "لا توجد بنود مكررة أو كميات زائدة"),
    ("R06", "duplicate", "No overlapping services on the same day", "لا توجد خدمات متداخلة في نفس اليوم"),
    ("R07", "frequency", "Frequency limits against member history", "حدود التكرار مقابل سجل المشترك"),
    ("R08", "price", "Unit price within tariff tolerance", "سعر الوحدة ضمن حدود التعريفة"),
    ("R09", "preauth", "Pre-authorisation present where required", "التصريح المسبق موجود عند اللزوم"),
    ("R10", "eligibility", "Age and sex fit the diagnosis and service", "السن والنوع مناسبان للتشخيص والخدمة"),
    ("R11", "timely", "Dates are logical and filed on time", "التواريخ منطقية والتقديم في الميعاد"),
    ("R12", "exclusion", "Service is not an excluded benefit", "الخدمة ليست من المستثنيات"),
    ("R13", "necessity", "Diagnosis is specific enough for costly services", "التشخيص محدد كفاية للخدمات الغالية"),
    ("R14", "documentation", "Clinical note supports the billed items", "الملاحظة الطبية تدعم البنود المطالب بها"),
]
RULE_MAP = {r[0]: r for r in RULES}


def _d(s):
    try:
        return date.fromisoformat(str(s)[:10])
    except Exception:
        return None


def _money(x):
    return f"{x:,.0f}"


def line_total(l):
    return float(l.get("qty", 1) or 0) * float(l.get("unit_price", 0) or 0)


def dx_name(code, lang):
    d = ICD_MAP.get(code)
    return d[lang] if d else code


def svc_name(code, lang="en"):
    s = SVC_MAP.get(code)
    return s[lang] if s else code


def normalise_claim(c):
    c = copy.deepcopy(c or {})
    c["diagnoses"] = [str(x).strip().upper() for x in (c.get("diagnoses") or []) if str(x).strip()]
    lines = []
    for l in c.get("lines") or []:
        try:
            lines.append({
                "code": str(l.get("code", "")).strip().upper(),
                "qty": max(0, float(l.get("qty", 1) or 0)),
                "unit_price": max(0.0, float(l.get("unit_price", 0) or 0)),
                "date": (l.get("date") or c.get("service_date") or "")[:10],
                "preauth_no": (l.get("preauth_no") or "").strip().upper(),
            })
        except (TypeError, ValueError):
            continue
    c["lines"] = lines[:60]
    return c


def _flag(rule, sev, title_en, title_ar, why_en, why_ar, fix_en, fix_ar, lines=None, evidence=None,
          fix_op=None, amount=0.0):
    return {
        "rule": rule, "reason": RULE_MAP[rule][1], "severity": sev,
        "title": {"en": title_en, "ar": title_ar},
        "why": {"en": why_en, "ar": why_ar},
        "fix": {"en": fix_en, "ar": fix_ar},
        "lines": lines or [], "evidence": evidence or [], "fix_op": fix_op, "amount": round(amount, 2),
    }


def check_claim(raw, note_reading=None):
    c = normalise_claim(raw)
    flags, trace = [], []
    lines, dxs = c["lines"], c["diagnoses"]
    dx_valid = [d for d in dxs if d in ICD_MAP]

    def done(rule, n, checked=None):
        trace.append({"rule": rule, "flags": n, "checked": checked if checked is not None else len(lines)})

    # R01 required fields
    n0 = len(flags)
    missing = []
    for k, label in (("member_id", ("Member ID", "رقم المشترك")), ("provider_id", ("Provider", "مقدم الخدمة")),
                     ("service_date", ("Service date", "تاريخ الخدمة")), ("sex", ("Sex", "النوع")),
                     ("age", ("Age", "السن"))):
        v = c.get(k)
        if v in (None, ""):
            missing.append(label)
    if not dxs:
        missing.append(("Diagnosis", "التشخيص"))
    if not lines:
        missing.append(("Service lines", "بنود الخدمة"))
    if missing:
        flags.append(_flag("R01", "high", "Required fields are missing", "حقول أساسية ناقصة",
                           "Claims with empty required fields are usually returned unprocessed.",
                           "المطالبات التي بها حقول أساسية فارغة غالباً ترجع بدون مراجعة.",
                           "Complete the missing fields from the visit record before sending.",
                           "استكمل الحقول الناقصة من سجل الزيارة قبل الإرسال.",
                           evidence=[{"label": {"en": "Missing", "ar": "ناقص"},
                                      "value": {"en": ", ".join(m[0] for m in missing), "ar": "، ".join(m[1] for m in missing)}}]))
    elif not re.match(data.MEMBER_FORMAT, str(c.get("member_id", ""))):
        flags.append(_flag("R01", "medium", "Member ID format looks wrong", "شكل رقم المشترك غير صحيح",
                           "The member ID must match the plan format (sample format MBR-123456), otherwise eligibility lookup fails.",
                           "رقم المشترك لازم يطابق شكل الخطة (المثال MBR-123456) وإلا يفشل التحقق من الأهلية.",
                           "Check the member ID against the insurance card.", "راجع رقم المشترك على كارت التأمين.",
                           evidence=[{"label": {"en": "Value", "ar": "القيمة"}, "value": {"en": str(c.get("member_id")), "ar": str(c.get("member_id"))}}]))
    done("R01", len(flags) - n0, 1)

    # R02 diagnosis validity
    n0 = len(flags)
    for d in dxs:
        if d not in ICD_MAP:
            fmt_ok = re.match(r"^[A-Z]\d{2}(\.\d{1,4})?$", d)
            flags.append(_flag("R02", "critical" if not fmt_ok else "high",
                               f"Diagnosis code {d} is not valid" if not fmt_ok else f"Diagnosis code {d} is not in the sample code list",
                               f"كود التشخيص {d} غير صحيح" if not fmt_ok else f"كود التشخيص {d} غير موجود في قائمة العينة",
                               "ICD-10 codes have a letter followed by two digits and an optional decimal part. Invalid codes are rejected automatically.",
                               "كود ICD-10 يبدأ بحرف ثم رقمين وجزء عشري اختياري. الأكواد الخاطئة بتترفض أوتوماتيك.",
                               "Replace it with the code that matches the documented diagnosis.",
                               "استبدله بالكود المطابق للتشخيص الموثق.",
                               evidence=[{"label": {"en": "Code", "ar": "الكود"}, "value": {"en": d, "ar": d}}],
                               fix_op={"op": "remove_dx", "code": d, "needs_input": False} if False else None))
    done("R02", len(flags) - n0, len(dxs))

    # R03 service codes
    n0 = len(flags)
    for i, l in enumerate(lines):
        if l["code"] not in SVC_MAP:
            flags.append(_flag("R03", "critical", f"Service code {l['code'] or '(empty)'} is unknown",
                               f"كود الخدمة {l['code'] or '(فارغ)'} غير معروف",
                               "A line whose code is not in the catalogue cannot be priced or matched to a benefit.",
                               "البند الذي كوده مش في الكتالوج مينفعش يتسعر أو يتربط بأي منفعة.",
                               "Correct the service code or remove the line.", "صحح كود الخدمة أو احذف البند.",
                               lines=[i], amount=line_total(l),
                               evidence=[{"label": {"en": "Code", "ar": "الكود"}, "value": {"en": l["code"], "ar": l["code"]}}]))
    done("R03", len(flags) - n0)

    known = [(i, l, SVC_MAP[l["code"]]) for i, l in enumerate(lines) if l["code"] in SVC_MAP]

    # R04 medical necessity
    n0 = len(flags)
    r04_seen = {}
    if dx_valid:
        for i, l, s in known:
            if "*" in s["dx"]:
                continue
            if l["code"] in r04_seen:
                fl = r04_seen[l["code"]]
                fl["lines"].append(i)
                fl["amount"] = round(fl["amount"] + line_total(l), 2)
                continue
            if any(d.startswith(p) for d in dx_valid for p in s["dx"]):
                continue
            support = [f"{p}" for p in s["dx"]][:5]
            sev = "high" if s["price"] >= 1000 else "medium"
            flags.append(r04_seen.setdefault(l["code"], _flag(
                "R04", sev, f"{s['en']} is not supported by the diagnoses on this claim",
                f"{s['ar']} غير مدعومة بالتشخيصات في المطالبة",
                f"In the sample medical-necessity rules, {s['en'].lower()} is paid only with diagnoses from these groups: {', '.join(support)}. None of the claim's diagnoses ({', '.join(dx_valid)}) is in them.",
                f"في قواعد الضرورة الطبية بالعينة، {s['ar']} بتتدفع فقط مع تشخيصات من المجموعات دي: {', '.join(support)}. ولا تشخيص من تشخيصات المطالبة ({', '.join(dx_valid)}) منها.",
                "If the patient really has a supporting condition, document it and code it. Otherwise attach a clinical justification or remove the line. Never add a diagnosis that is not documented.",
                "لو المريض عنده فعلاً حالة تدعم الخدمة، وثّقها واكتب كودها. غير كده أرفق مبرر طبي أو احذف البند. ممنوع إضافة تشخيص غير موثق.",
                lines=[i], amount=line_total(l),
                evidence=[{"label": {"en": "Claim diagnoses", "ar": "تشخيصات المطالبة"}, "value": {"en": ", ".join(dx_valid), "ar": ", ".join(dx_valid)}},
                          {"label": {"en": "Accepted groups", "ar": "المجموعات المقبولة"}, "value": {"en": ", ".join(support), "ar": ", ".join(support)}}])))
    done("R04", len(flags) - n0)

    # R05 duplicates and quantity
    n0 = len(flags)
    seen = {}
    for i, l, s in known:
        key = (l["code"], l["date"])
        if key in seen:
            flags.append(_flag("R05", "high", f"{s['en']} is billed twice on {l['date'] or 'the same day'}",
                               f"{s['ar']} مكررة مرتين في {l['date'] or 'نفس اليوم'}",
                               "The same service billed on separate lines on the same date is treated as a duplicate and the second line is rejected.",
                               "نفس الخدمة على بندين في نفس التاريخ بتتعامل كتكرار والبند التاني بيترفض.",
                               "Remove the duplicate line, or merge into one line with the right quantity.",
                               "احذف البند المكرر أو ادمجهم في بند واحد بالكمية الصحيحة.",
                               lines=[seen[key], i], amount=line_total(l),
                               evidence=[{"label": {"en": "Lines", "ar": "البنود"}, "value": {"en": f"#{seen[key]+1} and #{i+1}", "ar": f"#{seen[key]+1} و #{i+1}"}}],
                               fix_op={"op": "remove_line", "line": i}))
        else:
            seen[key] = i
        if l["qty"] > s["maxqty"]:
            flags.append(_flag("R05", "medium", f"Quantity {l['qty']:g} of {s['en']} is above the usual maximum of {s['maxqty']}",
                               f"الكمية {l['qty']:g} من {s['ar']} أعلى من الحد المعتاد {s['maxqty']}",
                               "Quantities above the per-visit maximum are cut back by the insurer.",
                               "الكميات الأعلى من الحد الأقصى للزيارة بيتم تخفيضها من شركة التأمين.",
                               f"Set the quantity to {s['maxqty']} unless extra units are documented.",
                               f"خلّي الكمية {s['maxqty']} إلا لو الوحدات الزيادة موثقة.",
                               lines=[i], amount=(l["qty"] - s["maxqty"]) * l["unit_price"],
                               evidence=[{"label": {"en": "Billed / max", "ar": "المطالب / الأقصى"}, "value": {"en": f"{l['qty']:g} / {s['maxqty']}", "ar": f"{l['qty']:g} / {s['maxqty']}"}}],
                               fix_op={"op": "set_qty", "line": i, "qty": s["maxqty"]}))
    done("R05", len(flags) - n0)

    # R06 overlaps
    n0 = len(flags)
    for a, b, en, ar in data.OVERLAPS:
        ia = [i for i, l, s in known if l["code"] == a]
        ib = [i for i, l, s in known if l["code"] == b]
        for x in ia:
            for y in ib:
                if lines[x]["date"] == lines[y]["date"]:
                    cheaper = x if line_total(lines[x]) <= line_total(lines[y]) else y
                    flags.append(_flag("R06", "medium", en, ar,
                                       "These two services normally cover the same clinical question, so insurers pay one and reject the other unless the note explains why both were needed.",
                                       "الخدمتين دول عادة بيجاوبوا نفس السؤال الطبي، فشركات التأمين بتدفع واحدة وترفض التانية إلا لو الملاحظة بتوضح ليه الاتنين لازمين.",
                                       "Keep the one that was clinically needed or explain both in the note.",
                                       "سيب الخدمة اللي كانت لازمة طبياً أو وضّح الاتنين في الملاحظة.",
                                       lines=[x, y], amount=line_total(lines[cheaper]),
                                       evidence=[{"label": {"en": "Lines", "ar": "البنود"}, "value": {"en": f"#{x+1} and #{y+1}", "ar": f"#{x+1} و #{y+1}"}}],
                                       fix_op={"op": "remove_line", "line": cheaper}))
    done("R06", len(flags) - n0)

    # R07 frequency vs history
    n0 = len(flags)
    hist = c.get("history") or []
    for i, l, s in known:
        if not s["freq"]:
            continue
        mx, days = s["freq"]
        ld = _d(l["date"])
        if not ld:
            continue
        prior = [h for h in hist if h.get("code") == l["code"] and _d(h.get("date")) and 0 <= (ld - _d(h["date"])).days < days]
        # lines in this claim within the window count too
        count = len(prior) + (1 if True else 0)
        if count > mx:
            last = max(prior, key=lambda h: h["date"])["date"]
            flags.append(_flag("R07", "high" if s["price"] >= 500 else "medium",
                               f"{s['en']} exceeds the limit of {mx} per {days} days",
                               f"{s['ar']} تجاوزت حد {mx} كل {days} يوم",
                               f"The member already had this service {len(prior)} time(s) in the last {days} days (most recent {last}). The sample plan allows {mx}.",
                               f"المشترك أخد الخدمة دي {len(prior)} مرة خلال آخر {days} يوم (آخر مرة {last}). خطة العينة بتسمح بـ {mx}.",
                               "Check the member's history. If the repeat is clinically needed, attach the doctor's justification.",
                               "راجع سجل المشترك. لو التكرار لازم طبياً أرفق مبرر الطبيب.",
                               lines=[i], amount=line_total(l),
                               evidence=[{"label": {"en": "Earlier dates", "ar": "تواريخ سابقة"}, "value": {"en": ", ".join(sorted(h["date"] for h in prior)), "ar": ", ".join(sorted(h["date"] for h in prior))}}]))
    done("R07", len(flags) - n0)

    # R08 price outliers
    n0 = len(flags)
    for i, l, s in known:
        if l["unit_price"] <= 0:
            continue
        ratio = l["unit_price"] / s["price"]
        if ratio > data.PRICE_TOLERANCE:
            over = (l["unit_price"] - s["price"]) * l["qty"]
            flags.append(_flag("R08", "high" if ratio > data.PRICE_HIGH else "medium",
                               f"{s['en']} is {round((ratio-1)*100)}% above the sample tariff",
                               f"{s['ar']} أعلى من تعريفة العينة بنسبة {round((ratio-1)*100)}%",
                               f"Billed {_money(l['unit_price'])} EGP against a sample tariff of {_money(s['price'])} EGP. Anything over {round((data.PRICE_TOLERANCE-1)*100)}% is cut to the tariff or sent to price review.",
                               f"المطالب {_money(l['unit_price'])} جنيه مقابل تعريفة عينة {_money(s['price'])} جنيه. أي زيادة فوق {round((data.PRICE_TOLERANCE-1)*100)}% بتتخفض للتعريفة أو بتروح مراجعة أسعار.",
                               f"Bill at the contracted price ({_money(s['price'])} EGP) if the higher price was a data-entry error.",
                               f"اطلب بالسعر المتعاقد عليه ({_money(s['price'])} جنيه) لو السعر الأعلى كان خطأ إدخال.",
                               lines=[i], amount=over,
                               evidence=[{"label": {"en": "Billed / tariff", "ar": "المطالب / التعريفة"}, "value": {"en": f"{_money(l['unit_price'])} / {_money(s['price'])} EGP", "ar": f"{_money(l['unit_price'])} / {_money(s['price'])} جنيه"}}],
                               fix_op={"op": "set_price", "line": i, "price": s["price"]}))
    done("R08", len(flags) - n0)

    # R09 pre-authorisation
    n0 = len(flags)
    claim_pa = str(c.get("preauth_no") or "").strip().upper()
    emergency = bool(c.get("emergency"))
    for i, l, s in known:
        if not s["preauth"]:
            continue
        pa = l["preauth_no"] or claim_pa
        if not pa:
            if emergency:
                flags.append(_flag("R09", "info", f"{s['en']} needs pre-authorisation, waived for an emergency",
                                   f"{s['ar']} تحتاج تصريح مسبق، معفاة لأنها حالة طوارئ",
                                   "Emergency care can be notified after the fact, usually within 48 hours.",
                                   "حالات الطوارئ ممكن يتم إخطارها بعد الخدمة، غالباً خلال 48 ساعة.",
                                   "Send the emergency notification with the claim.", "ابعت إخطار الطوارئ مع المطالبة.",
                                   lines=[i]))
            else:
                flags.append(_flag("R09", "critical" if s["price"] >= 5000 else "high",
                                   f"{s['en']} needs pre-authorisation and none is attached",
                                   f"{s['ar']} تحتاج تصريح مسبق ومفيش تصريح مرفق",
                                   "Services on the pre-authorisation list are denied outright without an approval number, whatever the clinical reason.",
                                   "الخدمات المدرجة في قائمة التصريح المسبق بتترفض مباشرة من غير رقم موافقة مهما كان السبب الطبي.",
                                   "Request pre-authorisation and add the approval number (format PA-123456) to the claim.",
                                   "اطلب التصريح المسبق وأضف رقم الموافقة (الشكل PA-123456) للمطالبة.",
                                   lines=[i], amount=line_total(l),
                                   fix_op={"op": "add_preauth", "needs_input": True}))
        elif not re.match(data.PREAUTH_FORMAT, pa):
            flags.append(_flag("R09", "medium", f"Pre-authorisation number {pa} has the wrong format",
                               f"رقم التصريح المسبق {pa} شكله غير صحيح",
                               "Approval numbers follow the format PA-123456. A malformed number cannot be matched to an approval.",
                               "أرقام الموافقة شكلها PA-123456. الرقم الخطأ لا يمكن مطابقته بموافقة.",
                               "Copy the number again from the approval letter.", "انسخ الرقم من خطاب الموافقة مرة تانية.",
                               lines=[i], amount=line_total(l) * 0.5))
    done("R09", len(flags) - n0)

    # R10 age / sex
    n0 = len(flags)
    sex = (c.get("sex") or "").upper()[:1]
    for d in dx_valid:
        r = ICD_MAP[d]["sex"]
        if r and sex and r != sex:
            flags.append(_flag("R10", "high", f"Diagnosis {d} does not fit the patient's sex",
                               f"التشخيص {d} لا يناسب نوع المريض",
                               f"{ICD_MAP[d]['en']} applies to {'female' if r=='F' else 'male'} patients only, but the claim says {'female' if sex=='F' else 'male'}.",
                               f"{ICD_MAP[d]['ar']} بتخص {'الإناث' if r=='F' else 'الذكور'} فقط، لكن المطالبة مسجلة {'أنثى' if sex=='F' else 'ذكر'}.",
                               "Check the patient's sex and the diagnosis code in the record.",
                               "راجع نوع المريض وكود التشخيص في السجل.",
                               evidence=[{"label": {"en": "Patient sex", "ar": "النوع"}, "value": {"en": sex, "ar": sex}}]))
    for i, l, s in known:
        if s["sex"] and sex and s["sex"] != sex:
            flags.append(_flag("R10", "high", f"{s['en']} does not fit the patient's sex",
                               f"{s['ar']} لا تناسب نوع المريض",
                               f"This service is only paid for {'female' if s['sex']=='F' else 'male'} patients.",
                               f"الخدمة دي بتتدفع فقط لـ{'الإناث' if s['sex']=='F' else 'الذكور'}.",
                               "Check the patient record or remove the line.", "راجع بيانات المريض أو احذف البند.",
                               lines=[i], amount=line_total(l)))
    try:
        age = float(c.get("age")) if c.get("age") not in (None, "") else None
    except (TypeError, ValueError):
        age = None
    if age is not None and (age < 0 or age > 110):
        flags.append(_flag("R10", "medium", "Patient age is not plausible", "سن المريض غير منطقي",
                           "An age outside 0 to 110 usually means a typing error.", "سن خارج 0 إلى 110 غالباً خطأ كتابة.",
                           "Correct the age from the ID.", "صحح السن من البطاقة."))
    done("R10", len(flags) - n0, len(dxs) + len(lines))

    # R11 dates
    n0 = len(flags)
    today = _d(c.get("submitted_date") or data.SAMPLE_TODAY)
    sd = _d(c.get("service_date"))
    if c.get("service_date") and not sd:
        flags.append(_flag("R11", "high", "Service date is not a valid date", "تاريخ الخدمة غير صحيح",
                           "The date could not be read (use YYYY-MM-DD).", "مقدرتش أقرأ التاريخ (استخدم YYYY-MM-DD).",
                           "Correct the date.", "صحح التاريخ."))
    for i, l in enumerate(lines):
        ld = _d(l["date"])
        if ld and today and ld > today:
            flags.append(_flag("R11", "high", f"Line #{i+1} is dated in the future", f"البند #{i+1} تاريخه في المستقبل",
                               "A service cannot be billed before it happens.", "مينفعش تتطالب بخدمة قبل ما تحصل.",
                               "Correct the service date.", "صحح تاريخ الخدمة.", lines=[i], amount=line_total(l)))
        elif ld and today and (today - ld).days > data.TIMELY_FILING_DAYS:
            flags.append(_flag("R11", "high", f"Line #{i+1} is {(today-ld).days} days old, past the {data.TIMELY_FILING_DAYS}-day filing limit",
                               f"البند #{i+1} عمره {(today-ld).days} يوم، أكتر من حد التقديم {data.TIMELY_FILING_DAYS} يوم",
                               "Claims submitted after the filing window are denied for late submission in most plans.",
                               "المطالبات المقدمة بعد فترة التقديم بتترفض لتأخر التقديم في أغلب الخطط.",
                               "Attach proof of earlier submission or the reason for the delay.",
                               "أرفق إثبات تقديم سابق أو سبب التأخير.", lines=[i], amount=line_total(l)))
    adm, dis = _d(c.get("admission_date")), _d(c.get("discharge_date"))
    if adm and dis and dis < adm:
        flags.append(_flag("R11", "high", "Discharge is before admission", "الخروج قبل الدخول",
                           "The stay dates are inverted.", "تواريخ الإقامة معكوسة.", "Correct the stay dates.", "صحح تواريخ الإقامة."))
    done("R11", len(flags) - n0)

    # R12 exclusions
    n0 = len(flags)
    for i, l, s in known:
        if any(d.startswith("Z41") for d in dx_valid) or l["code"] == "S-SUR-RHI":
            if l["code"] == "S-SUR-RHI" or s["cat"] == "surgery":
                flags.append(_flag("R12", "critical", f"{s['en']} is a cosmetic service and is excluded",
                                   f"{s['ar']} خدمة تجميلية ومستثناة",
                                   "Cosmetic surgery is excluded from the sample benefit schedule, so the claim would be denied in full.",
                                   "الجراحة التجميلية مستثناة من جدول المنافع في العينة، فالمطالبة هترفض بالكامل.",
                                   "Bill the member directly, or document a functional (non-cosmetic) indication if one exists.",
                                   "حاسب المشترك مباشرة، أو وثّق سبب وظيفي (غير تجميلي) لو موجود.",
                                   lines=[i], amount=line_total(l)))
    done("R12", len(flags) - n0)

    # R13 specificity
    n0 = len(flags)
    vague = [d for d in dx_valid if d == "R69"]
    sym_only = dx_valid and all(d.startswith("R") or d.startswith("Z") for d in dx_valid)
    costly = [(i, l, s) for i, l, s in known if s["price"] >= 1000 and s["cat"] in ("imaging", "procedure", "surgery", "cardiac", "drug")]
    if (vague or sym_only) and costly:
        i, l, s = max(costly, key=lambda t: line_total(t[1]))
        flags.append(_flag("R13", "medium", "Only symptom or unspecified diagnoses back a costly service",
                           "تشخيصات أعراض أو غير محددة فقط خلف خدمة غالية",
                           f"The claim lists only symptom-level codes ({', '.join(dx_valid)}), while {s['en'].lower()} costs {_money(l['unit_price'])} EGP. Reviewers expect a specific diagnosis for costly services.",
                           f"المطالبة فيها أكواد أعراض فقط ({', '.join(dx_valid)})، والخدمة {s['ar']} بـ {_money(l['unit_price'])} جنيه. المراجعين بيتوقعوا تشخيص محدد للخدمات الغالية.",
                           "Code the most specific diagnosis the doctor documented.",
                           "اكتب أدق تشخيص وثقه الدكتور.",
                           lines=[i], amount=line_total(l) * 0.5))
    done("R13", len(flags) - n0, len(dxs))

    # R14 clinical note
    n0 = len(flags)
    if note_reading is not None:
        nr = note_reading
        found_services = {s["code"] for s in nr["services"] if not s["negated"]}
        found_dx = {d["code"] for d in nr["diagnoses"] if not d["negated"]}
        for i, l, s in known:
            if s["cat"] in ("consult",):
                continue
            if l["code"] not in found_services:
                flags.append(_flag("R14", "medium" if s["price"] >= 1000 else "low",
                                   f"{s['en']} is billed but not mentioned in the clinical note",
                                   f"{s['ar']} مطالب بيها لكن مش مذكورة في الملاحظة الطبية",
                                   "Reviewers look for the order or result of each costly service in the note. A billed item with no trace in the note is often denied for lack of documentation.",
                                   "المراجعين بيدوروا على أمر أو نتيجة كل خدمة غالية في الملاحظة. البند المطالب بيه ومفيش له أثر في الملاحظة غالباً بيترفض لنقص التوثيق.",
                                   "Ask the provider to add the order or result to the note, or remove the line if it was not performed.",
                                   "اطلب من مقدم الخدمة يضيف الأمر أو النتيجة للملاحظة، أو احذف البند لو متعملش.",
                                   lines=[i], amount=line_total(l) * (1.0 if s["price"] >= 1000 else 0.5)))
        for d in dx_valid:
            if found_dx and d not in found_dx and not d.startswith("Z"):
                flags.append(_flag("R14", "low", f"Diagnosis {d} is not mentioned in the clinical note",
                                   f"التشخيص {d} مش مذكور في الملاحظة الطبية",
                                   "A coded diagnosis that the note never mentions weakens the claim if it is audited.",
                                   "تشخيص مكتوب كوده والملاحظة مش بتذكره بيضعف المطالبة لو اتراجعت.",
                                   "Confirm the diagnosis with the doctor and update the note or the code.",
                                   "اتأكد من التشخيص مع الدكتور وحدّث الملاحظة أو الكود.",
                                   evidence=[{"label": {"en": "Note suggests", "ar": "الملاحظة تقترح"}, "value": {"en": ", ".join(sorted(found_dx)), "ar": ", ".join(sorted(found_dx))}}]))
    done("R14", len(flags) - n0, 1 if note_reading is not None else 0)

    merged, seen_t = [], {}
    for f in flags:
        if f["rule"] in ("R07", "R08", "R09", "R14") and f["lines"]:
            key = (f["rule"], f["title"]["en"])
            if key in seen_t:
                m = seen_t[key]
                m["lines"] = sorted(set(m["lines"]) | set(f["lines"]))
                m["amount"] = round(m["amount"] + f["amount"], 2)
                if m["fix_op"] and m["fix_op"].get("op") != "add_preauth":
                    m["fix_op"] = None
                continue
            seen_t[key] = f
        merged.append(f)
    flags = merged
    flags.sort(key=lambda f: (SEV_ORDER[f["severity"]], -f["amount"]))
    total = sum(line_total(l) for l in lines)
    flagged_lines = {}
    for f in flags:
        if f["severity"] == "info":
            continue
        for li in f["lines"]:
            flagged_lines[li] = max(flagged_lines.get(li, 0), 1 - (1 - SEV_WEIGHT[f["severity"]]) * (1 - flagged_lines.get(li, 0)))
    p = 1.0
    for f in flags:
        p *= 1 - SEV_WEIGHT[f["severity"]]
    index = round((1 - p) * 100)
    at_risk = 0.0
    for li in flagged_lines:
        if li < len(lines):
            at_risk += line_total(lines[li])
    if any(not f["lines"] and f["severity"] in ("high", "critical") for f in flags):
        at_risk = total
    band = "low" if index < 20 else "medium" if index < 45 else "high" if index < 75 else "critical"
    for i, l in enumerate(lines):
        l["flagged"] = i in flagged_lines
    reasons = {}
    for f in flags:
        if f["severity"] != "info":
            reasons[f["reason"]] = reasons.get(f["reason"], 0) + 1
    h = hashlib.sha256(json.dumps(c, sort_keys=True, default=str).encode()).hexdigest()[:12]
    return {
        "claim": c, "flags": flags, "trace": [dict(t, **{"title": {"en": RULE_MAP[t["rule"]][2], "ar": RULE_MAP[t["rule"]][3]}}) for t in trace],
        "risk": {"index": index, "band": band, "total": round(total, 2), "at_risk": round(min(at_risk, total), 2),
                 "flag_count": sum(1 for f in flags if f["severity"] != "info"),
                 "line_risk": {str(k): round(v * 100) for k, v in flagged_lines.items()}},
        "reasons": reasons, "ruleset": RULESET_VERSION, "input_hash": h,
        "note": note_reading,
    }


def apply_fix(claim, op):
    c = normalise_claim(claim)
    k = op.get("op")
    lines = c["lines"]
    if k == "remove_line" and 0 <= op.get("line", -1) < len(lines):
        lines.pop(op["line"])
    elif k == "set_qty" and 0 <= op.get("line", -1) < len(lines):
        lines[op["line"]]["qty"] = op["qty"]
    elif k == "set_price" and 0 <= op.get("line", -1) < len(lines):
        lines[op["line"]]["unit_price"] = op["price"]
    elif k == "add_preauth":
        c["preauth_no"] = str(op.get("value", "")).strip().upper()
    return c


def auto_fix_all(claim, reading=None, limit=12):
    """Apply every one-click fix (not the ones that need user input) until no more apply."""
    c = normalise_claim(claim)
    for _ in range(limit):
        r = check_claim(c, reading)
        ops = [f["fix_op"] for f in r["flags"] if f["fix_op"] and not f["fix_op"].get("needs_input")]
        if not ops:
            return c
        # apply one per pass, highest line index first so indexes stay valid
        ops.sort(key=lambda o: -o.get("line", 0))
        c = apply_fix(c, ops[0])
    return c
