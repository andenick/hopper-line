# Paired Adjudication — Method and Aggregate Results (2026-H2 challenger campaign)

> **Provenance**: distilled from the internal adjudication record (PAIRED_ADJUDICATION_20260803,
> revised 2026-08-04); absolute paths normalized to `<internal path>`; per-page rows and
> source-document identifiers are not shipped. Companion to
> [../CHALLENGER_CAMPAIGN_2026H2.md](../CHALLENGER_CAMPAIGN_2026H2.md).

Campaign window 2026-07-19 → 2026-08-04; closed; every challenger rejected. §1–§7 are
challenger-vs-champion; §8 is a mode self-comparison. Throughout, Δ = challenger − champion CER
(**positive Δ = challenger worse**), and W/T/L = pages on which the challenger is better / tied /
worse.

## Adjudication method

- **Pairing unit — the page.** Each challenger run was inner-joined to the champion run on `page_id`;
  only pages present and successfully scored in *both* runs enter a comparison. Paired n is reported
  for every test; unpaired means are never compared.
- **Held constant:** the same frozen per-page gold slice per axis; the same scorer (`score_after`, the
  canonical rescore CER, recomputed identically for both sides); the same serving endpoint. Error rows
  are excluded before pairing; exact duplicate rows are collapsed before joining (one champion run
  carried 103 bit-identical rows over 459 unique pages).
- **One timing caveat is recorded, not buried:** one champion baseline was raced 13 days after its
  challengers on that axis. Gold, join, endpoint, scorer and error symmetry were verified identical
  dimension-by-dimension; the residual, unfalsifiable host-drift risk is recorded as an open item
  (re-race one challenger to close it), not assumed away.
- **Compared:** the per-page CER difference, Δ = challenger − champion.
- **Primary test:** two-sided Wilcoxon signed-rank (`zero_method="wilcox"`), because CER is heavily
  right-skewed; the paired t-test was not used.
- **Secondary test:** exact binomial sign test on non-tied pages, reported because tie counts run
  high (up to 121 of 458).
- **Interval estimates:** 20,000-resample paired bootstrap of the per-page difference vector;
  percentile 95% CIs on both mean and median; fixed seed — reruns reproduce to the digit.
- **Tie handling:** exact ties (identical output) count as ties in W/T/L and are dropped from both
  rank tests; a statistical tie is never scored as a challenger win.
- **Robustness re-tests, per pair:** *trimmed* (drop pages where either model is CER ≥ 1.0) and
  *guarded* (drop pages the rescorer flags `reading_order_ambiguous` for either model).
- **Catastrophic threshold:** CER ≥ 1.0 — output no better than emitting nothing — with ≥ 0.9 and
  ≥ 0.5 counts reported alongside, because a hard 1.0 cut is brittle (observed: whole-page failures
  scoring 0.9888, n=2 pages).
- **Breadth check:** per-document rollup (`page_id` → source document) against the "not a single
  stratum" clause.
- **Decision rule (pre-registered):** *the champion falls only on a clear, material win on frozen
  gold — not noise, not a single stratum — with the full log trail.* Burden of proof on the
  challenger; absent a demonstrated material win, the champion holds.
- The adjudication pass itself is CPU-only statistics over frozen run CSVs; it launches no GPU work
  and no inference.

## Paired results (aggregates)

Champion baselines on frozen gold:

| Axis | Champion | Pages | Mean CER | Median CER | Pages ≥ 1.0 | s/page |
|---|---|---:|---:|---:|---:|---:|
| Born-digital English | dots.ocr | 459 | 0.0988 | 0.0190 | 6 | 4.6 |
| Degraded English | dots.mocr | 100 | 0.0118 | 0.0055 | 0 | 94.1 * |
| Clean English | dots.ocr | 77 | 0.0738 | 0.0316 | 0 | 2.85 |
| Historical English news | dots.ocr | 600 scored / 599 paired | 0.0093 | 0.0059 | 0 | 3.05 |

\* Latency is a per-run mean under each run's own serving conditions, not a like-for-like comparison.

| Axis | Challenger | n pairs | Mean Δ CER (rel.) | Boot 95% CI (mean Δ) | Median Δ | W/T/L | Wilcoxon p | Verdict |
|---|---|---:|---|---|---:|---|---:|---|
| Born-digital | Unlimited-OCR | 459 | +0.0026 (+2.7%) | [−0.0004, +0.0055] | +0.0012 | 130/49/280 | 2.4e-07 | CHAMPION-HOLDS |
| Born-digital | dots.mocr-gguf-strict | 458 | +0.0031 (+3.1%) | [−0.0009, +0.0076] | 0.0000 | 151/121/186 | 0.158 | CHAMPION-HOLDS (statistical tie) |
| Degraded | dots.mocr-gguf-strict | 99 | +0.0004 (+3.1%) | [−0.0002, +0.0010] | 0.0000 | 25/41/33 | 0.301 | CHAMPION-HOLDS (quality parity) |
| Degraded | Unlimited-OCR | 100 | +0.0236 (+200%) | [+0.0095, +0.0468] | +0.0037 | 8/5/87 | 9.3e-15 | CHAMPION-HOLDS (decisive loss) |
| Degraded | dots.mocr-gguf (base) | 99 | +0.0105 (+88%) | [+0.0000, +0.0308] | 0.0000 | 23/41/35 | 0.076 | CHAMPION-HOLDS (gap = 1 page) |
| Clean | Unlimited-OCR | 77 | +0.0314 (+43%) | [+0.0180, +0.0460] | +0.0014 | 23/14/40 | 1.8e-04 | CHAMPION-HOLDS |
| Clean | dots.mocr-gguf-strict | 77 | +0.2946 (+399%) | [+0.0205, +0.8059] | +0.0036 | 8/26/43 | 2.2e-07 | CHAMPION-HOLDS |
| Clean | dots.mocr-gguf (base) | 77 | +1.0918 (+1480%) | [+0.2111, +2.6409] | +0.0034 | 5/26/46 | 5.4e-08 | CHAMPION-HOLDS |
| Clean | HunyuanOCR-1.5 | 77 | +12.9255 | [+8.4168, +18.2457] | +1.0031 | 1/0/76 | 2.6e-14 | CUT (previously cut; listed for completeness) |
| Clean | LightOnOCR-2-1B | 77 | +0.0447 (+61%) | [+0.0247, +0.0699] | +0.0074 | 8/20/49 | 1.7e-08 | CHAMPION-HOLDS |
| Hist. news | dots.mocr-gguf-strict | 599 | +0.0143 (+153%) | [+0.0012, +0.0328] | 0.0000 | 285/124/190 | 5.5e-05 † | CHAMPION-HOLDS (tail failure, not body failure) |
| Clean | PaddleOCR-VL-1.5 | 0 | — | — | — | — | — | NOT PRODUCED (quality); operational rejection, see below |

† Significant **in the challenger's favour** — the rank direction runs opposite to the mean; see
Notable adjudications. Reduced paired n (458 / 99 / 599) reflect challenger error rows excluded before
pairing; nominal slice sizes are 459 / 100 / 600.

- 3-way common slice (n=458, all three born-digital models): champion 0.0990 mean / 0.0190 median;
  Unlimited-OCR 0.1016 / 0.0232; gguf-strict 0.1021 / 0.0185 — best median to the quantized
  challenger, best mean to the champion.
- Latency aggregates (mean s/page): born-digital Unlimited-OCR 47.0 vs 4.6 champion (10.2×, n=459);
  degraded gguf-strict 2.8 vs 94.1 (34×, n=99, not like-for-like); clean LightOnOCR-2-1B 24.1 vs 2.85
  (8.5×, n=77); historical-news gguf-strict 3.15 vs 3.05 (1.0×, n=599).

**Long-document axis (self-pair, not a champion comparison).** No champion was ever raced on this
gold; this pairs one model against itself — ≤10-page windowed `infer_multi` vs page-by-page. Δ =
CER(multi) − CER(page-by-page); negative favours windowing. Coverage: 3 of 6 documents complete
(97 of 156 gold pages); the stop was an operator cost decision, not a failure.

| Statistic | Value |
|---|---|
| Rows / unalignable | 194 / 48 (24.7%), excluded from every statistic below |
| Unalignable rate by content class | prose 0/40; mixed 9/18 (50%); dense tables 39/39 (100%) |
| Paired n (clean in both modes) | 49 (2 documents; the dense-table document contributes none) |
| Mean Δ CER | −0.0012 |
| 95% CI, document-clustered | [−0.0025, +0.0048] |
| Median Δ CER | exactly 0.0000 |
| W/T/L (multi better / tie / worse) | 21/8/20 |
| Wilcoxon p | 0.7411 |

Verdict: the windowing mechanism either fails structurally (unalignable windows, monotone in table
density) or makes no measurable difference (dead heat on alignable pages). Neither branch supports
adoption; per-mode means must not be quoted against each other (selection effect).

## Notable adjudications

1. **The born-digital deficit is diffuse, not a tail.** The scorecard attributed the challenger's gap
   to a handful of whole-page-as-picture failures; measured, the deficit is a systematic sub-1%
   per-page penalty spread over 280 of 459 pages. Trimming every catastrophic page leaves the gap at
   +0.0027 (n=453) vs +0.0026 untrimmed (n=459); the top-10 |Δ| pages contribute −3.6% of the mean
   gap (they roughly cancel); all 6 catastrophic (≥ 1.0) pages are shared with the champion, with
   zero pages unique to either model at ≥ 0.9 or ≥ 1.0; per-document, the challenger is better on 77
   of 216 source documents and worse on 133. Image-only failure outputs number 2 pages (not 6),
   matched by an equally total empty-output failure from the champion on the same pages. This is why
   the rank test is overwhelming (p = 2.4e-07) while the mean CI straddles zero.
2. **Q8 GGUF quantization is quality-neutral on degraded English.** +0.0004 mean Δ CER (n=99,
   p=0.30, CI includes zero) at 34× lower latency (n=99, vs a perf-blocked native configuration).
   The apparent +0.0105 (n=99) "GGUF penalty" of the base prompt is one chat-drift page: against the
   strict prompt, 83/99 pages are exact ties (p=0.756). The strongest operational argument in the
   campaign — and a *cost* argument, not a champion-fall argument.
3. **The clean-English sweep is tail-driven for the challengers, but the champion also wins the
   body.** Removing catastrophic pages collapses the GGUF means (1.1657 → 0.188, n=70; 0.3684 →
   0.0991, n=75) yet every guarded re-test still favours the champion (Δ +0.0329 n=75 p=1.16e-04;
   Δ +0.0245 n=73 p=1.40e-06; Δ +0.0196 n=60 p=1.75e-04). On the 74 pages where no model blows up,
   the two leading challengers are tied with each other (Δ +0.0018, p=0.0998, n=74) and both sit
   significantly behind the champion (+0.0269 p=8.1e-04; +0.0250 p=8.5e-07; n=74). Slide-deck
   stratum (n=46 of 77): champion mean 0.0353, max 0.1089, zero catastrophic pages — the content
   class that produces every challenger's worst failures is the champion's easiest stratum, and every
   challenger loses *both* strata. The strict prompt guard cuts slide-deck blowups from 6 to 2 but
   does not eliminate them.
4. **Historical news: tail failure, body parity — with ranks pointing the other way.** Four of 599
   pages (~0.7%) are catastrophic (two above CER 3.3, over-generation up to ~4.4× gold length) and
   account for 101.2% of the mean gap; guarded (n=595) the pair is a dead heat (Δ −0.0002, CI
   [−0.0009, +0.0005]) while the rank test favours the challenger (W/T/L 285/124/190, p=5.5e-05).
   The associated routing proposal was **rejected**: its pre-registered bar (mean within noise of
   0.0093; no page ≥ 0.5; error rate 0) failed on all three criteria. General rule established:
   *parity on a convenient subset is evidence about the body of a distribution, never about its
   tail* — a 100-page parity slice had roughly a 1-in-2 chance of showing zero blowups at a 4-in-599
   rate. For an unattended escalation lane, the tail is the entire specification.
5. **A reproducible, content-triggered hard error.** The quantized serving path hard-failed (HTTP
   500) on one source page in three independent runs across two strata — the two staged copies
   verified identical by content hash — while both native champions scored that page every time.
6. **Long documents: structural alignment failure, monotone in table density.** 48 of 194 rows
   (24.7%) unalignable (prose 0% → mixed 50% → dense tables 100%); on alignable pages the two modes
   of the same model are a dead heat (n=49, Δ −0.0012, document-clustered CI [−0.0025, +0.0048],
   median exactly 0.0000, p=0.7411). Transferable rule: *an alignment step is itself a measurement
   and must fail loudly rather than silently return something scoreable* — under the previous design
   the mismatch would have produced confident, well-formed, wrong CERs in the headline mean.
7. **Five-page smokes are runnability checks, not measurements — now quantified.** One challenger's
   smoke mean erred by +0.155 CER, 131% of its full-slice value (0.2740 at n=5 vs 0.1186 at n=77),
   and per-page results were not reproducible run-to-run (discrepancies up to ±0.74 CER across the
   5 pages, n=1 generation per page).
8. **An operational (not quality) rejection.** One challenger produced no quality result: the first
   attempt failed 77/77 pages in 30.9 s (config-binding error); the repaired path completed only 12
   of 77 pages in ~30 min, with one page taking 21.5 min, under sustained ~98.6% VRAM saturation of
   the card (three operator readings vs a 32,607 MiB card — evidence status: live observations, not
   file-recorded; stated as such). Its registry VRAM figure (1,800 MiB) understates the observed
   peak (~32,113 MiB) by ~18×. Verdict: that native serving path is not viable for production
   extraction on this card; accuracy remains unmeasured.
9. **Gold-integrity confound, recorded.** On the born-digital axis, two documents' gold texts appear
   truncated relative to the page images (all models produce 1.5–2.7× the gold length and are
   penalized in the same direction). Removal leaves every verdict intact, but re-verification was
   recommended before the axis is used for a finer decision.

## Cross-doc numbers (merger reconciliation)

Numbers this record shares with `CHALLENGER_2026H2_SCORECARD.md` and
`UNLIMITED_OCR_VERDICT_MEMO_20260803.md` (value + section; corrections recorded, not harmonized):

- Born-digital champion n: **459 unique pages** (562 rows incl. 103 bit-identical duplicates),
  paired mean 0.0988 → corrects scorecard §2 header "n=562".
- Born-digital deficit structure: diffuse (280/459 pages); trimmed Δ +0.0027 (n=453); 6 catastrophic
  pages all shared; image-only failure count 2 of 459 outputs scanned → corrects scorecard §1.
- Clean-English champion baseline: **0.0738 mean / 0.0316 median / 0 pages ≥ 1.0 / n=77 / 2.85
  s/page** → scorecard §2 clean-English table; the long-quoted **0.054** (from
  `ENGLISH_RACE_RESULTS_v3.md`, a different slice whose CSV no longer exists) is retired.
- `en_clean` verdicts: four CHAMPION-HOLDS at paired n=77 (incl. LightOnOCR-2-1B, moved from NOT
  PRODUCED) → scorecard §2 and §6 item 7a.
- Quantization: Q8 GGUF quality-neutral, +0.0004 (p=0.30, n=99) at 34× throughput → scorecard §6
  item 5.
- Longdoc: axis moves out of "NOT PRODUCED" → scorecard §6.1; verdict-memo **Q1 UNANSWERED →
  answered NO**, **W1 fires against the challenger** → `UNLIMITED_OCR_VERDICT_MEMO_20260803.md`
  §1.6, §6. Shared aggregates: unalignable 48/194 (24.7%); paired n=49, Δ −0.0012.
- Runaway generation **not** eliminated by the 2026-08-03 repairs: 9 pages ≥ 5× document median, 8
  over 1,000 s, worst 2,287.8 s (dense-table document, n=39 pages) → scorecard **C17**; supersedes
  `LONGDOC_AXIS_ANALYSIS_20260803.md` §6 "no runaway signature" (which rested on the prose document
  alone). Recorded disagreement, not harmonized.
- Dense-table poor-CER-as-runaway-artifact hypothesis **falsified**: page-by-page median CER 0.7593,
  38 of 39 pages ≥ 0.30 → scorecard **C18**. Recorded disagreement: a value of 0.7777 circulated at
  closeout is the 21st of 39 sorted values, adjacent to the median — not the median.
- PaddleOCR-VL-1.5 registry VRAM: recorded 1,800 MiB vs observed peak ~32,113 MiB (~18×
  understatement) → `MODEL_REGISTRY.csv` correction recommended, not applied.
- Routing proposal P-1: **REJECTED** (all three pre-registered criteria fail) →
  `ROUTING_IMPACT_PROPOSALS_20260803.md` §2.
