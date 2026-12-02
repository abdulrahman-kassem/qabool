"""Deterministic generator of SYNTHETIC claims for the demo. No real patient or provider data."""
import random
from datetime import date, timedelta

from . import data
from .data import SVC_MAP

# (dx list, service codes, provider ids, sex restriction, age range, arabic note, english note, emergency)
TEMPLATES = [
    (["I10"], ["S-CON-SP", "S-CAR-ECG", "S-LAB-CRE", "S-DRG-AML"], ["PRV-02", "PRV-04", "PRV-08"], None, (45, 78),
     "مريض عنده ارتفاع ضغط، القياس 160/100. تم عمل رسم قلب وتحليل كرياتينين. تم صرف أملوديبين.",
     "Patient with hypertension, BP 160/100. ECG and creatinine done. Amlodipine prescribed."),
    (["E11.9"], ["S-CON-SP", "S-LAB-A1C", "S-LAB-LIP", "S-DRG-MET"], ["PRV-02", "PRV-06", "PRV-08"], None, (40, 75),
     "مريض سكر نوع تاني، متابعة. تحليل سكر تراكمي وتحليل دهون. استمر على ميتفورمين.",
     "Type 2 diabetes follow-up. HbA1c and lipid profile ordered. Continue metformin."),
    (["J45.9"], ["S-CON-GP", "S-NEB", "S-DRG-SAL"], ["PRV-02", "PRV-08"], None, (6, 50),
     "طفل عنده ربو وكحة وضيق تنفس. جلسة بخار وصرف فنتولين.",
     "Asthma with cough and wheeze. Nebulisation session and salbutamol."),
    (["J18.9", "R50.9"], ["S-CON-SP", "S-LAB-CBC", "S-LAB-CRP", "S-RAD-XCH", "S-DRG-CTX"], ["PRV-01", "PRV-06"], None, (5, 80),
     "حمى وكحة، التهاب رئوي. صورة دم وCRP وأشعة على الصدر وحقن سيفترياكسون.",
     "Fever and cough, pneumonia. CBC, CRP, chest X-ray and ceftriaxone."),
    (["R07.4", "I20.9"], ["S-CON-SP", "S-CAR-ECG", "S-LAB-TRP", "S-CAR-ECO"], ["PRV-04", "PRV-01"], None, (45, 80),
     "مريض بيشتكي من ألم في الصدر وضيق تنفس، اشتباه ذبحة صدرية. تم عمل رسم قلب وتحليل تروبونين وإيكو.",
     "Chest pain and shortness of breath, suspected angina. ECG, troponin and echo done."),
    (["K35.8"], ["S-CON-SP", "S-LAB-CBC", "S-RAD-USA", "S-SUR-APP"], ["PRV-01", "PRV-06"], None, (12, 45),
     "ألم في البطن ناحية اليمين، التهاب زايدة دودية. صورة دم وسونار على البطن وعملية استئصال الزايدة.",
     "Right lower abdominal pain, appendicitis. CBC, abdominal ultrasound and appendicectomy."),
    (["K80.2"], ["S-CON-SP", "S-RAD-USA", "S-LAB-LFT", "S-SUR-CHO"], ["PRV-01", "PRV-06"], None, (30, 65),
     "حصوات في المرارة وألم في البطن. سونار على البطن ووظائف كبد وعملية استئصال المرارة بالمنظار.",
     "Gallstones with abdominal pain. Abdominal ultrasound, liver enzymes and cholecystectomy."),
    (["M54.5"], ["S-CON-SP", "S-PHY", "S-LAB-VTD"], ["PRV-03", "PRV-08"], None, (25, 60),
     "ألم أسفل الظهر من أسبوعين بدون تنميل. علاج طبيعي وتحليل فيتامين د.",
     "Low back pain for two weeks, no numbness. Physiotherapy and vitamin D."),
    (["M17.9"], ["S-CON-SP", "S-RAD-XKN", "S-PHY"], ["PRV-08", "PRV-06"], None, (50, 80),
     "خشونة في الركبة وألم عند المشي. أشعة على الركبة وجلسات علاج طبيعي.",
     "Knee osteoarthritis with pain on walking. Knee X-ray and physiotherapy."),
    (["M23.2"], ["S-CON-SP", "S-RAD-MKN", "S-SUR-ART"], ["PRV-01", "PRV-06"], None, (20, 55),
     "تمزق قديم في الغضروف الهلالي. رنين على الركبة وعملية منظار ركبة.",
     "Old meniscus tear. Knee MRI and arthroscopy."),
    (["H25.9"], ["S-CON-SP", "S-SUR-CAT"], ["PRV-07"], None, (55, 82),
     "مياه بيضاء في العين اليمنى. عملية مياه بيضاء مع عدسة.",
     "Cataract in the right eye. Cataract surgery with lens implant."),
    (["Z34.9"], ["S-CON-SP", "S-RAD-USP", "S-LAB-CBC", "S-LAB-URI"], ["PRV-05"], "F", (20, 38),
     "متابعة حمل طبيعي. سونار على الحوض وصورة دم وتحليل بول.",
     "Routine pregnancy follow-up. Pelvic ultrasound, CBC and urinalysis."),
    (["O82"], ["S-SUR-CS", "S-LAB-CBC"], ["PRV-05"], "F", (20, 40),
     "ولادة قيصرية. صورة دم قبل العملية.",
     "Caesarean section. Pre-operative CBC."),
    (["B18.2"], ["S-CON-SP", "S-LAB-HCV", "S-LAB-LFT", "S-DRG-SOF"], ["PRV-06", "PRV-01"], None, (30, 65),
     "فيروس سي مزمن. تحليل PCR ووظائف كبد وبدء علاج سوفوسبوفير.",
     "Chronic hepatitis C. PCR, liver enzymes and sofosbuvir course."),
    (["D50.9"], ["S-CON-GP", "S-LAB-CBC", "S-LAB-VTD"], ["PRV-03", "PRV-02"], None, (15, 60),
     "أنيميا نقص الحديد، تعب وإرهاق. صورة دم وفيتامين د.",
     "Iron deficiency anaemia, fatigue. CBC and vitamin D."),
    (["K29.7", "K21.9"], ["S-CON-SP", "S-END-UGI", "S-DRG-OME"], ["PRV-01", "PRV-06"], None, (25, 70),
     "التهاب معدة وحموضة وارتجاع. منظار معدة وصرف أوميبرازول.",
     "Gastritis with reflux and heartburn. Upper endoscopy and omeprazole."),
    (["N18.9"], ["S-HD", "S-LAB-CRE", "S-LAB-CBC"], ["PRV-01"], None, (45, 78),
     "فشل كلوي مزمن، جلسة غسيل كلوي وتحاليل كرياتينين وصورة دم.",
     "Chronic kidney disease, dialysis session with creatinine and CBC."),
    (["J06.9", "J02.9"], ["S-CON-GP", "S-DRG-AZI"], ["PRV-02", "PRV-08"], None, (5, 60),
     "نزلة برد والتهاب حلق. صرف أزيثروميسين.",
     "Common cold with sore throat. Azithromycin prescribed."),
    (["G43.9"], ["S-CON-SP"], ["PRV-02", "PRV-04"], None, (20, 55),
     "صداع نصفي متكرر. كشف أخصائي.", "Recurrent migraine. Specialist consultation."),
    (["E78.5", "I25.1"], ["S-CON-SP", "S-LAB-LIP", "S-CAR-ECO", "S-DRG-ATO"], ["PRV-04"], None, (50, 78),
     "ارتفاع دهون وتصلب شرايين. تحليل دهون وإيكو وصرف أتورفاستاتين.",
     "Hyperlipidaemia and coronary atherosclerosis. Lipids, echo and atorvastatin."),
]


def _iso(d):
    return d.isoformat()


def generate(n=140, seed=7):
    rnd = random.Random(seed)
    today = date.fromisoformat(data.SAMPLE_TODAY)
    claims = []
    for k in range(n):
        dx, svcs, provs, sexr, ager, note_ar, note_en = rnd.choice(TEMPLATES)
        sex = sexr or rnd.choice(["M", "F"])
        age = rnd.randint(*ager)
        sd = today - timedelta(days=rnd.randint(1, 40))
        lines = []
        for code in svcs:
            s = SVC_MAP[code]
            price = s["price"]
            lines.append({"code": code, "qty": 1, "unit_price": float(price), "date": _iso(sd)})
        claim = {
            "claim_id": f"CLM-S-{k+1:04d}", "member_id": f"MBR-{rnd.randint(100000, 999999)}",
            "provider_id": rnd.choice(provs), "service_date": _iso(sd), "submitted_date": data.SAMPLE_TODAY,
            "sex": sex, "age": age, "diagnoses": list(dx), "lines": lines, "history": [],
            "preauth_no": "", "emergency": False, "note": note_ar if rnd.random() < 0.7 else note_en,
        }
        # surgery / pre-auth services get a valid number most of the time
        if any(SVC_MAP[l["code"]]["preauth"] for l in lines):
            claim["preauth_no"] = f"PA-{rnd.randint(100000, 999999)}"
        if k % 23 == 4 and any(SVC_MAP[l["code"]]["preauth"] for l in lines):
            claim["emergency"] = True
        # defect injection (about 55% of claims carry at least one issue)
        roll = rnd.random()
        defects = []
        if roll < 0.55:
            for _ in range(rnd.choice([1, 1, 1, 2, 3])):
                defects.append(rnd.choice(["price", "dup", "preauth", "mismatch", "freq", "stale", "qty", "badcode",
                                           "field", "note_gap", "sex", "price", "dup", "mismatch", "freq"]))
        for dft in defects:
            L = claim["lines"]
            if dft == "price":
                i = rnd.randrange(len(L)); L[i]["unit_price"] = round(L[i]["unit_price"] * rnd.choice([1.35, 1.5, 1.8, 2.2]), 0)
            elif dft == "dup":
                i = rnd.randrange(len(L)); L.append(dict(L[i]))
            elif dft == "preauth":
                claim["preauth_no"] = ""; claim["emergency"] = False
                if not any(l["code"] in SVC_MAP and SVC_MAP[l["code"]]["preauth"] for l in L):
                    L.append({"code": rnd.choice(["S-RAD-MLS", "S-RAD-CTA", "S-RAD-MBR"]), "qty": 1, "unit_price": 0.0, "date": _iso(sd)})
                    L[-1]["unit_price"] = float(SVC_MAP[L[-1]["code"]]["price"])
            elif dft == "mismatch":
                code = rnd.choice(["S-RAD-CTH", "S-RAD-MBR", "S-RAD-MKN", "S-CAR-STR", "S-LAB-HCV", "S-RAD-MLS"])
                if not any(l["code"] == code for l in L):
                    L.append({"code": code, "qty": 1, "unit_price": float(SVC_MAP[code]["price"]), "date": _iso(sd)})
                    if SVC_MAP[code]["preauth"] and not claim["preauth_no"]:
                        claim["preauth_no"] = f"PA-{rnd.randint(100000, 999999)}"
            elif dft == "freq":
                fl = [l for l in L if l["code"] in SVC_MAP and SVC_MAP[l["code"]]["freq"] and SVC_MAP[l["code"]]["freq"][0] == 1]
                if fl:
                    l = rnd.choice(fl); days = SVC_MAP[l["code"]]["freq"][1]
                    claim["history"].append({"code": l["code"], "date": _iso(sd - timedelta(days=rnd.randint(7, max(8, days // 3))))})
            elif dft == "stale":
                for l in L:
                    l["date"] = _iso(today - timedelta(days=rnd.randint(95, 140)))
                claim["service_date"] = L[0]["date"]
            elif dft == "qty":
                i = rnd.randrange(len(L)); L[i]["qty"] = L[i]["qty"] + rnd.choice([2, 3, 4])
            elif dft == "badcode":
                if rnd.random() < 0.5:
                    claim["diagnoses"].append(rnd.choice(["E11.99", "I1O", "X99.9", "J45"]))
                else:
                    L.append({"code": rnd.choice(["S-LAB-XX1", "S-RAD-999"]), "qty": 1, "unit_price": 350.0, "date": _iso(sd)})
            elif dft == "field":
                claim[rnd.choice(["member_id", "provider_id", "sex"])] = ""
            elif dft == "note_gap":
                claim["lines"].append({"code": rnd.choice(["S-LAB-VTD", "S-RAD-USA", "S-LAB-TSH", "S-CAR-ECO"]), "qty": 1, "unit_price": 0.0, "date": _iso(sd)})
                claim["lines"][-1]["unit_price"] = float(SVC_MAP[claim["lines"][-1]["code"]]["price"])
            elif dft == "sex":
                claim["sex"] = "M" if claim["sex"] == "F" else "F"
        claims.append(claim)
    # a few hand-built showcase claims at the front
    claims[0:3] = showcase()
    return claims


def showcase():
    return [
        {"claim_id": "CLM-S-0001", "member_id": "MBR-482913", "provider_id": "PRV-03", "service_date": "2026-11-24",
         "submitted_date": data.SAMPLE_TODAY, "sex": "M", "age": 41, "diagnoses": ["M54.5"],
         "lines": [{"code": "S-CON-SP", "qty": 1, "unit_price": 450.0, "date": "2026-11-24"},
                   {"code": "S-RAD-MLS", "qty": 1, "unit_price": 5100.0, "date": "2026-11-24"},
                   {"code": "S-RAD-MLS", "qty": 1, "unit_price": 5100.0, "date": "2026-11-24"},
                   {"code": "S-LAB-VTD", "qty": 1, "unit_price": 400.0, "date": "2026-11-24"}],
         "history": [{"code": "S-RAD-MLS", "date": "2026-10-02"}], "preauth_no": "", "emergency": False,
         "note": "مريض بيشتكي من ألم أسفل الظهر من أسبوعين بدون تنميل أو ضعف. تم الكشف وإعطاء مسكن وعلاج طبيعي. لم يتم عمل أشعة."},
        {"claim_id": "CLM-S-0002", "member_id": "MBR-209911", "provider_id": "PRV-01", "service_date": "2026-11-18",
         "submitted_date": data.SAMPLE_TODAY, "sex": "F", "age": 34, "diagnoses": ["K80.2"],
         "lines": [{"code": "S-CON-SP", "qty": 1, "unit_price": 450.0, "date": "2026-11-18"},
                   {"code": "S-RAD-USA", "qty": 1, "unit_price": 450.0, "date": "2026-11-18"},
                   {"code": "S-SUR-CHO", "qty": 1, "unit_price": 14000.0, "date": "2026-11-18"}],
         "history": [], "preauth_no": "PA-440271", "emergency": False,
         "note": "حصوات في المرارة مع ألم متكرر. سونار على البطن أكد وجود حصوات. تم عمل عملية استئصال المرارة بالمنظار."},
        {"claim_id": "CLM-S-0003", "member_id": "MBR-77", "provider_id": "PRV-05", "service_date": "2026-07-30",
         "submitted_date": data.SAMPLE_TODAY, "sex": "M", "age": 29, "diagnoses": ["O80", "E11.99"],
         "lines": [{"code": "S-SUR-ND", "qty": 1, "unit_price": 9400.0, "date": "2026-07-30"},
                   {"code": "S-LAB-CBC", "qty": 4, "unit_price": 150.0, "date": "2026-07-30"}],
         "history": [], "preauth_no": "", "emergency": False,
         "note": "ولادة طبيعية بدون مضاعفات. صورة دم."},
    ]
