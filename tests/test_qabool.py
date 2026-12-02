from fastapi.testclient import TestClient
from qabool import api, engine, notes, data

client = TestClient(api.app)


def base(**kw):
    c = {"member_id": "MBR-123456", "provider_id": "PRV-02", "service_date": "2026-11-25", "sex": "M", "age": 50,
         "diagnoses": ["I10"], "preauth_no": "", "emergency": False, "history": [],
         "lines": [{"code": "S-CON-SP", "qty": 1, "unit_price": 450, "date": "2026-11-25"}]}
    c.update(kw)
    return c


def rules(r, sev_not_info=True):
    return {f["rule"] for f in r["flags"] if f["severity"] != "info"}


def test_clean_claim_has_no_flags():
    r = engine.check_claim(base())
    assert r["flags"] == [] and r["risk"]["index"] == 0 and r["risk"]["band"] == "low"


def test_invalid_icd_and_unknown_service():
    r = engine.check_claim(base(diagnoses=["X9"], lines=[{"code": "S-NOPE", "qty": 1, "unit_price": 10, "date": "2026-11-25"}]))
    assert {"R02", "R03"} <= rules(r)


def test_necessity_mismatch_and_preauth():
    c = base(diagnoses=["M54.5"], lines=[{"code": "S-RAD-MLS", "qty": 1, "unit_price": 3200, "date": "2026-11-25"}])
    r = engine.check_claim(c)
    assert {"R04", "R09"} <= rules(r)
    c["preauth_no"] = "PA-123456"
    assert "R09" not in rules(engine.check_claim(c))


def test_emergency_waives_preauth():
    c = base(diagnoses=["K35.8"], emergency=True, lines=[{"code": "S-SUR-APP", "qty": 1, "unit_price": 9000, "date": "2026-11-25"}])
    r = engine.check_claim(c)
    assert "R09" not in rules(r) and any(f["rule"] == "R09" and f["severity"] == "info" for f in r["flags"])


def test_duplicate_quantity_price():
    ln = {"code": "S-LAB-CBC", "qty": 1, "unit_price": 150, "date": "2026-11-25"}
    r = engine.check_claim(base(diagnoses=["D50.9"], lines=[ln, dict(ln), {"code": "S-LAB-A1C", "qty": 3, "unit_price": 400, "date": "2026-11-25"}]))
    assert {"R05", "R08"} <= rules(r)


def test_frequency_uses_history():
    c = base(diagnoses=["E11.9"], lines=[{"code": "S-LAB-A1C", "qty": 1, "unit_price": 220, "date": "2026-11-25"}],
             history=[{"code": "S-LAB-A1C", "date": "2026-10-20"}])
    assert "R07" in rules(engine.check_claim(c))
    c["history"] = [{"code": "S-LAB-A1C", "date": "2026-05-01"}]
    assert "R07" not in rules(engine.check_claim(c))


def test_sex_mismatch_and_timely_filing():
    c = base(diagnoses=["O80"], service_date="2026-06-01",
             lines=[{"code": "S-SUR-ND", "qty": 1, "unit_price": 6000, "date": "2026-06-01"}])
    assert {"R10", "R11"} <= rules(engine.check_claim(c))


def test_cosmetic_excluded():
    c = base(diagnoses=["Z41.1"], preauth_no="PA-123456", lines=[{"code": "S-SUR-RHI", "qty": 1, "unit_price": 25000, "date": "2026-11-25"}])
    assert "R12" in rules(engine.check_claim(c))


def test_missing_fields():
    r = engine.check_claim({"diagnoses": [], "lines": []})
    assert "R01" in rules(r)


def test_deterministic():
    a, b = engine.check_claim(base()), engine.check_claim(base())
    assert a["input_hash"] == b["input_hash"] and a["risk"] == b["risk"]


def test_fix_lowers_risk():
    ln = {"code": "S-LAB-CBC", "qty": 1, "unit_price": 150, "date": "2026-11-25"}
    c = base(diagnoses=["D50.9"], lines=[ln, dict(ln)])
    r = engine.check_claim(c)
    op = next(f["fix_op"] for f in r["flags"] if f["fix_op"])
    after = engine.check_claim(engine.apply_fix(c, op))
    assert after["risk"]["index"] < r["risk"]["index"] and len(after["claim"]["lines"]) == 1


def test_note_reader_arabic_negation():
    r = notes.read_note("ألم أسفل الظهر بدون تنميل. لا يوجد كسر. تم عمل رسم قلب وسونار على البطن")
    dx = {d["code"]: d["negated"] for d in r["diagnoses"]}
    sv = {s["code"] for s in r["services"]}
    assert dx["M54.5"] is False and dx["S52.5"] is True
    assert {"S-CAR-ECG", "S-RAD-USA"} <= sv


def test_note_reader_english_and_normalisation():
    r = notes.read_note("Patient with Hypertension. ECG done.")
    assert any(d["code"] == "I10" for d in r["diagnoses"]) and any(s["code"] == "S-CAR-ECG" for s in r["services"])
    assert notes.norm("الزائدة الدودية") == notes.norm("الزايدة الدودية")


def test_note_gap_flag():
    note = notes.read_note("ألم في الصدر. تم عمل رسم قلب")
    c = base(diagnoses=["R07.4"], lines=[{"code": "S-CAR-ECG", "qty": 1, "unit_price": 120, "date": "2026-11-25"},
                                         {"code": "S-CAR-ECO", "qty": 1, "unit_price": 900, "date": "2026-11-25"}])
    r = engine.check_claim(c, note)
    assert any(f["rule"] == "R14" and f["lines"] == [1] for f in r["flags"])


def test_api_endpoints():
    assert client.get("/api/health").json()["data"] == "synthetic"
    m = client.get("/api/meta").json()
    assert len(m["rules"]) == 14 and m["icd"] and m["services"]
    cl = client.get("/api/claims").json()
    assert cl["stats"]["claims"] == len(cl["claims"]) >= 100
    d = client.get("/api/claims/CLM-S-0001").json()
    assert d["risk"]["index"] > 0 and d["flags"]
    assert client.get("/api/claims/NOPE").status_code == 404
    r = client.post("/api/check", json={"claim": base()})
    assert r.status_code == 200 and r.json()["risk"]["index"] == 0
    r = client.post("/api/note", json={"text": "سكر وضغط"})
    assert {x["code"] for x in r.json()["diagnoses"]} == {"E11.9", "I10"}


def test_api_fix_and_validation():
    c = base(diagnoses=["D50.9"], lines=[{"code": "S-LAB-CBC", "qty": 5, "unit_price": 150, "date": "2026-11-25"}])
    r = client.post("/api/fix", json={"claim": c, "op": {"op": "set_qty", "line": 0, "qty": 1}}).json()
    assert r["after"]["risk"]["index"] < r["before"]["index"]
    assert client.post("/api/check", json={"claim": {"lines": [{"qty": -1}]}}).status_code == 422


def test_sample_data_is_labelled_and_fixes_never_increase_risk():
    for cid in ("CLM-S-0001", "CLM-S-0002", "CLM-S-0003", "CLM-S-0010"):
        d = client.get(f"/api/claims/{cid}").json()
        assert d["after_fixes"]["risk"]["index"] <= d["risk"]["index"]


def test_index_page_served():
    r = client.get("/")
    assert r.status_code == 200 and "Qabool" in r.text
