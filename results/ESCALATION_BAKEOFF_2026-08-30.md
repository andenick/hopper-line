> **Provenance**: distilled from the internal decision memo (BAKEOFF_DECISION_2026-08-30); absolute
> paths normalized to `<internal path>`; source-document identifiers genericized to stratum
> descriptions; the raw per-page bench outputs are not shipped with this repository. Source of
> record: BAKEOFF_DECISION_2026-08-30.md.

# Escalation Bake-off — the terminal-empty rescue lane (2026-08-30)

**Question.** When the frozen pipeline leaves a page with no recoverable text (the
content-failure gate fires), which model should the **rescue lane** run? The frozen escalation
champion **olmOCR-2-7B** was challenged by two new open-weight readers,
**PaddleOCR-VL-1.6** and **Uni-MuMER-3B**, on a real production surface.

## Bench

- **Surface**: the 48 pages that a production archival campaign had left *terminal-empty* after
  the full pipeline (4 documents, mixed strata). This is a rescue-lane bench — every page here is
  a page the champions already failed to extract.
- **Bar**: page-chars > 120 from the assembled content list (i.e. the page came back with real
  text, not a stub).
- **Anchors**: 6 hand-verified anchor pages checked for verbatim fidelity (5/6 verified for the
  baseline; the sixth was a method-level unresolved inspection, not a fabrication).
- **Harness validity**: every scored run carries **100% per-block model attribution** (0-block
  runs are recorded as routing defects, not capability results). Attribution correctness was
  itself the subject of the N3 seam closure below — the earlier flag-swallowing defect class had
  mis-attributed blocks to the wrong model.

## Results

| Arm | Model | Bar (of 48) | Verdict |
|---|---|---|---|
| B2 (baseline) | **olmOCR-2-7B** (champion-override) | **48/48** | **Stands** — 0 fabrication, anchors 5/6 verified |
| Challenger | PaddleOCR-VL-1.6 (GGUF) | 46/48 | **Contender** — 2 pages short; strong on typed strata |
| Challenger | Uni-MuMER-3B | 19/48 | **Rejected** — collapses on cursive |

Per-stratum (the decisive stratum first):

| Stratum (pages) | olmOCR-2-7B | PaddleOCR-VL-1.6 | Uni-MuMER-3B |
|---|---|---|---|
| Heavily-annotated **cursive** book (25 pp) | **25/25** | 23/25 (missed 2) | 4/25 |
| Degraded typed lecture notes (9 pp) | **9/9** | **9/9** | 7/9 |
| Handout set (13 pp) | **13/13** | **13/13** | 7/13 |
| Single typed page (1 p) | 1/1 | 1/1 | 1/1 |

PaddleOCR-VL's p12 read on the lecture-notes stratum was 8.3k chars of coherent, page-aligned
prose with header numbers matching an independent OCR cross-check; on the cursive book it passed
anchors on the page where Uni-MuMER produced zero numeric overlap. It is a genuinely strong
reader — it simply did not beat 48/48.

## Decisions

1. **No change**: olmOCR-2-7B remains the production rescue-lane escalation. Nothing beat
   48/48 with verified anchors.
2. **PaddleOCR-VL-1.6 recorded as the first challenger to hold ≥95% of the baseline bar** while
   sweeping every typed stratum — a candidate for a *second-opinion* extractor cell (e.g. where
   olmOCR's read is thin, or as champion of a typed-degraded stratum). Proposed for wider-surface
   evaluation before any routing change; not adopted.
3. **Uni-MuMER-3B not adopted** for this lane: real typed-print reads, disqualifying
   cursive/annotation capability.
4. **DeepSeek-OCR-2** never benched (the GGUF route needs a llama.cpp PR branch); recorded for a
   possible fourth arm if that route matures.

## Cost / ops context

- PaddleOCR-VL-1.6-GGUF: ~0.9 GB main + ~0.9 GB mmproj — a smaller footprint than olmOCR-2-7B's.
- The full 4-document arm ran in ~53 min on the RTX 5090 alongside the normal pipeline dispatch
  (structural/chart/describer cells unchanged).

## Companion engine work — the N3 seam closure (2026-08-30/31)

This bench is also the closure test for a defect class that had silently swallowed routing
attribution. Closed in 4 measured layers: champion-model cells pinned from the extractor flag
(unit test with the arm-B floor as expected-red: 0 mis-attributed blocks) → dispatch keys pinned
(attribution 22% → measured on a post-mortem) → driver-landed deep routing layer (attribution
100% end-to-end on two independent arms: 495/495 and 975/975 blocks). Every number in the table
above is from the post-closure harness, where each block provably ran on its intended model.
