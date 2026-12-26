"""BuktiDulu core: deterministic claim-vs-source verification (offline).

Verdicts: supported | contradicted | insufficient (abstain).
A numeric claim is only supported when the same number appears in a
source sentence whose context words overlap the claim. This catches
the classic trap where a total prize pool number is quoted as the
first-place prize.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "untuk", "adalah", "ini", "itu",
    "dengan", "pada", "atau", "akan", "tidak", "ada", "juga", "dalam",
    "sebesar", "senilai", "the", "a", "an", "of", "to", "is",
    "rp", "usd", "usdc", "usdt", "dolar", "dollar",
}

NUMBER_RE = re.compile(r"\$?\s?\d(?:[\d.,]*\d)?\s?%?")

# Words that change what a number refers to. A citation sentence must
# agree on these (juara satu vs juara dua, kritis vs medium, pool vs juara).
DISTINCTIVE_GROUPS = [
    {"satu", "dua", "tiga", "empat", "lima", "pertama", "kedua", "ketiga",
     "keempat", "kelima"},
    {"kritis", "tinggi", "medium", "rendah"},
    {"pool", "total"},
]
WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z\-]{2,}")


def normalize_number(raw: str) -> float | None:
    s = raw.replace("$", "").replace("%", "").strip()
    if not s:
        return None
    # Indonesian format: 5.000 = 5000 ; 1,5 = 1.5 ; 1.000,50 = 1000.50
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        parts = s.split(",")
        s = s.replace(",", ".") if len(parts[-1]) != 3 else s.replace(",", "")
    elif "." in s:
        parts = s.split(".")
        if all(len(p) == 3 for p in parts[1:]):
            s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def extract_numbers(text: str) -> list[tuple[str, float]]:
    out = []
    for m in NUMBER_RE.finditer(text):
        val = normalize_number(m.group())
        if val is not None:
            out.append((m.group().strip(), val))
    return out


def content_words(text: str) -> set[str]:
    return {w.lower() for w in WORD_RE.findall(text)} - STOPWORDS


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?;])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]


@dataclass
class Citation:
    claim_number: str
    source_index: int
    sentence: str
    overlap: float


@dataclass
class Verdict:
    verdict: str  # supported | contradicted | insufficient
    claim: str
    citations: list[Citation] = field(default_factory=list)
    uncited_numbers: list[str] = field(default_factory=list)
    reason: str = ""
    groundedness: float = 0.0

    def to_dict(self) -> dict:
        return {
            "verdict": self.verdict,
            "claim": self.claim,
            "citations": [vars(c) for c in self.citations],
            "uncited_numbers": self.uncited_numbers,
            "reason": self.reason,
            "groundedness": round(self.groundedness, 3),
        }


def verify_claim(claim: str, sources: list[str]) -> Verdict:
    claim_numbers = extract_numbers(claim)
    claim_words = content_words(claim)
    sentences: list[tuple[int, str]] = []
    for i, src in enumerate(sources):
        for sent in split_sentences(src):
            sentences.append((i, sent))

    if not sentences:
        return Verdict("insufficient", claim,
                       uncited_numbers=[n for n, _ in claim_numbers],
                       reason="Tidak ada sumber: wajib abstain, jangan mengarang.")

    citations: list[Citation] = []
    uncited: list[str] = []
    contradicted = False
    best_overlap = 0.0

    for raw, val in claim_numbers:
        best: Citation | None = None
        for idx, sent in sentences:
            sent_numbers = [v for _, v in extract_numbers(sent)]
            overlap_words = claim_words & content_words(sent)
            overlap = len(overlap_words) / max(len(claim_words), 1)
            best_overlap = max(best_overlap, overlap)
            sent_words = content_words(sent)
            distinct_ok = True
            for group in DISTINCTIVE_GROUPS:
                claim_g, sent_g = claim_words & group, sent_words & group
                if claim_g and not (claim_g & sent_g):
                    distinct_ok = False
            if any(abs(v - val) < 1e-9 for v in sent_numbers):
                # Same number: context must also match (pool vs winner trap).
                if distinct_ok and (len(overlap_words) >= 2 or overlap >= 0.34):
                    cand = Citation(raw, idx, sent, round(overlap, 3))
                    if best is None or cand.overlap > best.overlap:
                        best = cand
            elif sent_numbers and overlap >= 0.34 and len(overlap_words) >= 2:
                # Same context, different number -> contradiction.
                contradicted = True
        if best is not None:
            citations.append(best)
        else:
            uncited.append(raw)

    if claim_numbers:
        groundedness = len(citations) / len(claim_numbers)
        if not uncited:
            return Verdict("supported", claim, citations, [],
                           "Semua angka klaim punya sitasi dengan konteks cocok.",
                           groundedness)
        # Number exists in sources but never with matching context:
        # it was quoted for the wrong thing (pool quoted as winner prize).
        all_source_values = [v for _, s in sentences
                             for _, v in extract_numbers(s)]
        misquoted = any(any(abs(v - val) < 1e-9 for v in all_source_values)
                        for raw, val in claim_numbers if raw in uncited)
        if contradicted or misquoted:
            return Verdict("contradicted", claim, citations, uncited,
                           "Sumber menyebut konteks yang sama dengan angka berbeda, "
                           "atau angka dikutip untuk konteks yang salah.",
                           groundedness)
        return Verdict("insufficient", claim, citations, uncited,
                       "Angka klaim tidak ditemukan dengan konteks cocok di sumber: abstain.",
                       groundedness)

    # Non-numeric claim: keyword support check.
    for idx, sent in sentences:
        overlap_words = claim_words & content_words(sent)
        overlap = len(overlap_words) / max(len(claim_words), 1)
        best_overlap = max(best_overlap, overlap)
        if overlap >= 0.5 and len(overlap_words) >= 3:
            return Verdict("supported", claim,
                           [Citation("", idx, sent, round(overlap, 3))], [],
                           "Klaim non-angka didukung kalimat sumber.", overlap)
    return Verdict("insufficient", claim, [], [],
                   "Tidak ada kalimat sumber yang cukup mendukung klaim: abstain.",
                   best_overlap)
