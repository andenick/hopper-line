> **Provenance**: distilled from internal methodology records (gold discovery catalog + four axis
> sweep reports, historical-gold results, race-harness README + 8 methodology notes, benchmark
> metrics taxonomy, eval close-out findings, qualitative audit log); absolute paths normalized to
> `<internal path>`; internal document names are kept as bare record pointers; gold images,
> references, and raw run outputs are not shipped with this repository.

# Gold and Harness Methodology — how the evidence was built

The champion verdicts in this repo rest on two things this file documents: **how the gold was
constructed** (Part 1) and **how races are scored and audited** (Part 2). The operational rules
for running a race ship separately in [harness/METHODOLOGY.md](../harness/METHODOLOGY.md).

## The gold rule

The workspace glossary defines it verbatim:

> **gold** — "human- or source-verified ground truth for an axis (never a model's own output; never fabricated)." […]

Three consequences carry this whole methodology. First, a score is only evidence if the reference is
independent of every model being scored — grading against anything a model produced is circular. Second,
the rule bites at acquisition time: candidate sets whose "ground truth" is machine-generated are rejected
outright (one SciCap variant ships model-generated long/short captions; only its human caption field is
usable, so the variant was avoided as gold). Third, it disciplines bespoke construction — when no public
set exists, gold is built by pairing real scans with source-verified references plus mechanical page-truth
checks, never by model output.

## Discovery sweeps

**Method.** Four parallel web-research sweeps (2026-06-04/05; discovery only, no downloads), one per axis:
(1) scanned/degraded tables + degraded historical English; (2) real-scan chart→data + human-written figure
descriptions; (3) handwritten/printed math + layout at scale; (4) Cyrillic + Swedish/Fraktur. A candidate
was graded HIGH (stage-first) **only if all three held**: images are **real scans or photographs**, not
PDF→PNG renders; the set is **open/downloadable under a stated license**; and it **fills a gap** existing
gold does not cover. Clean-render sets already held (PubTabNet, FinTabNet-html, etc.) were explicitly
excluded from the scan-transfer queue. Where an ideal set does not exist publicly, that is recorded as an
honest gap, not papered over.

**Axis 1 — tables + degraded English (TEDS / CER).**
- ICDAR 2019 cTDaR historical track (t0): ~1,000 archival images, printed and handwritten, genuine archive
  scans (skew, bleed, handwriting); XML structure GT, staged via an XML→HTML transform; research-use.
  The only real scanned-archival table set found.
- WTW (Wired Tables in the Wild): 14,581 tables (10,970 train / 3,611 test), photographed+scanned,
  7 distortion classes; license unstated on the repo — verify before redistribution.
- FinTabNet.c (CDLA-Permissive-2.0; subset of 112,887 tables) and PubTables-1M (CDLA-Permissive; ~1M per
  the sweep, 947k per the master catalog — both recorded) are render-derived: kept only as clean
  spanning-cell controls, never scan gold. Honest finding: no public set is simultaneously scanned +
  financial + full-HTML-content + permissively licensed.
- BLN600: 600 excerpts of 19th-century British Library Newspapers, real scans, human gold transcription;
  released research-use ("verify reuse terms" per the sweep). IMPACT (>500k real EU-library scans,
  1500–1945) is deeper but gated by application. Chronicling America/AmericanStories (public domain, up
  to ~20M scans) has machine-OCR bulk GT — only hand-corrected slices count as CER gold.

**Axis 2 — charts/figures (RMS-F1; caption metrics).**
- UB-PMC (ICPR2022/ICDAR2023 CHART-Info): the only corpus of real charts as printed in PubMedCentral
  open-access papers, with underlying-series JSON GT; 726 images on the data-extraction/end-to-end split
  (5,103 across all tasks). Registry records images CC-BY (PMC OA), annotations CC-BY-NC-SA-4.0.
  Staged via a CSV→series-JSON transform.
- SciCap: ~400K figures (27 GB), CC-BY-NC-SA-4.0, author-written human captions, includes Economics and
  Quantitative-Finance arXiv categories; staged as an econ-weighted slice. SciFIBench (2,000 MCQ,
  human-verified) is a secondary caption-matching gate.
- Honest finding: no econ-domain real-scan chart gold exists publicly; UB-PMC is the closest proxy — the
  other common sets (ChartX, PlotQA, ChartQA) are clean-synthetic.

**Axis 3 — math/layout (CDM; mAP / order-BLEU).**
- UniMER-Test HWE split: 6,332 real handwritten offline expressions, LaTeX GT, Apache-2.0 (LaTeX→CDM
  transform); SPE+CPE+SCE splits add 17,425 real printed expressions (6,762+5,921+4,742), Apache-2.0.
- CROHME 2023 offline (3,905 new expressions; CC BY-NC-SA 3.0); MathWriting (230k human + 400k synthetic;
  CC BY-NC-SA 4.0); HME100K (74,502 train / 24,607 test; gated at source — staged from a CC-BY-4.0
  figshare mirror per the registry).
- Layout at scale: DocLayNet 80,863 human-annotated pages, 11 classes, CDLA-Permissive-1.0; PubLayNet
  360k+ pages (CDLA-Permissive); ReadingBank 500k reading-order pairs (Apache-2.0); M6Doc 9,080 pages /
  74 classes (CC BY-NC-ND, gated).

**Axis 4 — Cyrillic/Swedish (CER).**
- Honest headline: no clean, permissively-licensed modern-Russian page-level benchmark exists publicly —
  every strong RU set is pre-reform, handwriting, or word-crops. The recorded fix is construction, not
  download: render openly-licensed modern-RU text-layer PDFs (Bank of Russia / Rosstat / arXiv-RU) and use
  the extracted text layer as GT. That set was staged (n=100).
- nevmenandr/russian-old-orthography-ocr: MIT, 19th-century pre-reform Russian, page-level scans plus
  born-digital splits (248,503 rows / 3.93 GB total; staged slice n=100). The sweep records no separate
  human-verification claim for this set.
- mary-lev/historical-ocr-analysis: 1,029 real-scan pages, 428 books, 28,662 lines, ~933K chars,
  1752–1801 Russian Civil Font; diplomatic GT preserving archaic letters (ѣ/і/ѳ/ѵ), ALTO XML, per-line GT
  and 12-model outputs. License: paper CC-BY-4.0 with repo data license unstated per the sweep
  (eval-only); the registry records it as MIT — both recorded, unresolved.
- Swedish/Fraktur: National Library of Finland "OCR Ground Truth Package for Swedish Fraktur"
  (1771–1915; real-scan page images + ALTO XML, proofread in Swedish — GT matches the scans by
  construction); Riksarkivet swedish_fraktur: 24.5k line-image+text pairs, 1818–1870, Apache-2.0.
  Lesson: an earlier in-house Swedish set paired scans with GT from a different edition (0/28 pages
  matched) — edition matching is now a construction requirement; for the specific interwar tax directory no
  matching-edition gold exists (open gap: needs GT transcribed from the same scanned edition).
- GT4HistOCR: 313,173 line pairs, 15th–19th c, CC-BY-4.0 (the master catalog separately lists its DTA19
  component at 243,942 aligned line-pairs — different scopes, both recorded).

## Bespoke gold

**Historical-English newspapers.** `en_historical_news` stages BLN600 at 600 rows with human GT; races run
on a deterministic 120-row slice (100% human-verified GT). A second source, NCSE v2.0, was staged at 358
rows.

**Historical econ tables — census Statistical Abstract .xls ↔ scanned PDF-page pairing, v1→v2→v3:**
- v1 (n=42): defective — only 8/42 tables were page-true (the .xls holds the full table; the printed page
  shows part). Scores on it (TEDS 0.1928) were gold-artifact-dominated.
- v2 (n=20): page-truth enforced (≥90% page-match) and references made span-aware, built mechanically
  from .xls merge ranges (20/20). TEDS 0.3298; residual bimodality traced to multi-table pages — the
  Abstract stacks 2–3 tables per page, and whole-page renders let a model read one table while the
  reference described another.
- v3 (30 verified / 19 shape-matched): band-crops each table with a render-side tripwire. TEDS 0.6018;
  cell-value recall mean 0.877 / median 0.883; 0 tables below 0.5. The arc 0.19 → 0.33 → 0.60 was
  diagnosed as "gold was the problem"; the sequence page-truth → span-aware refs → band-cropping +
  render-side tripwire is the template for future bespoke archival gold.
- Metric decision recorded alongside: strict TEDS is the wrong headline for archival statistical tables
  (typographic vs logical layout; multi-up page shapes) — cell-content recall is primary, TEDS kept for
  the shape-matched subset.

**Swedish directory strata.** Two GUB-digitisation OCR strata (1912 and 1914 editions, n=200 each) staged
from coordinate-split, ad-filtered page text.

## Staging and registry

Each public source becomes a registered gold stratum through a stager script. Naming pattern:
`stage_<axis-or-source>[_gold][_vN].py` — **26 stagers** total (11 carry the `_gold` suffix; bespoke sets
carry explicit version suffixes; the census econ tables have three, one per construction generation).
Stagers perform the format transforms the sweeps flagged: XML→HTML table structure (cTDaR), CSV→
series-JSON chart data (UB-PMC), LaTeX→CDM (equation sets), .xls merge-ranges → span-aware table
references (census tables).

A central registry — generated from manifest + filesystem truth by a GPU-free build script, never
hand-edited — records every stratum's metric, row count, source, license, and notes. Freeze discipline:
gold images and references are never edited, regenerated, or model-touched, because any edit invalidates
every cached race result; NC / NC-ND / internal-only strata are never redistributed in shipped artifacts.

Registry counts — two records, both kept: the 2026-06-11 results log counted **65 strata / 8,628 rows**
(program start: 25 strata / 3,876 rows); the current generated registry counts **48 strata / 37 axes /
7,294 eval rows**.

## Numbers with n

Staged gold strata (n = eval rows; licenses as recorded in the registry; "—" = not stated in sources):

| Stratum | Source dataset | Metric | n | License |
|---|---|---|---:|---|
| tables_scanned_ctdar | ICDAR 2019 cTDaR t0 (TRACKB1, historical) | TEDS | 92 | CC-BY-4.0 |
| degraded_en | BLN600 (19c newspapers) | CER | 100 | CC-BY-NC-ND-4.0 |
| en_historical_news | BLN600 (per 06-11 log; races on 120-row slice) | CER | 600 (slice 120) | research-use (log) |
| en_historical_news_ncse | NCSE v2.0 (per 06-11 log) | CER | 358 | — |
| tables_historical_econ v1/v2/v3 | census Statistical Abstract (bespoke) | TEDS + recall | 42 / 20 / 30 | public census sources |
| charts_real_v2 | UB-UNITEC-PMC (ICPR2022 CHART-Info test v2.1) | RMS-F1 | 200 | images CC-BY; annot. CC-BY-NC-SA-4.0 |
| ubpmc_charts (+_fast) | UB-PMC (ICPR2022 CHART-Info train v1.0) | RMS-F1 | 110 (+40) | images CC-BY; annot. CC-BY-NC-SA-4.0 |
| scicap_figs | SciCap | BERTScore-F1 | 100 | CC-BY-NC-SA-4.0 |
| figdesc_alttext | HCI Alt-Texts (ASSETS2022) | BERTScore-F1 | 100 | Apache-2.0 |
| figdesc_visual | VisText (ACL2023) | BERTScore-F1 | 100 | GPL-3.0 |
| unimer_hwe | UniMER-Test HWE | CDM | 120 | Apache-2.0 |
| eq_handwritten_hme100k | HME100K test (figshare mirror) | CDM | 100 | CC-BY-4.0 |
| equations_im2latex / _unimer / omnidoc | im2latex-100k / UniMER / OmniDocBench | CDM | 600 / 600 / 60 | — / research / non-commercial |
| doclaynet | DocLayNet v1.1 (test) | layout mAP | 150 | CDLA-Permissive-1.0 |
| reading_order_readingbank | ReadingBank (dev) | order-BLEU | 100 | Apache-2.0 |
| fraktur_sv / sv_newspaper | Riksarkivet swedish_fraktur | CER | 100 / 150 | Apache-2.0 |
| sv_handwritten | Riksarkivet HTR lines | CER | 150 | unspecified (Riksarkivet) |
| sv_taxkal_1912 / _1914 | GUB digitisation OCR | CER | 200 / 200 | GUB digitisation |
| cyrillic_prereform | nevmenandr/russian-old-orthography-ocr | CER | 100 | MIT |
| cyrillic_marylev | mary-lev/historical-ocr-analysis | CER | 100 | MIT (registry) / unstated (sweep) |
| cyrillic_modern_page | born-digital modern-RU construction | CER | 100 | Gov-RU public; arXiv OA |
| arabic_muharaf | Muharaf (Arabic HTR) | CER | 100 | CC-BY-NC-SA-4.0 |
| en_endtoend | getomni-ai/ocr-benchmark | e2e | 150 | MIT |
| **Registry total (current)** | — | — | **7,294 rows / 48 strata / 37 axes** | — |

Notes: the 06-11 log additionally lists staged strata not present in the current registry count
(charts_chartbench 200; charts_chartqa 160; cc_ocr_docparse_en 150; ocrbench_v2_en 150; layout_m6doc
100; en_omnidoc_v17 100; smoke_slice 40) — part of the 65-vs-48 count disagreement, recorded as such.
Candidate (not-yet-staged) dataset sizes appear in the sweep sections above. Regression/CI fixtures
(0 rows) are not eval gold.

---

# Part 2 — Scoring, judging, audit

## Scoring

Definitions: see `METRICS.md`. Properties that matter for trusting numbers:

- **CER/WER** are Unicode- and diacritic-aware: NFC default with an explicit fold
  switch; marks are never silently stripped (the faithful-transcription default).
- **fair-CER** normalizes both sides identically (soft-hyphen de-hyphenation,
  whitespace collapse), reporting case-sensitive and case-folded CER side by side.
- **Reading-order guard.** fair-CER flags a row `reading_order_ambiguous` when
  the prediction/reference length ratio exceeds 1.5, falls below 0.67, or CER
  > 1.0; flagged rows stay in the CSV with a reason but leave the trusted
  aggregate — data not hidden, just not trusted as transcription signal.
- **TEDS/TEDS-S with gold-shape detection.** The report variant detects
  empty-cell (structure-only) gold and picks the fair metric — TEDS-S there,
  full TEDS otherwise. HTML normalization applies to *both* sides, so
  cosmetic-only diffs score 1.0.
- **Format-agnostic parsing.** Table extraction accepts raw HTML, markdown pipe
  tables, and layout-JSON equivalently — the same logical table in all three
  scores TEDS 1.0 against identical gold; no output format is favored.
- **CDM** is render-and-diff (LaTeX → pdflatex → PNG → image diff); an
  unrenderable prediction is a hard fail at 0, never silently skipped. A
  **vendored fallback** scorer set (CER/WER/TEDS/TEDS-S) works outside the eval
  venv; scorer unit tests: 28 passed, 0 failed (n=28).

**Champion selection: per class, never a grand mean.** Champions are set per
content class (text, tables, equations, charts, reading order) from measured
metrics, on the strata whose gold supports them; the routing pass aggregates per
region class into a routing recommendation. A confounded stratum is marked
PROVISIONAL and never cited as champion evidence; a stress stratum is never a
champion's basis. Where crop/coverage artifacts inflate a mean, the median is
reported — never a single mean over heterogeneous page classes.

**Rescore vs live.** A live race writes raw outputs plus scores; parse and
normalization improvements ship as an offline re-scorer that re-applies the improved
pipeline to saved raw outputs with **no re-inference**. Worked example: CER mean
0.1575 (n=18, saved) → 0.1572 (n=18, all rows — parsing was already fine for CER)
→ 0.0701 trusted (n=16; two reading-order rows flagged out); TEDS 0.4001 (n=12) →
0.4064 (full TEDS after parse fixes) → 0.6815 fair (7 of 12 rows were empty-cell
gold). The 0.40 headline was a gold-shape artifact, not a model weakness — and the
one genuine structural failure stayed low and visible.

## LLM-as-judge calibration

The metrics taxonomy includes a SCORE-style LLM judge: a 1–5 rubric per content
type from an API-served frontier model, covering semantic fidelity, layout,
completeness, and hallucination. Its reported calibration is **r = 0.93** against
human judgment (Pearson correlation, judge vs human; **n not stated in these
sources** — cited from the SCORE-style evaluation the taxonomy builds on, not
re-measured in-house), positioned as beating TEDS/GriTS on human correlation and
as the highest-correlation signal in the taxonomy.

What that does **not** license: every shipped champion verdict rests on the
deterministic scorers against verified gold — the judge never set a champion — and
it does not replace the read-audit layer, whose faithfulness floor holds a batch.

## Qualitative audit layer

An append-only audit log; every phase-gate race, pilot-batch sample, and champion
swap gets an entry. Protocol: a reader opens raw output side-by-side with the
reference — always the best and worst rows plus the score distribution — and
scores a 1–5 rubric: Faithfulness · Completeness · Structure · Scholarly
usability · Description sufficiency (figures). **Any Faithfulness ≤ 2 holds the
batch and forces root-cause.** Entries record: date, race identity and n, samples
read, distribution, confound decomposition, rubric scores, actions.

Two audits drove gold fixes:

1. **Historical economic tables (TEDS 0.1928, n=41).** Dominated by gold defects,
   not model failure: references digitized from the full spreadsheet while the
   rendered page shows only a portion (worst row: a 64,415-character reference vs a
   correct 3,454-character read of the visible page); flat-grid references
   penalizing *correct* semantic rowspan/colspan; and genuine truncation from
   output caps (~3.5–7k characters vs references up to 64k; fix queued: max tokens
   24,000, context 32,768). Rubric: Faithfulness 4.5, Completeness 3, Structure 4,
   Usability 4 — the model performing well, the gold the blocker. Actions: stratum
   PROVISIONAL, never champion evidence; v2 gold staged (single-page-complete,
   span-aware). Side catch: two byte-identical outputs on different pages — a
   state/caching smell logged for a same-page-diff correctness gate.
2. **Collapse-cluster and figure-description audits.** The worst "table collapse"
   row was a table-of-contents page with leader dots that the gold labeled a table —
   a labeling boundary case, not extraction failure; truncation was refuted by
   experiment (caps raised, score unchanged at 0.083). The figure-description v2
   schema audited at 4.5/5/5/5/5, honest nulls where the image does not state a
   value; per-item rubric files emitted for image-side audit.

## Close-out findings

- **Attribute residuals before acting on them.** A markdown-formatting hypothesis
  for an end-to-end CER residual was refuted (trusted median 0.2692 → 0.2531,
  n=82; only 24/100 references contained any markdown token). The real residual
  was gold-coverage/reading-order: the model read *more* than the partial gold
  (length ratio 1.3–1.5; 29/100 rows flagged). No routing change; the champion
  rested on plain-reference strata (0.099 born-digital, 0.009 historical news).
- **Crop-boundary artifacts.** Small per-block crop gold interacting with
  whole-region reading inflated a stratum mean to 2.185 while the median was 0.0080
  (n=358; 341/358 trusted). Of 30 outliers (CER > 0.5): 19 crop-boundary length
  artifacts (ratio up to 259×; one verbatim read of the 60-char gold plus 15k
  characters of spillover); 10 of 11 in-band misses on one degraded page; one
  genuine empty-on-tiny-crop miss. The median is the true number.
- **Metric/gold-style sensitivity.** A low confirmation CDM (mean 0.174, median
  0.140, 59/60 rendered, 1 hard fail; n=60 of 499 saved outputs) root-caused to
  heavily-tokenized, font-specific gold LaTeX vs cleaner-but-equivalent model
  LaTeX — not a tooling bug, not a champion regression (champion set where gold and
  model style align: CDM 0.6673, n=600). CDM costs ~40 s/equation (two pdflatex
  compiles); confirmation-only questions get a sample, not a full render.
- **The harness under-measures unfamiliar output formats.** Two challenger "losses"
  were parse gaps: a chat-template bug passed images twice (40/40 errors → RMS-F1
  0.3279 after the fix, real chart gold, n=40); an unsniffable linearized-table
  format scored 0.0 → 0.0935 after a converter. Both fixed permanently, re-scored
  offline from saved outputs, no GPU. Third such incident — check the parser
  before believing a challenger loss.
- **Only real benchmarks decide ship/no-ship.** A chart challenger won synthetic
  gold (clean 0.542 vs 0.422; scanned-synthetic 0.4466 vs 0.3943, n=60) but tied
  on the only real chart gold (0.365 vs 0.359) — no production flip.
- **Route splits beat champion swaps.** A handwritten-math specialist won its class
  (CDM 0.7522 vs 0.5196, n=100) but was wired default-off behind a gate, because
  the printed-equation champion still wins printed (0.6673, n=600).
- **Tested and rejected — recorded so it is not re-litigated.** Consensus-entropy
  vote-weighting did not beat uniform voting (CDM 0.5565 vs 0.5237, n=150; TEDS
  0.7290 vs 0.7280, n=150; CER tie 0.1209, n=120); the agreement *signal* was
  kept for gate calibration — inert on clean text (0 of 360 regions),
  concentrated on hard tables (6 of 360 at θ = 0.35).
- **Ship nothing silently.** Champions are recorded and the production-flip
  switch handed to the user — no default is flipped inside a close-out.

