"""Clinical note reader: finds diagnoses and services in Arabic or English free text.

It is a transparent phrase lexicon with Arabic normalisation and simple negation, not a
language model. It only finds what is in its lexicon (see data.NOTE_DX / NOTE_SERVICES).
"""
import re
from .data import NOTE_DX, NOTE_SERVICES, ICD_MAP, SVC_MAP

_TASHKEEL = re.compile(r"[\u064B-\u065F\u0670\u0640]")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
NEG = {"لا", "لايوجد", "بدون", "نفي", "ينفي", "عدم", "مفيش", "no", "denies", "without", "negative", "not", "nil", "no"}
NEG_PHRASE = ["لا يوجد", "لا توجد", "ليس لديه", "ليس عنده", "ليس لديها"]


def norm(text):
    t = (text or "").lower().translate(_DIGITS)
    t = _TASHKEEL.sub("", t)
    t = re.sub("[إأآٱ]", "ا", t)
    t = t.replace("ى", "ي").replace("ة", "ه").replace("ئ", "ي").replace("ؤ", "و").replace("ء", "")
    t = re.sub(r"[،؛؟,;:!\?\.\(\)\[\]\"'/\\]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


_WORD = re.compile(r"[^\s،؛؟,;:!?.()\[\]\"'/\\]+")


def _words(text):
    """Original words, their normalised form, and whether a sentence or clause break follows."""
    out = []
    ms = list(_WORD.finditer(text))
    for k, m in enumerate(ms):
        gap = text[m.end(): ms[k + 1].start()] if k + 1 < len(ms) else text[m.end():]
        out.append((m.group(), norm(m.group()), bool(re.search(r"[.;\n،؛]", gap))))
    return out


def _compile(table):
    out = []
    for code, phrases in table:
        for p in phrases:
            toks = norm(p).split(" ")
            out.append((code, toks, p))
    out.sort(key=lambda x: -len(x[1]))   # longest phrase first
    return out


_DX = _compile(NOTE_DX)
_SV = _compile(NOTE_SERVICES)


def _starts(tok, ptok):
    # Arabic definite article and one-letter prefixes (و، ب، ل) are tolerated
    if tok == ptok:
        return True
    for pre in ("ال", "وال", "بال", "لل", "و", "ب", "ل"):
        if tok.startswith(pre) and tok[len(pre):] == ptok:
            return True
    return False


def _scan(tokens, table, used, breaks):
    found = {}
    for code, ptoks, raw in table:
        n = len(ptoks)
        for i in range(len(tokens) - n + 1):
            if any(j in used for j in range(i, i + n)):
                continue
            if all(_starts(tokens[i + k], ptoks[k]) for k in range(n)):
                if code in found:
                    continue
                lo = i
                while lo > max(0, i - 3) and not breaks[lo - 1]:
                    lo -= 1
                window = tokens[lo:i]
                negated = any(w in NEG for w in window) or ("لا" in window)
                for j in range(i, i + n):
                    used.add(j)
                found[code] = {"code": code, "phrase": " ".join(tokens[i:i + n]), "raw": raw, "start": i, "end": i + n, "negated": negated}
    return list(found.values())


def read_note(text):
    text = (text or "")[:4000]
    ws = [w for w in _words(text) if w[1]]
    words = [w[0] for w in ws]
    tokens = [w[1] for w in ws]
    breaks = [w[2] for w in ws]
    used_s = set()
    services = _scan(tokens, _SV, used_s, breaks)
    used_d = set(used_s)
    dxs = _scan(tokens, _DX, used_d, breaks)
    # "كسر" style words that also name a service lead to double hits; drop dx hits that overlap a service phrase
    for s in services:
        s["name"] = {"en": SVC_MAP[s["code"]]["en"], "ar": SVC_MAP[s["code"]]["ar"]}
    for d in dxs:
        d["name"] = {"en": ICD_MAP[d["code"]]["en"], "ar": ICD_MAP[d["code"]]["ar"]}
    # a more specific dx wins over the generic one it contains (e.g. M54.5 vs R10.4 are separate; R51 vs G43.9)
    codes = {d["code"] for d in dxs if not d["negated"]}
    if "G43.9" in codes:
        dxs = [d for d in dxs if d["code"] != "R51"]
    if "R07.4" in codes and "R06.0" in codes:
        pass
    spans = [dict(kind="dx", **{k: d[k] for k in ("code", "start", "end", "negated")}) for d in dxs] + \
            [dict(kind="svc", **{k: s[k] for k in ("code", "start", "end", "negated")}) for s in services]
    return {"words": words, "breaks": breaks, "diagnoses": dxs, "services": services, "spans": spans,
            "lang": "ar" if re.search(r"[\u0600-\u06FF]", text) else "en", "chars": len(text)}
