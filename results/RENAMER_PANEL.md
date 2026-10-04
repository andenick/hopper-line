> **Provenance**: distilled from the internal renamer specification and the naming-gates status
> record; absolute paths normalized to `<internal path>`; internal corpus identifiers genericized;
> raw rename ledgers are not shipped with this repository. Sources of record: renamer V2
> specification + `naming_gates/STATUS.md` (2026-05-28). The champion-matrix view of the same
> panel lives in [FROZEN_CHAMPIONS.md](FROZEN_CHAMPIONS.md) §Compose-Tier.

# The Filename Renamer — V2 Multi-Model Consensus Panel (2026-05-26)

The engine's compose tier does more than extraction: it also powers a **filename normalizer**
that converts bulk-library PDFs with unusable names (`652.pdf`,
`nd__anon__INVE-POST-0024__768d62b10f.pdf`) into human-readable
**`[YYYY] Author - Title.<ext>`** form. It is an application built **on** the same local engine
(it consumes title-page VLM reads and text probes — it does not re-extract documents), and it is
the one place where the engine's output is judged by a *consensus of three differently-biased
models* rather than a single champion.

## The panel

| Stage | Tool | Model | Role |
|---|---|---|---|
| 1 | text probe | PyMuPDF (CPU) | Probe text vs vlm vs error; first-page excerpt |
| 2 | title-page read | **GLM-OCR** (the engine's VLM server) | Title-page read for scanned PDFs |
| 3a | lead composer | **Qwen3-32B-Q4_K_M** | Lead `[YYYY] Author - Title` composer (14-iteration production tuning; thinking-off; restart-every-200; ctx-16384) |
| 3b | cross-check composer | **gemma-4-31B-it-Q4_K_M** | Different lineage (Gemma 4), same prompt — provides the agreement signal |
| 3c | tertiary composer | **Qwen3-Coder-30B-A3B-Q4_K_M** | Different architecture (sparse MoE) — third vote |
| 4 | consensus | CPU vote | Majority year vote; token-set author vote; Jaccard title vote. **empirical confidence = 0.30·year_agree + 0.30·author_agree + 0.40·mean_title_jaccard** |
| 5 | apply | atomic rename | On-disk rename + ledger append, user-gated |

Serving discipline: the composers run on a dedicated compose port (8088) distinct from the
engine's main model server (8090) so the two can coexist sequentially on the single GPU — never
concurrently.

## Measured results (n stated)

| Result | Value | n |
|---|---|---|
| Calibration, single-model v1 | 80% production-acceptable | 30 PDFs |
| Calibration, 3-model consensus | 87% production-acceptable | 30 PDFs |
| Calibration, 3-model + GLM-OCR VLM title read | **93% production-acceptable** (28/30) | 30 PDFs |
| Whole-corpus strong consensus (emp_conf ≥ 0.7) | **86%** | 508 books (methods library) |
| Low-confidence queue → production-ready (real title + emp_conf ≥ 0.7) | 20% (48 docs) | 235 docs |

Against simpler baselines (filename parsing / PDF metadata / regex), the multi-model panel
measured **2–3× better** on the same calibration set. The empirical-confidence formula itself is
proxy-validated: a unanimous-agreement subset is essentially always correct, while agreement
correlates with corpus skew below that.

## The naming gates — the fabrication killer in front of the panel (2026-05-28)

Before the LLM panel ever sees a PDF, a set of **CPU-only bibliographic grounding gates** decide
whether a trustworthy name is even possible. They exist to stop the classic failure: an LLM
*inventing* a plausible title/author/year when the page has no recoverable text.

| Gate | What it checks |
|---|---|
| **0 — empty/image-only detector** | Classifies the first page `HAS_TEXT` / `IMAGE_ONLY` / `EMPTY` from text length + raster coverage + **`GlyphlessFont` detection** (catches invisible OCR-overlay text layers). `IMAGE_ONLY`/`EMPTY` without a valid identifier → ABSTAIN. The fabrication killer. |
| **1 — identifiers** | Crossref DOI, arXiv (new + old formats), ISBN-10/13 with **check-digit validation** (invalid check digits dropped; ISBN-10→13 canonicalisation). A validated identifier is an ACCEPT fast-path. |
| **2 — token grounding** | Diacritic/case-folded check that the author surname (fuzzy ≥88) **and** ≥1 distinctive title token (≥4 chars, non-stopword, fuzzy ≥90) actually appear on the page. |
| **3 — generic-title stoplist** | Rejects "Macroeconomics", "Introduction", "Contents", "Abstract", too-short, all-digit titles. |
| **4 — year harvester** | One regex over filename **and** page text (`[YYYY] (YYYY) _YYYY_ -YYYY ,YYYY ^YYYY c.YYYY ©YYYY` + bare years), plausibility-filtered 1600–2026, no slicing years out of longer numbers; filename∩page overlap preferred. |
| **policy** | Three buckets: **ACCEPT / REVIEW / ABSTAIN**, with structured reasons for audit. |

**Validation**: 36/36 tests pass in **both** backend configurations — the full one (rapidfuzz +
isbnlib) and a deliberately degraded stdlib one (difflib + hand-rolled check digits) — including
an end-to-end run on a real born-digital PDF. The gates probe for optional backends at import and
degrade gracefully. No GPU, no model server, no network required.

## Why this ships as part of the method's record

The renamer is the smallest complete example of the engine's whole philosophy: **cheap
deterministic gates first** (Gate 0–4), **escalate to models only when grounded** (the VLM title
read), **cross-check with differently-biased models** (three composers), and **attach an
empirical confidence** to every output instead of a bare answer. The same ladder — gate, escalate,
consensus, calibrate — is the Mode-C extraction pattern in
[FROZEN_CHAMPIONS.md](FROZEN_CHAMPIONS.md).
