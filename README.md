# Hopper Line — Local Multi-Model Document Extraction, Evidence-First

**An offline PDF→structured-data engine for one consumer GPU (RTX 5090, 8–24 GB VRAM class): per-region model routing, where every routing decision is backed by a measured race on real gold, and the full quality evidence ships with the method.**

> **What this repository is**: the **method specification plus the complete empirical quality record**
> of the Hopper Line v2 engine ("HL2") — routing tables, champion scorecards, evaluation close-outs —
> distilled from a production research program that ran 2026-01 → 2026-09 (cloud-era benchmarking
> through the 2026-H2 challenger campaign and post-freeze production hardening). The engine itself runs on local
> GPU infrastructure with several open-weight models; this repo ships the *method* and the
> *evidence*, plus pointers for rebuilding, rather than a turnkey installer (see
> [method/HL2_PROTOCOL.md](method/HL2_PROTOCOL.md) §0).
>
> **On the numbers**: unlike most model write-ups, every number here is a **measured result on a named
> gold set with its n stated** (CER/TEDS/CDM/RMS-F1 — definitions in
> [results/METRICS.md](results/METRICS.md)). Where a number is indicative rather than measured, it
> says so. Where an evaluation had a flaw, the correction ships with it (see the omnidoc_v17 and
> NCSE close-outs — reported, not hidden).

---

## The one idea: route per region, not per document

A scanned statistical yearbook is four different problems on one page: body text, a dense table,
an equation, a chart. HL2 runs a layout pass, then routes **each region** to the content-type
champion model — with a cheap default and confidence-gated escalation, so the expensive model only
sees the regions that need it:

| Region type | Champion | Measured (gold, n) |
|---|---|---|
| Born-digital text | text-layer bypass (no OCR at all) | — |
| Clean/historical EN text | **dots.ocr** | CER **0.0093** (historical news, n=600) |
| Degraded EN text | **dots.mocr** (escalation) | CER 0.0118 (full coverage) |
| Tables — scientific/financial/dense archival | **GLM-OCR** | TEDS **0.60–0.76** (n=30–600/stratum; scanned-archival ceiling ≈0.15, n=92) |
| Printed equations | **Chandra-OCR-2** | CDM **0.667** (im2latex, n=600) |
| Handwritten equations | **Uni-MuMER** (opt-in) | CDM 0.752 (n=100) |
| Figure descriptions | **Qwen3-VL-8B** (schema prompt) | schema-valid 0.89+ (n=200) |
| Charts → data | **Qwen3.6-VL-REAP** | RMS-F1 0.33–0.72 (n=110–200/stratum) |
| Layout / reading order | DocLayout-YOLO + XY-Cut++ | coverage 0.937; order-BLEU +89% (default since 2026-06-13; classic one knob away) |

Full table with configs, verifiers, escalation paths, and per-cell evidence citations:
**[method/ROUTING.md](method/ROUTING.md)**.

## The evidence (all shipped, all n-stated)

- **[results/FINAL_BAKEOFF_SCORECARD.md](results/FINAL_BAKEOFF_SCORECARD.md)** — the frozen
  production config validated on the full gold corpus: **17 strata, ~3,400 rows, zero regressions**;
  champions confirmed at up to 5× their original sample size.
- **[results/ESCALATION_BAKEOFF_2026-08-30.md](results/ESCALATION_BAKEOFF_2026-08-30.md)** — the
  post-freeze re-validation of the rescue lane: olmOCR-2-7B holds **48/48** terminal-empty pages
  against PaddleOCR-VL-1.6 (46/48) and Uni-MuMER-3B (19/48), with the N3 attribution-seam closure
  that makes every scored block provably run on its intended model.
- **[results/CHALLENGER_CAMPAIGN_2026H2.md](results/CHALLENGER_CAMPAIGN_2026H2.md)** + the paired
  [adjudication companion](results/challenger-campaign/ADJUDICATION_METHOD_AND_RESULTS.md) — the
  2026-H2 challenger campaign (closed 2026-08-04): **every challenger rejected on paired gold**;
  the champions' record includes the documented attempt to unseat them, rejected routing
  proposals, and kept (not harmonized) number disagreements.
- **[results/GOLD_AND_HARNESS_METHODOLOGY.md](results/GOLD_AND_HARNESS_METHODOLOGY.md)** — how the
  evidence was built: gold construction (the never-model-generated rule, discovery sweeps, the
  bespoke census-tables v1→v2→v3 arc) and scoring/judging/audit, with every stratum's n and license.
- **[harness/METHODOLOGY.md](harness/METHODOLOGY.md)** — how a race is actually run:
  single-launch GPU discipline, injectable clients, dry-runs vs real verdicts, nine transferable rules.
- **[results/RENAMER_PANEL.md](results/RENAMER_PANEL.md)** — the filename-renamer V2 consensus
  panel (93% acceptable on a 30-PDF calibration; 86% strong consensus on 508 books) and the
  CPU-only naming gates in front of it (36/36 tests, both backend tiers).
- **[results/HARDWARE_AND_PROVENANCE.md](results/HARDWARE_AND_PROVENANCE.md)** — the era history:
  cloud benchmarking sessions (2026-01), the RTX-5090 sm_120 compatibility traps, the local-vs-cloud
  cost model (MEASURED/ESTIMATED labeled), and the Cyrillic finding that reshaped routing.
- **[results/EVALUATION_SUITE_COMPLETE.md](results/EVALUATION_SUITE_COMPLETE.md)** — per-content-type
  close-out: every champion, its gold, its metric, its verdict — plus two honest corrections
  (a markdown-normalization hypothesis refuted; a cross-corpus outlier triaged to crop-boundary
  artifacts, median exonerated).
- **[results/FROZEN_CHAMPIONS.md](results/FROZEN_CHAMPIONS.md)** + **[results/THUNDERDOME_V3_LINEAGE.md](results/THUNDERDOME_V3_LINEAGE.md)**
  — the earlier evidence generations: the multi-engine "thunderdome" races (2,214 runs) that seeded
  the routing, and the frozen champion matrices including the filename-renamer consensus panel.
- **[results/METRICS.md](results/METRICS.md)** — what CER, TEDS, CDM, and RMS-F1 mean here, how
  champions are selected (best model×prompt per page, then aggregate — never a grand mean), and the
  n-statement policy.

## Why it matters

- **Local and cheap**: $0.21–0.94 per 1,000 pages marginal (electricity), ~20–25 pages/minute
  sustained at ~8 GB VRAM — versus cloud-agent extraction orders of magnitude more.
- **No silent quality loss**: cross-model confidence gating (Spearman −0.98 vs CER on degraded
  pages), cross-foot verification on tables, review queues for low-confidence regions, and a
  "null over guess" policy for figure descriptions.
- **Evidence discipline**: nothing ships without a race on real gold; synthetic evals are
  stress-tests only; refuted candidates are recorded next to the winners.

## Relationship to other work

Hopper Line is a **local GPU engine**, distinct from the agent-reading protocol family (HDARP) —
different failure taxonomy, different cost profile; see method/HL2_PROTOCOL.md §Scope. The two are
complementary: protocol-driven agent reading for hard documents in the cloud, evidence-routed local
extraction at scale.

## Repository layout

```
method/     HL2_PROTOCOL.md (the method), ROUTING.md (the definitive routing table + post-freeze changelog)
results/    scorecards, close-outs, champion lineages, challenger campaign, methodology + provenance, METRICS.md
harness/    METHODOLOGY.md (how a race is run)
```

License: MIT (see LICENSE). Citation: see CITATION.cff. Changes: see CHANGELOG.md.

<!-- suite:begin -->
## Suite release 2026.12.0

This repository is generated. The `plugins/` folder is written by a release script and is never edited by hand; change the private source and regenerate.

Add the marketplace, then install a package:

```
/plugin marketplace add andenick/hopper-line
```

| Package | Edition | Repositories | Install |
|---|---|---|---|
| hopper | HL2 1.0 | [arcanum-workspace](https://github.com/andenick/arcanum-workspace), [hopper-line](https://github.com/andenick/hopper-line) | `/plugin install hopper@hopper-line` |
| kbip | 1.0 | [arcanum-workspace](https://github.com/andenick/arcanum-workspace), [hdarp](https://github.com/andenick/hdarp), [hopper-line](https://github.com/andenick/hopper-line), [robert-db](https://github.com/andenick/robert-db) | `/plugin install kbip@hopper-line` |

Umbrella repository with every package: [arcanum-workspace](https://github.com/andenick/arcanum-workspace).

Sibling repositories:
- [anu-framework](https://github.com/andenick/anu-framework)
- [hdarp](https://github.com/andenick/hdarp)
- [robert-db](https://github.com/andenick/robert-db)
- [human-code](https://github.com/andenick/human-code)
- [plain-language-control](https://github.com/andenick/plain-language-control)
- [minimal-data-apps](https://github.com/andenick/minimal-data-apps)
- [pdf-naming-protocol](https://github.com/andenick/pdf-naming-protocol)
- [genericize](https://github.com/andenick/genericize)

<!-- suite:end -->

## Setup

Everything below runs from the folder you cloned.

1. Install: nothing for the method and results documents. To run the engine plugin, install its
   dependencies with `pip install -r plugins/hopper/engine/requirements.txt`.
2. Copy `.env.example` to `.env` and set `HOPPER_HOME` (optional; the engine plugin's working folder).
   Relative values are taken from the repository root.
3. Check the setup: `python scripts/check_setup.py` prints `OK <name>` or `MISSING <name>: <how to fix>`
   for each variable and exits 1 if a required one is missing.

Paths are resolved in one module, `paths.py`: command-line option, environment variable, `.env`,
`portable_paths.toml`, then a default inside the repository.
