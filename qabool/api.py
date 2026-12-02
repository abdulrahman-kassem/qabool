import os
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__, data, engine, notes, synth

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="Qabool", version=__version__, description="Explainable claim pre-check demo on synthetic data.")

_hits = defaultdict(deque)
RATE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "120"))


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.url.path.startswith("/api/") and request.method == "POST":
        ip = (request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "?"))
        now, q = time.time(), _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE:
            return JSONResponse({"detail": "Too many requests, wait a minute."}, status_code=429)
        q.append(now)
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp


def _build():
    claims = synth.generate()
    out = []
    for c in claims:
        reading = notes.read_note(c["note"]) if c.get("note") else None
        r = engine.check_claim(c, reading)
        fixed = engine.auto_fix_all(c, reading)
        rf = engine.check_claim(fixed, reading)
        out.append((c, r, rf))
    return out


_STORE = _build()
_BY_ID = {c["claim_id"]: (c, r, rf) for c, r, rf in _STORE}


def _row(c, r, rf):
    top = next((f for f in r["flags"] if f["severity"] != "info"), None)
    return {
        "id": c["claim_id"], "provider_id": c["provider_id"], "member_id": c["member_id"], "date": c["service_date"],
        "dx": c["diagnoses"][:2], "lines": len(c["lines"]), "total": r["risk"]["total"], "at_risk": r["risk"]["at_risk"],
        "index": r["risk"]["index"], "band": r["risk"]["band"], "flags": r["risk"]["flag_count"],
        "reasons": r["reasons"], "top": {"title": top["title"], "severity": top["severity"]} if top else None,
        "fixed_index": rf["risk"]["index"], "fixed_at_risk": rf["risk"]["at_risk"],
        "has_note": bool(c.get("note")),
    }


def _stats(rows):
    n = len(rows)
    flagged = [r for r in rows if r["flags"] > 0]
    reasons = defaultdict(lambda: {"claims": 0, "amount": 0.0})
    for c, r, rf in _STORE:
        for k in r["reasons"]:
            reasons[k]["claims"] += 1
    for c, r, rf in _STORE:
        seen = set()
        for f in r["flags"]:
            if f["severity"] != "info" and f["reason"] not in seen:
                seen.add(f["reason"])
                reasons[f["reason"]]["amount"] += f["amount"]
    prov = defaultdict(lambda: {"claims": 0, "flagged": 0, "at_risk": 0.0, "total": 0.0})
    for r in rows:
        p = prov[r["provider_id"]]
        p["claims"] += 1; p["flagged"] += 1 if r["flags"] else 0; p["at_risk"] += r["at_risk"]; p["total"] += r["total"]
    bands = defaultdict(int)
    for r in rows:
        bands[r["band"]] += 1
    return {
        "claims": n, "flagged": len(flagged), "total": round(sum(r["total"] for r in rows)),
        "at_risk": round(sum(r["at_risk"] for r in rows)), "fixed_at_risk": round(sum(r["fixed_at_risk"] for r in rows)),
        "avg_index": round(sum(r["index"] for r in rows) / n) if n else 0,
        "bands": {k: bands.get(k, 0) for k in ("low", "medium", "high", "critical")},
        "reasons": sorted(({"key": k, "claims": v["claims"], "amount": round(v["amount"]),
                            "en": data.REASONS[k][0], "ar": data.REASONS[k][1]} for k, v in reasons.items()),
                          key=lambda x: -x["claims"]),
        "providers": sorted(({"id": k, "en": data.PROVIDERS[k][0], "ar": data.PROVIDERS[k][1], **{a: (round(b) if isinstance(b, float) else b) for a, b in v.items()}}
                             for k, v in prov.items() if k in data.PROVIDERS), key=lambda x: -x["at_risk"]),
    }


_ROWS = [_row(c, r, rf) for c, r, rf in _STORE]
_STATS = _stats(_ROWS)


class LineIn(BaseModel):
    code: str = Field("", max_length=24)
    qty: float = Field(1, ge=0, le=999)
    unit_price: float = Field(0, ge=0, le=10_000_000)
    date: str = Field("", max_length=10)
    preauth_no: str = Field("", max_length=16)


class ClaimIn(BaseModel):
    claim_id: str = Field("", max_length=40)
    member_id: str = Field("", max_length=24)
    provider_id: str = Field("", max_length=24)
    service_date: str = Field("", max_length=10)
    submitted_date: str = Field("", max_length=10)
    admission_date: str = Field("", max_length=10)
    discharge_date: str = Field("", max_length=10)
    sex: str = Field("", max_length=1)
    age: float | None = None
    diagnoses: list[str] = Field(default_factory=list, max_length=12)
    lines: list[LineIn] = Field(default_factory=list, max_length=60)
    history: list[dict] = Field(default_factory=list, max_length=60)
    preauth_no: str = Field("", max_length=16)
    emergency: bool = False
    note: str = Field("", max_length=4000)


class CheckIn(BaseModel):
    claim: ClaimIn


class FixIn(BaseModel):
    claim: ClaimIn
    op: dict


class NoteIn(BaseModel):
    text: str = Field("", max_length=4000)


def _check(claim: ClaimIn):
    d = claim.model_dump()
    reading = notes.read_note(d["note"]) if d.get("note") else None
    return engine.check_claim(d, reading), reading


@app.get("/api/health")
def health():
    return {"status": "ok", "version": __version__, "ruleset": engine.RULESET_VERSION, "data": "synthetic"}


@app.get("/api/meta")
def meta():
    return {
        "version": __version__, "ruleset": engine.RULESET_VERSION, "today": data.SAMPLE_TODAY,
        "icd": [{"code": c, "en": e, "ar": a} for c, e, a, _ in data.ICD],
        "services": [{"code": s["code"], "en": s["en"], "ar": s["ar"], "cat": s["cat"], "price": s["price"], "preauth": s["preauth"]} for s in data.SVC_MAP.values()],
        "providers": [{"id": k, "en": v[0], "ar": v[1]} for k, v in data.PROVIDERS.items()],
        "reasons": {k: {"en": v[0], "ar": v[1]} for k, v in data.REASONS.items()},
        "rules": [{"id": r[0], "reason": r[1], "en": r[2], "ar": r[3]} for r in engine.RULES],
        "limits": {"timely_filing_days": data.TIMELY_FILING_DAYS, "price_tolerance": data.PRICE_TOLERANCE},
    }


@app.get("/api/claims")
def claims():
    return {"claims": _ROWS, "stats": _STATS}


@app.get("/api/claims/{cid}")
def claim(cid: str):
    if cid not in _BY_ID:
        raise HTTPException(404, "Claim not found")
    c, r, rf = _BY_ID[cid]
    out = dict(r)
    out["claim"] = {**r["claim"], "note": c.get("note", "")}
    out["after_fixes"] = {"risk": rf["risk"], "claim": rf["claim"]}
    return out


@app.post("/api/check")
def check(body: CheckIn):
    r, _ = _check(body.claim)
    r["claim"]["note"] = body.claim.note
    return r


@app.post("/api/fix")
def fix(body: FixIn):
    before, _ = _check(body.claim)
    fixed = engine.apply_fix(body.claim.model_dump(), body.op)
    fixed["note"] = body.claim.note
    reading = notes.read_note(body.claim.note) if body.claim.note else None
    after = engine.check_claim(fixed, reading)
    after["claim"]["note"] = body.claim.note
    return {"before": before["risk"], "after": after, "claim": after["claim"]}


@app.post("/api/note")
def note(body: NoteIn):
    r = notes.read_note(body.text)
    return r


@app.get("/api/export/{cid}")
def export(cid: str):
    if cid not in _BY_ID:
        raise HTTPException(404, "Claim not found")
    return _BY_ID[cid][0]


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


app.mount("/static", StaticFiles(directory=STATIC), name="static")
