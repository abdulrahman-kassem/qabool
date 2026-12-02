# Qabool | قبول

Find likely insurance claim rejection reasons **before** the claim is sent. Arabic and English, with an explainable rule engine: every flag shows the rule, the evidence, why it gets rejected, and how to fix it.

> **Everything in this demo is synthetic sample data.** Claims, members, providers, the code list, the service catalogue, the tariff and the rules are made up for the demo. They are not any insurer's real rules or prices. No accuracy figure is claimed. Nothing is connected to any insurer, provider or hospital system, and nothing you type is stored on the server.

![Overview](docs/overview-ar.png)

## What it does

- **14 explainable rules**: required fields, ICD-10 validity, service code validity, medical necessity (service vs diagnosis), duplicate and over-quantity lines, overlapping services on one day, frequency limits against member history, price vs a sample tariff, pre-authorisation (with emergency waiver), age and sex fit, dates and timely filing, excluded services, diagnosis specificity for costly services, and note-vs-billing.
- **Denial-risk index (0 to 100)**: a transparent combination of rule weights (noisy-OR). It is a ranking aid, not a probability of denial.
- **Why denied / how to fix**: each flag carries a plain-language reason and a fix. One-click fixes (remove a duplicate, correct a quantity or price, add an approval number) re-run the check and show the before and after.
- **Clinical note reader (Arabic and English)**: lexicon-based phrase finder with Arabic normalisation and simple negation. It highlights diagnoses and services in the note, flags billed items the note never mentions, and suggests diagnosis codes for the doctor to confirm. It is not a language model and only knows its lexicon.
- **Review queue** with filters, triage status and assignment, **dashboard** with top rejection reasons and amount at risk, **audit trail** (checks, fixes and reviewer actions, kept in the browser), and a **live check** page: form, or paste or upload JSON or CSV (batches up to 30 claims).
- Arabic RTL and English LTR, light and dark, desktop and mobile.

![Claim, English](docs/claim-en.png)

## Run it

```bash
pip install -r requirements.txt
uvicorn qabool.api:app --port 8000
# open http://localhost:8000
```

Docker: `docker build -t qabool . && docker run -p 8000:8000 qabool`

Tests: `pip install pytest httpx && python -m pytest -q`

## API

| Endpoint | |
|---|---|
| `GET /api/claims`, `GET /api/claims/{id}` | sample claims, stats, full result with trace |
| `POST /api/check` | check one claim (`{"claim": {...}}`) |
| `POST /api/fix` | apply one fix to a copy and re-check |
| `POST /api/note` | read a clinical note |
| `GET /api/meta` | code lists, rules, providers |

## Layout

`qabool/engine.py` rules and scoring, `qabool/notes.py` note reader, `qabool/data.py` sample reference data, `qabool/synth.py` deterministic synthetic claims, `qabool/api.py` FastAPI app, `qabool/static/` single-page UI (vanilla JS, no build step).

## What a real pilot would need

The insurer's own benefit schedule, tariff and pre-authorisation list; past claims with real outcomes to tune and measure the rules; a secure claims feed with the right agreements and privacy controls.

## Author

AI engineer.
