> **Provenance**: verbatim internal scorecard (FROZEN_CHAMPIONS); absolute paths normalized to
> `<internal path>`; workspace corpus identifiers genericized; referenced raw run artifacts are not
> shipped with this repository. Source of record: FROZEN_CHAMPIONS.md.

# Hopper Line — Frozen Champions (Assembly-Line Battery, 2026-05-23; **+Compose-Tier 2026-05-26**)

> **2026-06-13 — RESEARCH PROGRAM CLOSED; FINAL config frozen, full-corpus bake-off PASSED.**
> The English Extraction Engine is production-ready. Final config = shipped Mode-C champions + the six
> 2026-06-12 SHIP adoptions + dots.mocr-gguf escalation. Full-corpus bake-off (17 strata, ~3.4k rows,
> 5.7 h): **zero regressions** — historical news 0.0093 CER (n=600), financial tables 0.717 TEDS (n=600),
> scientific 0.648 (n=400), title pages 0.1443, charts confirmed (REAP 0.335 real_v2 / 0.723 ChartBench).
> Config sweeps THIS round all refuted (`-ub` explicit −22% speed no gain; f16 mmproj no gain; image-max-tokens
> 2048 no gain). Scorecard: `FINAL_BAKEOFF_SCORECARD.md`. Routing table: `DEFINITIVE_ROUTING_TABLE_20260612.md`.
> Next = pilot batch (user corpus pick) → huge-batch production.
> Non-blocking residuals: equations_unimer re-score, e2e-gold CER normalization. DiffusionGemma evaluated → PASS
> (doc benchmark 2× worse than Gemma 4). llama.cpp b9247 held (already has every needed merge).
>
> **2026-06-13 — EVALUATION SUITE CLOSE-OUT (English + general content).** Both residuals RESOLVED and the
> in-scope candidate upgrades adjudicated — capstone `EVALUATION_SUITE_COMPLETE.md`
> (evidence: `EVAL_CLOSEOUT_FINDINGS.md`). **No production default changed; switches handed to the user.**
> Decisions: (1) **equations_unimer** CSV reconstructed + 60-eq confirmation sample — Chandra printed champion
> HELD (im2latex 0.667). (2) **e2e CER** `strip_markdown` scorer added (default-OFF); omnidoc_v17 residual is
> gold-coverage/reading-order, NOT markdown — clean-text champion unaffected. (3) **NCSE** mean is a small-crop
> artifact; median 0.0080 true; dots.ocr holds. (4) **Charts B4** — REAP `charts_scanned` 0.394 vs Granite 0.447
> (+13% scanned-synthetic) but TIE on real UB-PMC → **HOLD REAP** (Granite challenger; `chart_model` switch to user).
> (5) **Handwritten equations B5** — Uni-MuMER 0.752 vs Chandra 0.520 (+45%) → `equation_handwritten`→Uni-MuMER
> route wired in `dispatch.py` **default-OFF/fail-safe** (kept off: Uni-MuMER loses on PRINTED; enable per
> handwritten-math corpus). Validated end-to-end by composition (routing live; native tier proven by the Nemotron
> smoke; Uni-MuMER infer proven by the B5 race). (6) **Reading order B6** — XY-Cut++ +89% reproduced and
> **ENACTED 2026-06-13: `DEFAULT_READING_ORDER` flipped to `xycut_pp`** (classic one knob away; `readorder_0041`
> accepted; integration smoke + 10 xycut tests green). De-scoped (unchanged): modern Cyrillic, Arabic.


## Compose-Tier Champions — Renamer V2 multi-model panel (2026-05-26)

The renamer V2 pipeline extends the OCR-tier champions below with a **3-model compose consensus**
running on its own compose port **8088** (separate from the engine's port 8090 ModelServer). Used to
convert extracted text + VLM title-page reads into `[YYYY] Author - Title` filenames with
empirical-confidence calibration.

| Stage | Champion | Provenance | Confidence |
|---|---|---|---|
| **Lead composer** | **Qwen3-32B-Q4_K_M** | 14-iter production tuning (`GPU_NAMING_PROGRESS.md`); thinking-off; restart-every-200; ctx-16384 | production-validated |
| **Cross-check composer** | **gemma-4-31B-it-Q4_K_M** | Different lineage (Gemma 4); same prompt; provides agreement signal for empirical confidence | calibration-validated |
| **Tertiary composer** | **Qwen3-Coder-30B-A3B-Q4_K_M** | Different architecture (sparse MoE); third vote for consensus | calibration-validated |
| **Empirical confidence formula** | `0.30·year_agree + 0.30·author_agree + 0.40·mean_title_jaccard` | Voting + token-Jaccard; Wave-2 #9 OCR pattern transfer (r=-0.806) — weaker for renamer (corpus-skew dependent) but unanimous-agreement subset still essentially certain | proxy-validated |
| **Compose port** | **8088** | Distinct from engine's 8090 to permit sequential coexistence (NOT concurrent; one GPU) | discipline-enforced |

**Validation on 30-PDF calibration**: 80 % (Qwen3-32B alone) → 87 % (3-model consensus) → **93 % (3-model + GLM-OCR VLM)**. Methods-library whole-corpus (508 books): 86 % strong consensus. A low-confidence queue subset (235 docs): 20 % production-ready (real title + emp_conf ≥ 0.7).

**Frozen config (gpu_compose.py post-Iter-15)**: `enable_thinking:false`, restart server every 200 requests, ctx-size 16384, parallel 4, `GENERIC_PREFIXES = {"deep dive","working paper","research note","policy brief","staff report","discussion paper","report","occasional paper","white paper","issue brief","note","brief"}` (smart title-trim).

**Full measured record for the renamer panel**: `RENAMER_PANEL.md` (this repo).

---

## OCR / extraction champions (engine; unchanged from 2026-05-23)

The defaults below are baked into `hopperline/config.py` (`PipelineConfig`), so a bare

    python -m hopperline run <folder>

runs the best pipeline the battery found. Every field is overridable by a JSON
`--config` or a CLI flag. This file records WHAT was frozen, WHY, and the caveats.

## The frozen pipeline

| Stage | Champion | Provenance | Confidence |
|-------|----------|-----------|------------|
| **Pipeline mode** | **C** — cheap-default + gate-escalate | B5 mode race (`B5_MODE_RACE.md`): C == A on clean pages (gate passed → no escalation) **plus** a recovery path; B fragments/degrades a strong whole-page OCR. | ref-free, directional |
| **Extractor (default)** | **dots.ocr** | B4 (`B4_EXTRACTOR_CHAMPIONS.md`): reliable, prompt-invariant, best EN tables (TEDS 1.0), clean on every script incl. Cyrillic. | gold-anchored (EN, thin) |
| **Escalation (mode C)** | **olmOCR-2-7B** | Dedicated OCR, RELIABLE 6/6, prompt-invariant; clean verbatim Cyrillic on the scanned 1882 Russian-register test pages. **Replaced Qwen3.6-VL-REAP (2026-05-23)**: Qwen is a general VLM that leaks chain-of-thought and, even with `enable_thinking:false`, produced an English *summary* instead of OCR on a scanned RU page — unsafe as a frozen recovery model. | reliability-based |
| **Figure describer** | **gemma-4-26B-A4B** | P-figure: thinking-off, rich structured descriptions, no loop (Qwen-REAP looped 23 min on describe). | validated functionally |
| **Born-digital** | PyMuPDF text layer (GPU bypass) | mode-invariant, exact. | solid |
| **Layout** | DocLayout-YOLO | default backend. PP-DocLayout now WORKS (B2, isolated-venv subprocess bridge) and emits a richer region set incl. a dedicated `formula` class, but did NOT make Mode B beat mode C on the scanned-RU corpus — see caveat #4. Invoke the alternative with `--layout-backend ppdoclayout` (or `process_folder(..., layout_backend="ppdoclayout")`). | provisional |

## CLI

    python -m hopperline run <folder>                 # frozen champions (mode C + dots.ocr + gemma)
    python -m hopperline run <folder> --cpu           # GPU-free: born-digital only
    python -m hopperline run <folder> --no-describe    # skip figure pass
    python -m hopperline run <folder> --pipeline-mode A   # simplest/fastest (no gate)
    python -m hopperline run <folder> --extractor-model olmOCR-2-7B   # override

Verified 2026-05-23: bare run on the 2-doc corpus → pipeline C, dots.ocr resident
(1 load), gemma describe pass (3/3 figures described), born-digital bypassed, 11 blocks.

## Caveats / what is NOT yet settled (most need the user)

1. **Accuracy gold — MUCH improved 2026-05-31** (was "3 clean-English pages"). The English axis
   now rests on the **360-page v3 race slice + 150-page getomni end-to-end set** (see the gold
   registry `GOLD_REGISTRY.md`: 25 strata / 4,314 images). **Cyrillic gold
   now EXISTS** — 100 printed pre-1917 Russian pages (`nevmenandr/russian-old-orthography-ocr`, MIT,
   human-verified) — and the Cyrillic champion (dots.ocr) is now **gold-backed, not
   reliability-based** (CER 0.051; 2026-05-31 changelog). **Still thin:** modern + scanned-historical
   Cyrillic, **Swedish print** (only Swedish-registry records, needs a record-scorer), and **handwritten**
   (none — `Teklia/IAM-line` is the staging candidate). RU dense-numeric / handwritten gold must
   still not be fabricated.
2. **Mode C's escalation branch is VERIFIED (2026-05-23).** A forced-escalation test
   (escalation gate forced to fail on the sparse 1882 register title pages) exercised the escalate
   path. olmOCR-2-7B produced clean verbatim Cyrillic and replaced the cheap output only when
   genuinely better (page 0: 178ch recovered vs 122ch dots.ocr; page 1: kept dots.ocr — escalation
   not better, no regression). The earlier Qwen run leaked a 3503-char English summary; the
   **hardened guard** (below) now strips leaked `<think>` reasoning and rejects meta-commentary, and
   replaces only when the escalation passes the gate, breaks a loop, or recovers more real text —
   never merely on length.
3. **B4 routing flips — REVIEWED & PARTLY APPLIED (2026-05-23, user-approved).**
   `CHAMPION_MODELS["cyrillic"]` flipped **Qianfan-OCR → dots.ocr** (APPLIED — dots is the
   prompt-invariant default, handles Cyrillic, throughput run showed it/olmOCR carry RU pages;
   Qianfan was never gold-verified). `CHAMPION_MODELS["equation"]` **kept Chandra-OCR-2** — B4's
   proposed flip to Qwen-REAP (n=1) is **CONTRAINDICATED**: the Mode-C escalation test proved
   Qwen-REAP leaks chain-of-thought / emits summaries instead of verbatim output in this engine
   path, so equation regions would get prose, not LaTeX. Chandra-OCR-2 is a dedicated math OCR
   with no thinking leak. Revisit the equation choice only with equation gold. (Whether
   olmOCR-2-7B should replace dots.ocr as the *default* extractor for scanned-Cyrillic is still
   gold-gated — see #1.)
4. **Mode B (region router) STAYS DEFERRED — but the PP-DocLayout blocker is now resolved
   (B2, 2026-05-23).** PP-DocLayout_plus-L is installed in an ISOLATED venv
   (`<internal path>`, CPU paddlepaddle 3.3.1 + paddleocr 3.5.0) and
   wired as the `ppdoclayout` layout backend via an out-of-process subprocess bridge
   (`hopperline/assess/layout.py` → `<internal path>`). **Paddle is
   NEVER imported into the torch venv** (the training venv confirmed UNCHANGED: torch
   2.12.0.dev20260408+cu128 / numpy 2.4.4). PP-DocLayout emits a 23-class vocabulary incl. a
   dedicated **`formula`** class (mapped → Hopper `equation`), `table`, `chart`, `image`,
   `paragraph_title`, etc. — the equation-routing path to Chandra-OCR-2 is now structurally
   live (verified `formula→equation→CHAMPION_MODELS["equation"]`).
   **Re-race verdict (the scanned 1882 Russian register, 4 pp; ref-free):**
   - mode C + YOLO (champion): **7 coherent blocks** (3 large text 122/166/1316 ch reading
     as continuous prose, 1 table, 3 fig), 0 pending/error.
   - B-yolo: **30 blocks**, over-segmented — 4 EMPTY text blocks + one 8203-ch region
     swallowing the page + tiny 8-40 ch fragments; 1 `equation` (a YOLO `isolate_formula`
     FALSE POSITIVE on a non-math page).
   - B-ppdoc: **20 blocks** — strictly LESS fragmented than B-yolo (no empty blocks, no
     runaway region, 20 vs 30), but still chops the page into many short region-OCR
     fragments that lose reading flow vs mode C's whole-page coherence. **0 equations** —
     PP-DocLayout correctly found NO formula on these (genuinely non-math) RU pages, so the
     equation route didn't fire here (path is correct, just no math to route).
   **Conclusion:** PP-DocLayout fixes the *over-segmentation severity* and the *missing-
   equation-class* structural gaps, but on coherent scanned-PROSE Mode B's crop-per-region-
   then-reassemble approach is still inferior to mode C's whole-page OCR (which keeps prose
   continuous). Mode B may win on equation/table-DENSE pages where per-region routing to the
   math/table champion pays off — but that needs an equation/table-dense gold doc to prove
   (gated, same #1 gold gap). **Mode C stays the champion.** Use `--layout-backend ppdoclayout`
   if/when racing Mode B on math-dense material; it is the better layout backend for that path.
5. **dpi axis unraced.** Intake is md5-keyed and dpi-independent, so racing dpi needs
   per-dpi floors or a force-render flag (not yet built). Frozen at dpi 200.
6. **vLLM / PaddleOCR-VL tier (B6) — CLOSED: stay native (2026-05-23).** The vLLM-tier
   flagship **PaddleOCR-VL-1.5** (OmniDocBench SOTA) was already run on the full 177-page
   corpus via the `vllm` engine in Thunderdome v3. Ref-free comparison on the shared corpus:
   PaddleOCR-VL-1.5 (vllm) avg **38.5 s/page, repetition_rate 0.269 (WORST of all 11 models)**
   vs the native champion **dots.ocr 7.6 s/page, repetition 0.017 (BEST)** — i.e. the vLLM SOTA
   is ~5× slower and ~16× worse on repetition on our historical scanned corpus (it wins
   OmniDocBench's clean modern docs but degenerates on scanned Cyrillic). A fresh live vLLM
   bring-up was assessed: WSL2 + GPU passthrough WORK (RTX 5090 visible), but
   Docker is not installed and vLLM needs building from source for Blackwell sm_120 — high cost
   to re-confirm a clear verdict. **Decision: stay native; B6 closed, no live bring-up.**
7. **Language metadata**: scanned-doc language is backfilled from extracted text; pre-reform
   Russian vs Ukrainian is disambiguated by exclusive letters, but sparse OCR'd cover pages
   can still tilt uk>ru (immaterial — both route as Cyrillic).
8. **Native-crop is a RESOLUTION tool, not a routing step (2026-05-31).** S2 found native-res crops
   help (CER 0.179→0.087) — but the Mode-B experiment found cropping a table *out of a page* HURTS
   (dots.ocr TEDS 0.599→0.491): dense-table structure needs full-page context. Reconciliation:
   native-crop helps only when you ALREADY have the correct isolated region and just need
   resolution; it must NEVER be used as a segmentation/routing step on whole-page tables. Keep
   whole-page reads as the Mode-C default. (Prevents a future "crop tables for resolution" regression.)

## Throughput / VRAM (champion pipeline, 2026-05-23)

Measured on the full corpus (6-page scanned RU + born-digital):
- **VRAM peak 20,577 MiB / 32,607 (63%)** — peak during the gemma-4-26B describer.
  One model resident at a time (confirmed); ample headroom, no OOM risk.
- **Total wall 113 s** for 8 pages / 2 docs. ~80 s of that is one-time loading
  (19 s layout backend + 3 model loads: dots.ocr, olmOCR-2-7B, gemma). **Load
  overhead dominates small runs and amortizes at batch scale** — per-page OCR is a
  few seconds once a model is resident.
- **Born-digital is assess-bound** (8.3 s / 2 pages = DocLayout-YOLO layout inference,
  not extraction — extraction is a GPU-free text-layer read).
- **Escalation fires on real content**: the 6-page scanned doc triggered 2 model loads
  (dots.ocr → olmOCR-2-7B); olmOCR ran 5 inferences and recovered 2 tables. So mode C's
  gate+escalate is exercised in normal operation, not just in the forced test.
- **OBSERVATION (CORRECTED 2026-05-23, see EVALUATION.md + gate fix below)**: the earlier
  read that dots.ocr "failed ~5/6 interior pages" was WRONG — those pages were extracted by
  dots.ocr as **faithful structured tables** (content in `cells`, mis-counted as empty). After
  the gate fix, on the 6-page doc dots.ocr correctly handles p1–p5 (text + rich tables, pre-
  reform orthography intact) and only the ONE page it genuinely fails (p6) escalates to olmOCR.
  Reading the actual words confirms **dots.ocr is the best default** for this corpus (faithful
  + structured); olmOCR modernizes orthography AND flattens tables → backstop only. olmOCR-as-
  default is NOT recommended. Gold would still let us put CER/TEDS numbers on it.

## Cascade Battery Verdict — English-reader research (2026-05-30)

The research program built a configurable **dynamic cascade** (router + draft-refine +
consensus-gate + reconciler over the v3 champions) and tested the 7-config frontier on the
360-page v3 gold (120 cer / 120 teds / 120 cdm), with a **live single-launch GPU pass** for
the real draft-conditioned 2-pass. It **reaffirms the Mode-C freeze** rather than overturning
it. Evidence: `CASCADE_FRONTIER_RESULTS.md` (offline 360),
`CASCADE_CONFIRM_RESULTS.md` (live 2-pass), `ROUTER_TEST_RESULTS.md`.

| Finding | Measurement | Production implication |
|---|---|---|
| **Draft-then-refine is dead cost** | live Qwen3-VL-8B refiner, 60 flagged regions, 21 guard-accepted corrections → **ΔCER 0.000, ΔTEDS +0.0002, ΔCDM 0.000** for **+1.05 GPU-s/page** | **Do NOT add a multimodal post-correction / refine stage.** The literature's <1% CER refine gain does not materialize on clean econ text; on tables it's a wash (some better, some worse) the guard can't adjudicate. |
| **Consensus gate only ever flags tables** | over 360 pages, 0 text + 0 equation regions escalated (CE δ < θ); all 60 flags were tables | A consensus-entropy *correction* gate adds no value for text/equations here. (Distinct from Mode-C's *escalation* gate, which is content-presence based and stays.) |
| **Equation consensus < single Chandra-OCR-2** | CDM 0.4688 (5-model vote) vs **0.4929** (single Chandra) | **Confirms keeping `CHAMPION_MODELS["equation"]` = Chandra-OCR-2, single** (caveat #3) — do NOT add equation voting. |
| **Table GLM-structure + cross-model cell-vote fusion** | the one fusion that earns its keep on TEDS | The candidate Mode-B win is **table/equation-DENSE pages only** — matches caveat #4. Still gold-gated. |
| **DocLayout-YOLO router segments real mixed pages** | 117/120 real full pages → multi-region typed inventories, sensible classes | Region-routing is *mechanically* viable, but raw head emits **duplicate boxes (no NMS)** → add IoU-dedup before any Mode-B production use. |

**Decision: Mode C stays champion; no production unfreeze.** The cascade was scored on
per-content-type crops, so it does **not** test multi-region prose *reassembly coherence* —
exactly where Mode B already lost to Mode C (caveat #4). The actionable deltas are all
*negative/confirmatory* (reject refine, reject equation voting, keep Chandra) plus one gated
positive (table-fusion for table-dense pages, needs dense gold + router NMS).

## Changelog

- **2026-06-12 (SHIPPED — English-Engine P7.2: six USER-APPROVED ship decisions integrated into production)** —
  Per `SHIP_REVIEW_20260612.md` (P7.1 user gate) + the English-Engine master
  plan P7.2. All six behind config flags in `hopperline/config.py` (`PipelineConfig`), each with a one-line
  rollback; every edited engine file snapshotted. GPU-FREE integration (code +
  unit tests only; the GPU regression slice runs separately). New ENGINE defaults (rollback in parentheses):
  1. **Historical/degraded-EN routing (#1).** dots.ocr stays the default text route (VERIFIED already-default —
     documented, not re-edited). The English-prose coverage-escalation model (gate-fail abstention/empty on EN
     prose) is now **`escalation_model_en="dots.mocr"`** (NEW degraded_en champion CER 0.0118 full-coverage),
     wired through the existing dual-runtime NATIVE tier (`engine/native_server.py` → `native_client._run_dotsmocr`;
     dots.mocr is already a registered `_RUNNERS` native model, so NO new native surface was needed). Language-
     guarded (English prose only). `mode_c._escalation_model_for`. ROLLBACK `escalation_model_en="olmOCR-2-7B"`.
  2. **Engine output-cap fix — THE LATENT BUG (#2/#7).** CONFIRMED: `engine/server.py` +
     `engine/native_server.py` default `infer(max_tokens=4096)` and `extract.py` never overrode it → EVERY
     production OCR/table read was silently truncated at 4096 output tokens (a 64k-char Census table cannot emit
     under that regardless of `-c`). FIX: region-aware caps on the work order (`schema.WorkOrder.max_tokens`),
     set in `dispatch.make_work_order` (TABLE routes → `max_tokens_table=24576`; everything else →
     `max_tokens_text=4096`) and forwarded by `extract.extract_vlm`. DEFAULT-SAFE: with the cfg keys absent,
     `max_tokens=None` → legacy no-override call → byte-identical 4096 server default. ROLLBACK
     `max_tokens_table=4096`.
  3. **Econ-table route — GLM big-ctx (#3, paired with #2).** `table_ctx_size=32768`: the structural (table)
     model GLM-OCR is launched with `-c 32768` on the table route (the `_SwapProvider` sizes ctx per server
     LAUNCH; every other model keeps the normal ctx). ROLLBACK `table_ctx_size=0`.
  4. **FIGDESC v2 on Qwen3-VL-8B (#3, user-picked champion).** `figdesc_v2=True`: the figure describer switches
     from gemma-4-26B-A4B free-prose to **Qwen3-VL-8B-Instruct** (NEW roster entry in `engine/config.py`, GGUF
     Q8_0 + mmproj on disk, `_IMT`+`_NO_THINK` Qwen-VL discipline) with the **FIGURE_DESC v2 schema prompt**
     (copied verbatim into `hopperline/prompts/figdesc_v2.txt`). Emits a structured JSON figure
     record into the figure block's `data` (axes/units/ranges/series/landmarks/
     trend, null-over-guess); the legacy prose `description` is kept populated (synthesized from
     trend_narrative+axes) for 4-artifact backward-compat. Grammar OFF per ship.
     `describe.describe_figure_v2`/`parse_figdesc_v2`/`figv2_to_prose`. ROLLBACK `figdesc_v2=False`
     (restores gemma + free-prose p06).
  5. **Throughput recipe (#4).** `parallel`/`ctx` already existed (`--parallel 4 --ctx 65536`); ADDED
     `restart_every_pages=100` (server-aging guard, mirrors the compose tier's restart-every-200),
     `ocr_greedy_seed=True`/`ocr_seed=42` (greedy+seed pinned on OCR — correct decode AND the diff-gate
     prerequisite), and `diff_gate_canary=True`/`diff_gate_every=50` (same-page-twice canary: every 50th page
     read twice + compared; a mismatch logs CRITICAL + sets `ModelServer.diff_gate_violation` but does NOT halt).
     Implemented as env-gated `engine.server.ModelServer` features (default-OFF env → byte-identical bare run;
     `cli.py` sets the env from `PipelineConfig`). ROLLBACK `restart_every_pages=0` / `ocr_greedy_seed=False` /
     `diff_gate_canary=False`.
  6. **TOC-triage pre-pass + C1 review queue (#5/#6).** `toc_triage.py` copied verbatim →
     `hopperline/assess/toc_triage.py`; in `dispatch.make_work_order`, when `toc_triage_enabled=True` (thr 0.5)
     and `is_toc_layout` fires on a TABLE-routed page, the page reroutes to the body-text (`default`) route
     (a TOC/leader-dot page reads as prose; the table reader collapses on it). CPU-only, fail-safe (image-gated,
     never raises into dispatch). `table_validate.py` ported → `hopperline/verify/table_crossfoot.py` +
     `build_review_queue()`: after assembly, `crossfoot_queue=True` cross-foots every emitted table CSV and
     appends ranked flags (by |delta|/|stated_total|) to the output review queue — SOFT flags, **NEVER**
     mutates extraction output, NOT a hard gate (13.7% gold-FP floor). ROLLBACK `toc_triage_enabled=False` /
     `crossfoot_queue=False`.
  **Tests (CPU, GPU-free):** all engine `__main__` smoke suites GREEN before AND after — dispatch (now +SHIP#2/#7
  + #5 assertions), extract, describe (legacy path unchanged), assemble, pipelines A/B/C (mode-C escalation),
  native_server `--check`. New figv2 parse/prose unit checks + a crossfoot end-to-end (flag a wrong-total table,
  prove CSVs unmutated) GREEN. A `--cpu` full-pipeline smoke ran the fixture end-to-end (born-digital bypass,
  assemble OK, `n_crossfoot_flags`+`review_queue` in the manifest, restart-every-100 line printed). The standing
  GPU `regression_slice.py` + a 2-doc full-pipeline GPU smoke are deferred to the orchestrator.
- **2026-06-11 (English-Engine megaplan wave 1 — historical-EN axes opened + measured; NO production flips, all SHIP-gated)** —
  Per `ENGLISH_ENGINE_MASTER_PLAN_20260611.md`. Gold corpus 25→**67 strata /
  8,678 rows** (BLN600 600 human-GT 19c newspapers, NCSE 358, ChartBench/ChartQA/CC-OCR/OCRBench-v2/M6Doc/
  OmniDoc-v1.7 slices, bespoke `tables_historical_econ` v1→v2→**v3**). Measured (LIVE, our gold):
  (1) **historical-EN newspapers: dots.ocr CER 0.0087** (n=120) ≫ GLM 0.0317-with-drops → the degraded-EN
  "GLM" routing does NOT extend to this stratum; recommended route: dots.ocr primary.
  (2) **dots.mocr (Mar-2026 dots successor, native): NEW degraded_en champion CER 0.0118** full-coverage
  (vs GLM 0.0380; fixes old dots abstention) — but dots.ocr KEEPS the news crown (0.0152 vs 0.0087);
  dots.mocr = coverage-escalation candidate. GGUF unavailable; native ~3× slower.
  (3) **historical econ tables (bespoke Census gold v3): GLM-OCR TEDS 0.6018, cell-value recall 0.877**
  ≫ Nemotron 0.3056; needs `-c 32768` + client max_tokens ≥24k (truncation was a hidden confound — new
  `RACE_MAX_TOKENS` knob in http_client.py); pair with C1 cross-foot review queue in production.
  Rejections: FireRed-OCR-2B tables 0.7365 < GLM 0.8345; Qwen3-VL-2B-latex CDM 0.2032 < Chandra 0.493;
  DeepSeek-OCR-2 blocked (llama.cpp lacks `deepseekocr2` projector — user-gated upgrade).
  Infra: run_race.ps1 now parses `; ENV NAME=VALUE` launch-args directives (gemma/REAP/Qianfan rows were
  unraceable via the unified runner); MODEL_REGISTRY thinking-off JSON repaired. Gold-construction lesson
  (template for future bespoke gold): page-truth + band-cropping + render-side tripwire + span-aware refs
  (`gold/tables_historical_econ_v3/_PAIRING_POSTMORTEM.md`). Qualitative-audit protocol live:
  `QUALITATIVE_AUDIT_LOG.md` (2 audits drove both gold fixes).
  Evidence: `HISTORICAL_EN_GOLD_RESULTS_20260611.md`; CHAMPION_TABLE now 27 axes.
- **2026-06-05 (Step 6 — auto-spanning-table DETECTOR built, validated, wired default-OFF)** —
  Replaces G2's region-heuristic proxy (which the real-corpus benchmark showed fires **0×** on real econ
  tables — it routed on SIZE, not STRUCTURE) with a real CPU structure signal: `hopperline/assess/
  table_complexity.py` (`spanning_score`/`is_spanning`) crops the table region, strips ruling lines, and
  uses the **header/body column-contrast** (a colspan header shows fewer columns than the body grid).
  Validated on `nemotron_table_gold` (120 real HTML-labeled tables, 64 span/56 not): **F1 0.712 @thr 0.44
  (P 0.691, R 0.734)** — beats the region-heuristic AND the base rate. (First "boundary-crossing" signal
  FAILED — POS 0.363≈NEG 0.333; the header-contrast signal separates, gap +0.25.) Modest precision is
  acceptable because Nemotron ≥ GLM on BOTH table kinds (tie regular, win spanning) → a false positive
  costs only a swap, never quality → the detector is a swap-amortiser. Wired into `dispatch.py` behind
  `cfg['complex_table_detector']` (**default-OFF**, lazy cv2 import, fail-safe to GLM on any error;
  threshold via `complex_table_span_threshold`). E2E smoke: default→GLM-OCR(llama.cpp) byte-identical;
  detector+spanning→Nemotron-Parse(native). **NOT flipped — switch handed to user** (enable via
  `--config {"complex_table_route": true, "complex_table_detector": true}`). Record:
  `SPANNING_DETECTOR_RESULTS.md` + `validate_spanning_detector.py`.
- **2026-06-04 (G2 ENABLED in production — region-heuristic; dual-runtime native tier live)** —
  User-authorized enable of the difficulty-aware table route. **Production default now: complex/large EN
  tables → native Nemotron-Parse** (gold: spanning-table TEDS 0.637 > GLM-OCR 0.607, proven E2E); general
  EN tables stay GLM-OCR, Cyrillic tables stay dots. Scope = **region-heuristic** (`cli.py`:
  `complex_table_route=True` + `complex_table_by_region=True`, `min_regions=2`, `min_area_frac=0.5`,
  `complex_table_model=Nemotron-Parse` — all setdefault/overridable) so ONLY multi-region OR ≥50%-page
  tables go native, limiting the GGUF↔native cross-runtime swap cost. **Validated:** routing cases (large
  table→native, small→GLM, Cyrillic→dots, equation→Chandra, rollback→GLM all PASS) + a NO-`--config`
  full-pipeline smoke (a real spanning-table document: content_list model==Nemotron-Parse, VRAM clean).
  Infra this enables/required (all 2026-06-04): a **dual-runtime engine tier** (`engine/native_server.py` +
  a separate native worker venv, mirrors ModelServer), the **R1 Cyrillic default-route guard**, the **R2
  server.py PID-scoped `_kill()` + per-instance port + `_reap_proc` leak backstop** (coexistence + no-leak
  + regression PASS; rollback `HOPPER_LEGACY_KILL=1`), and the standing **regression_slice +
  challenger_gate**. Rollback the table route via `--config {"complex_table_route": false}`. Full record:
  `PIPELINE_BUILD_LEDGER.md` + `TABLES_SPANNING_RESULTS.md`.
- **2026-06-03 (Thunderdome 2026-06 — 5 open challengers raced on our gold; a charts winner found)** —
  Raced 5 fresh open-weight models against the frozen champions: **MinerU2.5✗** tables (TEDS 0.540 < dots
  0.559 < GLM 0.670), **gemma-4-E4B✗** charts (0.295 < REAP 0.422), **CHURRO✗** clean-Cyrillic (CER 0.163
  vs dots 0.051, but archaic-recall **0.956** leader → degraded-historical candidate), **Uni-MuMER✗**
  printed equations (CDM 0.326 < Chandra 0.493 → CROHME/handwritten-math candidate). **⭐ Granite-Vision-4.1
  WINS charts: RMS-F1 0.542 > REAP 0.422** (+28%, canonical scorer) → **promoted to chart-champion
  CANDIDATE**; the REAP→Granite swap is gated on (a) scanned-chart transfer (our chart gold is clean
  ChartX/PlotQA) and (b) native-runtime engine integration (Granite is transformers-native, not GGUF) —
  **REAP stays the shipping chart model until both clear.** **Nemotron-Parse-v1.2 (885M) ≈ TIES GLM-OCR on
  tables** (TEDS 0.672 ≈ 0.670, within noise) — a native co-leader at ~1/N the size (no GGUF table-break);
  NOT a swap (no margin), but the prime candidate for the spanning/hard-table axis when that gold is staged. Also: gemma-4-26B-A4B figure champion CONFIRMED
  multimodally operational on b9247 (#21402 inapplicable to our build/quant); gemma-4-12B multimodal needs
  a from-source llama.cpp build (gemma4uv projector, b9496, sm_120) — USER-GATED. Evidence:
  `MINERU/CHURRO/UNIMUMER/GRANITE/CHART_GOLDSCORE/GEMMA4_MULTIMODAL_FIT` result docs +
  `TRACKS_ABC_LEDGER.md`. No *shipping* champion changed; one gold-backed upgrade-in-waiting (Granite charts).
- **2026-06-03 (HL2-vs-frozen reconciliation — equation routing FIXED; tables adjudicated; MinerU2.5 rejected)** —
  The 2026-06-03 state-review (`STATE_OF_PROTOCOL_20260603.md`) tied out the
  shipping HL2 code against this file and found `config.py` had silently *superseded* it on
  the structural routes. Adjudicated + reconciled:
  - **Equations — FIXED (code change).** The HL2 dispatcher had `"equation"` in `_STRUCTURAL_ROUTES`, so
    equation regions resolved to `structural_model="GLM-OCR"`, never consulting `CHAMPION_MODELS["equation"]`.
    This contradicted the gold (single Chandra-OCR-2 CDM 0.4929 > 5-vote 0.4688) AND caveat #3 (equations
    need a math OCR, not a prose model), AND — because the equation route is chosen *before* the language
    test — silently sent **Cyrillic+equation pages to the Cyrillic-toxic GLM-OCR**. Removed `"equation"`
    from `_STRUCTURAL_ROUTES` (`dispatch.py`): equations now ALWAYS route to **Chandra-OCR-2** regardless of
    language. Verified on 6 routing cases (EN/Cyrillic × equation/table/prose); dispatch smoke green; no
    test regressed.
  - **Tables — ADJUDICATED CORRECT (doc was stale, not the code).** HL2 routes EN/Latin scanned tables to
    **GLM-OCR whole-page** (`structural_model`), which on the v3 table slice scores **TEDS 0.670 > dots.ocr
    0.559** — an evidence-backed improvement, and still whole-page (not region-routed, so the Mode-B "cropping
    hurts" verdict is respected). Cyrillic/non-English-Latin tables stay on **dots.ocr** via `_FAITHFUL_ROUTES`
    (Cyrillic-toxicity guard already in code). So the "tables = dots.ocr whole-page" line above is superseded
    for **English/Latin** tables by GLM-OCR; dots.ocr remains the Cyrillic/Latin-faithful table reader.
  - **Reading order — UNCHANGED (still gated).** Default stays classic `xy_cut`; XY-Cut++ (`xycut_pp`) remains
    opt-in pending the `readorder_0041` 1-column regression (READING_ORDER_RESULTS.md).
  - **MinerU2.5-Pro — RACED + REJECTED on tables.** TEDS 0.540 < dots 0.559 < GLM 0.670 (wins only
    `tables_hard`; ~10× slower). The "OmniDocBench SOTA fixes tables" claim does not transfer to our gold
    (PaddleOCR-VL lesson). No adoption. See `UNRACED_MODELS_RESULTS.md`.
  - **Residual risk logged:** the `default` (English/unknown-language *scanned* prose) route still → GLM-OCR;
    an unknown-language scan that is actually Cyrillic but failed language-ID would be exposed. Mitigated by
    the assessor's text-backfill + `doc_language` cfg hint; a language-detect-first guard is a future item.
- **2026-05-31 (Cyrillic shootout — gate UNBLOCKED + routing RULE logged)** — Staged real
  published gold (`nevmenandr/russian-old-orthography-ocr`, **MIT**, human-verified) = 100 printed
  pre-1917 Russian pages (all carry archaic letters) → no manual queue needed. Raced dots.ocr / GLM-OCR
  / olmOCR-2-7B / Qianfan-OCR (single-launch, 0 zombies). **Verdict (FAIR-CER):** **dots.ocr 0.051**
  ✅ champion · olmOCR-2-7B 0.106 · **GLM-OCR 0.167** ⚠️ · Qianfan 0.225. **GLM Cyrillic degradation
  CONFIRMED** (3.3× worse CER) and the mechanism is now measured: **archaic-letter recall — dots 0.92
  vs GLM 0.24** — GLM silently *modernises* ~76% of pre-reform letters (ѣ→е, і→и…), corrupting
  historical text; olmOCR faithful (0.84), Qianfan poor (0.39). No model over-inserts archaic forms
  (the ѡ/ѧ-insertion hypothesis is NOT the risk; **archaic LOSS is**). **RULE (gold-backed, replaces
  the tentative routing):** Cyrillic body text → **dots.ocr** (champion + orthography-faithful);
  **GLM-OCR structure-only, NEVER for Cyrillic content**; olmOCR-2-7B = Cyrillic escalation; Qianfan
  excluded for Cyrillic. Evidence: `CYRILLIC_SHOOTOUT_RESULTS.md`,
  `results_cyrillic/cyrillic_per_page.csv`, gold registry `GOLD_REGISTRY.md`.
- **2026-05-31 (S10 end-to-end full-page validation)** — Measured the frozen reader on 150 real
  getomni full pages (mixed formats/quality), the axis per-content gold couldn't see. dots.ocr vs
  olmOCR-2-7B (single-launch). **dots.ocr is the better whole-page TEXT reader on every quality tier**
  (CER 0.13/0.27/0.30 HIGH/LOW/PHOTO vs olmOCR 0.22/0.31/0.34) → confirms dots as the Mode-C text
  default end-to-end. **olmOCR reads in-situ TABLES better** (TEDS +0.04–0.10) but at a text cost — a
  table-leaning tradeoff, NOT a uniform upgrade, so keep it as the *gated* content-failure escalation,
  never a blanket whole-page swap. **No config change warranted; Mode C confirmed end-to-end.**
  Evidence: `E2E_VALIDATION_RESULTS.md`, `results_e2e/e2e_per_page.csv`.
- **2026-05-31 (Mode-B table-dense experiment — CLOSED)** — Ran the one gated positive from the
  2026-05-30 entry: does region-routing + table-fusion beat whole-page Mode C on **table-dense**
  pages? Built router NMS (`layout_router` IoU+containment dedup, 9 unit tests), staged a
  table-dense gold set (66 table-heavy getomni pages, 28 single-table subset cropped), an
  end-to-end table+text scorer (`score_endtoend.py`), and a single-launch 5-model serial race
  (196 inferences, 0 errors). **Verdict: Mode C wins** — dots.ocr @ whole
  page **TEDS 0.599** vs Mode B (fusion @ router-crop) **0.564** (Δ −0.034; B wins 8/28).
  Key cause: **cropping HURTS the table reader** (dots 0.599→0.491 on crop) — dense-table
  structure needs full-page context; fusion still helps *given the same input* (0.564 > GLM-crop
  0.538) but can't recover the lost context. **No table-dense routing profile warranted; Mode C
  stays the table reader.** Evidence: `CASCADE_MODEB_RESULTS.md`,
  `results_modeb/modeb_per_page.csv`. Router NMS is kept (a correctness improvement regardless).
- **2026-05-30 (cascade battery)** — Logged the English-reader cascade verdict above.
  Net: reaffirms Mode C; **rejects draft-refine** (measured ≈0 gain for +1.05 GPU-s/page via a
  live single-launch Qwen3-VL-8B 2-pass) and **equation voting** (single Chandra-OCR-2 beats the
  5-model CDM consensus 0.4929 vs 0.4688); confirms `CHAMPION_MODELS["equation"]=Chandra-OCR-2`.
  Gated next experiment: table-fusion / region-routing for table-dense pages only (needs dense
  gold + a router NMS/dedup pass). No production code changed.
- **2026-05-23 (gate fix + qualitative read)** — Fixed a Mode-C gate defect: a TRULY empty
  table/equation block (no cells/html/text) used to count as "content" and pass the gate, so a
  genuinely-failed page never escalated. `gate_blocks` now uses `_block_has_content` so only
  content-bearing structural blocks count; verified the 6-page RU doc now escalates the one
  page dots.ocr genuinely fails (p6 → olmOCR, 698 chars) while keeping the real table pages
  (p4/p5). Read all strategy outputs against the page images (`REVIEW/EVALUATION.md`):
  **dots.ocr is the best default** (faithful pre-reform orthography + structures TOC pages as
  clean `entry|page#` tables); olmOCR modernizes spelling AND flattens tables (backstop only);
  Mode B garbles/drops/empties — rejected for this corpus. Corrected an earlier mis-read that
  dots.ocr left dense pages empty (it had extracted them as tables; the dump showed only `text`).
- **2026-05-23 (B2)** — **PP-DocLayout backend now WORKING** via isolated-venv subprocess
  bridge. Installed CPU paddlepaddle 3.3.1 + paddleocr 3.5.0 into a NEW isolated
  venv (NOT the torch venv — paddle would have downgraded numpy 2.4.4→2.3.5 and
  pinned opencv; the torch venv was verified UNCHANGED before and after). Implemented the
  `ppdoclayout` layout backend (`hopperline/assess/layout.py`) as a drop-in matching the
  `LayoutBackend`/`Region` contract; it shells out to a worker script under the paddle venv
  (paddle never imported in the torch process) and maps PP-DocLayout's
  23-class vocab onto `CONTENT_TYPES` (incl. `formula→equation`, the unlock for Mode B's
  equation routing). Model cached at `<internal path>`.
  oneDNN disabled in the worker (`enable_mkldnn=False`) to dodge paddle 3.3.1's PIR
  `ConvertPirAttribute2RuntimeAttribute` crash on Windows. Re-raced Mode B vs mode C: PP-DocLayout
  reduces over-segmentation (20 vs 30 blocks, 0 empty vs 4) but Mode B still loses to mode C's
  whole-page coherence on scanned prose — **Mode C stays champion, Mode B stays deferred**
  pending an equation/table-dense gold doc. Subprocess overhead ~3-5 s warm / ~20 s cold per
  page (per-call worker; a persistent daemon would amortize for production throughput).
- **2026-05-23** — Mode-C escalation model changed **Qwen3.6-VL-REAP → olmOCR-2-7B**: Qwen
  leaked chain-of-thought / emitted English summaries instead of verbatim OCR even with
  `enable_thinking:false` (now set in its roster entry, which does stop the `<think>` leak);
  olmOCR-2-7B (dedicated OCR, reliable, prompt-invariant) gives clean Cyrillic. Hardened the
  Mode-C replacement guard: strips leaked `<think>` reasoning, rejects meta-commentary /
  refusals, and replaces the cheap output only when the escalation is genuinely better (gate
  pass / loop broken / more real text recovered) rather than merely longer. Escalation branch
  verified on the scanned 1882 register doc.
