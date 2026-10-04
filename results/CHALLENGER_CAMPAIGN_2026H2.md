> **Provenance**: distilled from five internal campaign documents (CHALLENGER_2026H2_SCORECARD,
> UNLIMITED_OCR_VERDICT_MEMO, PAIRED_ADJUDICATION, ROUTING_IMPACT_PROPOSALS,
> LONGDOC_AXIS_ANALYSIS — all 2026-08-03/04); absolute paths normalized to `<internal path>`;
> source-document and corpus identifiers genericized; per-page data rows are not shipped with this
> repository — aggregates only. The full paired-adjudication methodology and aggregate tables ship
> as the companion [challenger-campaign/ADJUDICATION_METHOD_AND_RESULTS.md](challenger-campaign/ADJUDICATION_METHOD_AND_RESULTS.md).

# Challenger Campaign 2026-H2 — the champions survived a documented attempt to unseat them

**Window**: 2026-07-19 → 2026-08-04, closed. **Outcome**: every challenger rejected; no routing
cell changed; the frozen routing table is byte-unchanged. This is the repo's "refuted candidates
are recorded next to the winners" entry — the campaign that tried to unseat the champions and,
measurably, failed.

## Campaign scope

- **What it was.** New open-weight OCR/VLM models raced against the frozen Hopper Line v2 (HL2)
  champion routing on frozen per-page gold, on one 32 GB GPU (RTX 5090; 32,607 MiB board total).
  Champions under challenge: **dots.ocr** (born-digital, clean, historical-newspaper strata) and
  **dots.mocr** (degraded stratum).
- **Challenger gate (pre-registered decision rule).** A champion falls only on a clear, material
  win on frozen gold — not noise, not a single stratum — with the full log trail. Burden of proof
  sits on the challenger; absent a demonstrated material win, the champion holds.
- **Adjudication.** Paired per-page comparison, Δ CER = challenger − champion (positive =
  challenger worse); Wilcoxon signed-rank + 20,000-resample paired bootstrap CIs; tail behavior
  (pages at CER ≥ 0.5 / ≥ 1.0) counted separately from means; latency and VRAM measured alongside
  quality. Full method: the companion file above.
- **Evidence discipline.** Unmeasured quantities are written as absences with reasons ("NOT
  PRODUCED"), never as null results or passes; n=5 smokes are runnability checks and are never
  quoted as quality figures; corrections to earlier drafts are retained in place, not silently
  rewritten (the recorded disagreements below).

## Scorecard verdicts

| Challenger | Claimed edge | Measured result (metric, value, n) | Verdict | Evidence |
|---|---|---|---|---|
| Unlimited-OCR | Vendor SOTA claim (OmniDocBench 93.2, self-reported; no n stated) + long-document capability | Born-digital mean CER 0.1014 vs 0.0988 (n=459, p=2.4e-07); degraded 0.0354 vs 0.0118 (n=100, p=9.3e-15); clean 0.1053 vs 0.0738 (n=77, p=1.8e-04; 1 page ≥1.0 vs 0); 26.8 vs 2.85 s/page on clean | **CHAMPION-HOLDS** — loses all three CER axes | scorecard §1–2; adjudication §2, §3.2b, §4.1 |
| dots.mocr-gguf-strict | Cost/throughput (quantized serving of a champion-family model) | Born-digital 0.1021 vs 0.0990 (n=458, p=0.158 — tie); degraded 0.0123 vs 0.0119 (n=99, p=0.301; 2.8 vs 94.1 s/page → 34× on that slice, not like-for-like); clean 0.3684 vs 0.0738 (n=77, p=2.2e-07; 2 pages ≥1.0 vs 0); newspapers 0.0236 vs 0.0093 (n=599; 4 pages ≥0.5 vs 0, max 3.4512; guarded n=595: Δ −0.0002; 3.15 vs 3.05 s/page) | **CHAMPION-HOLDS** — body-equivalent, tail-unsafe; not eligible for an unattended escalation lane | scorecard §1, §3, §4.5; adjudication §3, §7.3 |
| dots.mocr-gguf (base prompt) | — (serving variant) | Clean 1.1657 vs 0.0738 (n=77, p=5.4e-08; 7 pages ≥1.0 vs 0); degraded 0.0223 vs 0.0119 (n=99), gap entirely one chat-drift page, median Δ 0.0000, p=0.076 | **SUPERSEDED** by the strict variant; retained as the prompt-guard control | scorecard §1, §3, §4.3 |
| HunyuanOCR-1.5 | Vendor claim: best sub-1B multilingual/tables (no n stated) | Clean mean CER 12.9994, median 1.0432 (n=77); 41 pages ≥1.0 vs champion 0; W/L/T 1/76/0; consumed 5.6 h GPU; root cause broken native-runtime integration | **CUT** | scorecard §5.3 |
| PaddleOCR-VL-1.5 | Vendor claim: OmniDocBench 94.5% (no n stated) | Quality **NOT PRODUCED** (0 scored pages). Operationally: one path failed 77/77 loads in 30.9 s; the repaired path completed 12/77 pages in ~30 min at ~98.6% board VRAM (observed peak ~32,113 MiB), one page 21 min 31 s | **NOT VIABLE** on this card (a verdict about this path on this hardware, not about accuracy) | scorecard §6.4, §7.4 |
| LightOnOCR-2-1B | Vendor claim: 5.71 pages/s (H100 + vLLM; no n stated) | Clean 0.1186 vs 0.0738 (n=77, p=1.7e-08; W/L/T 8/49/20; 1 page ≥1.0 vs 0); 24.1 vs 2.85 s/page (8.5×) | **CHAMPION-HOLDS** on every measure | scorecard §4.4; adjudication §7.1 |
| Infinity-Parser 7B | Tables capability | Never raced — deferred per slate, conditional on a tables gap; none established | **DEFERRED** (no measurement) | scorecard §5 |
| Unlimited-OCR, quantized tiers (nf4 / int8) | Cheaper VRAM/throughput trade | bf16 90.4 pages/hr @ 6,929 MiB (n=50); nf4 54.5 @ 3,270 MiB (n=5; −39.7% throughput); int8 18.9 @ 4,382 MiB (n=5; −79.1%); no CER quality delta computed at any tier | **BAD TRADE — not adopted**; the vision tower cannot be quantized (16.99% of parameters stay bf16) — no fully-quantized tier exists | scorecard §6.2, §7.5 |
| Unlimited-OCR, windowed multi-page inference | Long-document mechanism | See "Longdoc axis" — structural failure on tables, no measurable difference on prose | **MECHANISM REJECTED** | longdoc analysis 2026-08-04; scorecard §6.1 |

Supporting throughput (Unlimited-OCR, bf16 eager): single-instance 90.4 pages/hr (n=50);
concurrency 1→4 instances: 86.5 → 157.1 → 200.2 → 256.4 pages/hr (60 pages per point), efficiency
100 / 90.8 / 77.1 / 74.1 %, knee at 2 instances; 4 instances = 27,716 MiB = 84.6% of the board.
No vendor benchmark claim was confirmed on paired gold; two n=5 smokes were contradicted by their
own full runs (one CER overstated by 131%, one VRAM understated ~18×).

## Falsification waves

Each wave names the measurement that could reopen adoption (verdict-memo §6):

- **W1 · long-document mechanism — fired, against the challenger** (2026-08-04). See Longdoc axis.
- **W1a · whole-document variant — not run; not recommended** (≥ 8 GPU-h for a reachable upside
  of a null result — a longer window cannot fix page delimitation).
- **W2 · vLLM continuous batching — not run** (WSL2/Hyper-V unavailable). Threshold: ≥ 4.7× over
  the 256.4 pages/hr eager floor — and that only reaches cost parity, not accuracy.
- **W3 · quantized tier — half-fired.** Numbers in the scorecard table above; every cheaper tier
  is slower; vision tower unquantizable.
- **W4 · clean-EN champion baseline — fired, against the challenger** (2026-08-03). Pre-registered
  threshold: champion mean materially above 0.1053 on the same paired pages. Measured 0.0738
  (n=77, 0 errors, 2.85 s/page). The last arithmetically open text axis closed as a loss.
- **W4a / W5 / W6 — not run**: challenger comparability re-race; gold re-verification of two
  truncated-reference documents; a pre-registered stratum where the deficit inverts (none found —
  77 better vs 133 worse across 216 source documents).

## Longdoc axis (W1 in full)

- **What was tested.** Same model (Unlimited-OCR), same pages, same gold, two arms: page-by-page
  inference vs `infer_multi` over consecutive windows of **≤ 10 pages** — explicitly *not* the
  vendor's whole-document claim. An earlier truncated whole-document attempt that persisted
  nothing must never be pooled with these numbers.
- **Corpus scale.** A 6-document, 156-page born-digital English PDF gold set (one prose journal
  article, three dense-tabular annual reports, one mixed statistical volume, one economics
  monograph). The run was **stopped by operator cost decision** after 3 complete documents — not
  by failure: 97 of 156 gold pages scored page-by-page, 49 usable paired pages. Coverage of 3-of-6
  is final; the other 3 documents are permanently unmeasured and recorded as absences.
- **Structural finding — page-separator collapse scales with table density.** Windows whose
  emitted page markers do not yield one chunk per input page are unalignable and excluded: prose
  document 0% (0/4 windows); mixed document 50% (1/2); dense-table document 100% (4/4). Overall
  48 of 194 data rows (24.7%) excluded. One dense-table 10-page window emitted 110,727 characters
  under a single page marker; the prose document emitted exactly 10 markers per window in all 4
  windows. A page-level pipeline cannot recover per-page boundaries — disqualifying independent
  of CER.
- **Where measurable, the mechanism does nothing (paired, same pages).** n=49: mean Δ CER −0.0012
  (document-clustered 95% CI [−0.0025, +0.0048]); median Δ exactly 0.0000; W/L/T 21/20/8;
  Wilcoxon p=0.7411. Per document: prose n=40, Δ −0.0025 (p=0.8225); mixed n=9, Δ +0.0048
  (p=0.3008). Unpaired mode means (page-by-page 0.4561, n=97 vs windowed 0.1862, n=49) differ
  only by document composition and are not the verdict basis.
- **The model itself fails on dense archival tables.** Dense-table document, page-by-page arm:
  mean CER 0.7245, median 0.7593, 38 of 39 pages catastrophic (≥ 0.30) = 97.4%. Runaway
  generation persists: 9 pages ≥ 5× the document median latency, 8 pages > 1,000 s, worst
  2,287.8 s. No multi-specific position effect (Δ-CER vs position null: pooled rho −0.04,
  p=0.7838, n=49).
- **Verdict.** **MECHANISM REJECTED** — the windowed-multi mechanism either fails structurally
  (tables) or makes no measurable difference (prose); neither branch supports adoption. If ever
  reopened it must test the whole-document claim, on prose only.

## Proposed routing changes and dispositions

Nothing was enacted. Five switches were proposed: one rejected by its own pre-registered test,
four user-gated with ACCEPT recommended (registry/annotation corrections, not routing flips).

| ID | What would change | Disposition |
|---|---|---|
| P-1 | Degraded-EN escalation tier: dots.mocr (native) → dots.mocr-gguf-strict | **REJECTED 2026-08-03** — enabling run failed all three pre-registered criteria (below) |
| P-2 | Registry: Unlimited-OCR role challenger → rejected/closed; vram_mib 6,500 → 6,929 | User-gated; ACCEPT recommended |
| P-3 | Six factual annotations to the routing table and scorecard corrections (documentation only) | User-gated; ACCEPT recommended |
| P-4 | Route-blocking note: Unlimited-OCR excluded from dense historical/statistical tables | User-gated; ACCEPT recommended; materially strengthened by the longdoc mechanism failure |
| P-5 | Registry: PaddleOCR-VL-1.5 vram_mib 1,800 → measured ~32,113 MiB (~18× understated) | User-gated; ACCEPT recommended |
| — | All twelve routing rows | **NO CHANGE**: nine uncontested; of three contested, champion held on two, third unadjudicable |

**P-1 in detail — the one attempt to unseat an incumbent, withdrawn by measurement.** The bar was
written before the run, on the stratum the routing row actually cites (a 600-page historical-
newspaper stratum; champion CER 0.0093, n=600): mean within noise of 0.0093, no page ≥ 0.5,
error rate 0. Measured (n=599, 1 hard error): mean 0.0236 — 2.5× the champion; 4 pages ≥ 0.5
with max 3.4512 (champion: 0 pages ≥ 0.5, max 0.4010, same pages). Failed three for three. It is
a tail failure, not a body failure: dropping the 4 flagged pages (n=595) gives Δ −0.0002 — those
4 pages contribute 101.2% of the mean gap, and the over-generation mode occurs at ≈ 1 page in
150, so the 100-page parity slice that motivated the proposal (which contained zero such pages,
~1-in-2 odds) was structurally incapable of bounding it. The cost case also collapsed
like-for-like: 3.15 vs 3.05 s/page on the same 599 pages.

Two rules the rejection generalized: (1) a routing cell may be amended only on the stratum it
cites; (2) parity on a subset is evidence about a distribution's body, never its tail — and for
an unattended escalation lane the tail is the specification.

## Why the champions held

- Challengers matched the champions on central tendency — parity or near-parity means and medians
  on two of three text axes — but lost the rank axis: small, consistent per-page deficits spread
  across ~280 of 459 pages. A diffuse deficit has no prompt, crop or resolution fix; a tail
  defect might.
- Tails and modes decided everything: runaway over-generation (multi-thousand-character
  fabrications at ≈ 1 page in 150 on the governing stratum), page-separator collapse (24.7% of
  long-document rows), hard errors. Production and escalation lanes run unattended — the tail is
  the specification.
- The champions were more robust exactly where the challengers broke: 0 vs 1/2/7 catastrophic
  pages on clean EN (n=77 each); nothing comparable to the runaway mode in any champion run.
- Cost compounded quality: 4.7–10.2× GPU-seconds/page in every measured configuration; no
  quantization exit; the best challenger configuration occupied 85% of the board.
- The one capability the champions lack — document-level generation — failed structurally on
  dense archival tables (the production corpora's core class) and did nothing on prose
  (p=0.7411, n=49).
- Process guarded the outcome: pre-registered bars on the cited stratum, alignment guards that
  fail loudly, and a no-default-flip rule requiring user sign-off.

## Recorded disagreements (kept, not harmonized)

1. **0.054 vs 0.0738** — an earlier champion figure for the clean slice traced to a different v3
   slice whose per-page CSV no longer exists; the measured 77-page value is 37% higher; 0.054 is
   retired for this axis (scorecard C11).
2. **0.7593 vs 0.7777** — dense-table document median; 0.7777 circulated during closeout and is
   the 21st of 39 sorted values, not the median (scorecard C18).
3. **"No runaway signature" vs 9 pages ≥ 5× median** — the 2026-08-03 longdoc statement rested on
   the prose document alone; the 2026-08-04 analysis found the runaway pages on the dense-table
   document. Earlier statement withdrawn (scorecard C17).
4. **86.5 vs 90.4 pages/hr** — two single-instance bf16 measurements (60-page scale sample vs
   n=50 probe); the 4% spread attributed to page mix; both retained.
5. **Champion born-digital mean variants** — 0.0995 (routing-table row 1) / 0.0989 (final-config
   re-measure: 562 rows = 459 unique pages) / 0.0988 (paired mean); and the degraded-slice
   champion mean appears as both 0.0118 and 0.0119.

Evidence-status caveats carried forward: the PaddleOCR-VL-1.5 VRAM peaks are operator-observed
live readings recorded in no file (stated as such); long-document gold was never audited (the
separator-collapse and latency findings are reference-independent); the quantized-tier CER delta
is NOT PRODUCED (n=5 smokes only); one host-RAM leak in the harness is documented but unfixed.
