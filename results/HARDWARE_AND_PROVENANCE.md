> **Provenance**: distilled from internal provenance records (cloud-era session catalog, RTX-5090
> runtime guide, cost model, Phase-A research findings, Arabic race card, benchmark summary);
> absolute paths normalized to `<internal path>`; internal project and corpus identifiers
> genericized; raw run artifacts are not shipped with this repository. Sources of record:
> GRACE_SESSION_CATALOG.md, RTX_5090_VLM_GUIDE.md, COST_MODEL_20260612.md,
> GPU_RESEARCH_PHASE_A_FINDINGS_20260528.md, ARABIC_OCR_RACE_CARD.md.

# Hardware and Provenance — how the champions were chosen, and on what iron

The routing table in [method/ROUTING.md](../method/ROUTING.md) did not appear from nowhere. This
file records the **era history** (cloud benchmarking → the local-GPU transition), the **hardware
reality** of running multi-model VLM inference on one consumer RTX 5090, the **cost model** that
motivates local-first, and the two **language-axis findings** that shaped routing. Every dated
claim carries its date; every cost figure carries a MEASURED or ESTIMATED label (the internal cost
model's discipline, kept verbatim here).

## 1. Timeline

| Window | Era | What happened | Evidence anchor |
|---|---|---|---|
| 2026-01-11 → 01-31 | **Cloud benchmarking** (rented VMs) | 7 VM sessions, ~$270+ total; 4→44 models per session; first champions picked | session catalog (below) |
| 2026-05-13 | **RTX 5090 bring-up research** | Driver/CUDA/PyTorch compatibility matrix for sm_120 Blackwell; framework comparison | RTX-5090 guide (§2) |
| 2026-05-28 | **Phase-A deep research** | Model×runtime matrix; the Cyrillic finding that reshaped routing | Phase-A findings (§4) |
| 2026-05-31 | **Local transition complete** | Production extraction moves to the local 5090; cloud era closes | program records |
| 2026-05-23 → 06-13 | **The local research program** | Gold construction, races, freeze, full-corpus bake-off — the record this repo already ships | FROZEN_CHAMPIONS.md et al. |
| 2026-07-19 → 08-04 | **Challenger campaign** | All challengers rejected; champions hold | CHALLENGER_CAMPAIGN_2026H2.md |
| 2026-08-30 → 09-10 | **Production hardening** | N3 seam closure, escalation bake-off, table-layer experiments (incl. honest rejects) | ESCALATION_BAKEOFF_2026-08-30.md, ROUTING.md changelog |

## 2. The cloud era (2026-01) — where the first champions came from

Seven rented-VM sessions (RunPod/Lambda, A100/H100/RTX-3090 class), ~$270+ total spend, before
any local GPU existed:

| # | GPU | Purpose | Est. cost | Champion found |
|---|---|---|---|---|
| 1 | 2× RTX 3090 | First VLM benchmark (4 models) | ~$15 | InternVL2.5-8B (96.7% success, 3.4 s/image, 0% hallucination, n=40 pages) |
| 2 | A100-80GB | Production extraction, 399-page economics monograph | $14.36 | Qwen2.5-VL-72B-AWQ (100% success, 7.6 h; 148 tables, 1,473 equations, 62 figures) |
| 3 | A100-40GB | Model survey | ~$5 | olmOCR-7B identified as primary OCR |
| 4 | H100-80GB | "Thunderdome" race, 16 models | ~$120 | olmOCR-7B confirmed (96% win rate; 12 complete / 4 partial / 4 failed of 16) |
| 5 | H100-80GB | Mega-benchmark, 44 models | ~$80 | Qwen family 100% success across tests; DeepSeek-VL2 failed to run |
| 6 | H100-80GB | Overnight chunk run for the cloud agent-reading pipeline (a separate system — see the boundary note in HL2_PROTOCOL §0), 429 chunks | ~$31 | (capacity run, not a race) |
| 7 | A100-80GB | Swedish historical registry corpus (1926 Stockholm tax register; 100 images, 28 ground-truth) | — | Qwen2.5-VL-32B 96.8% vs olmOCR-7B 87.4% |

**Why this era matters to the method**: the first champion selections (olmOCR lineage,
Qwen-VL lineage) were made under rental constraints — small n, expensive hours — which is exactly
why the local era could afford proper gold construction and full races. The cloud numbers above
are session-level records, not gold-backed CER/TEDS; treat them as directional history.

## 3. The RTX 5090 reality (sm_120 Blackwell) — measured traps

One consumer GPU (32 GB GDDR7, sm_120, ~2 TB/s) runs the whole engine. The compatibility matrix
was learned the hard way (2026-05, RunPod + web research):

- **PyTorch cu130 + driver 570 = CUDA unavailable.** PyTorch built for CUDA 13.0 needs driver
  575+; on a 570 driver use the cu128 build.
- **PyTorch 2.6 cu124 sees the GPU but cannot compute** — `CUDA available: True`, then a crash on
  any kernel launch (sm_120 unsupported).
- **Nightly cu128 is the sweet spot for driver 570**: sm_120 support and matching driver
  capability.
- **Flash-Attention 3 is broken on sm_120** — force FA2.
- **vLLM has no prebuilt sm_120 wheels** — build from source with
  `TORCH_CUDA_ARCH_LIST='12.0+PTX'` (this is why the engine's native/llama.cpp tier won: see
  FROZEN_CHAMPIONS caveat #6, the vLLM-vs-native verdict).
- **Batching is the single biggest HF-transformers optimization**: a 1B model went 28% → 93% GPU
  utilization and 138 s → 15.6 s per image at batch 8 (n = benchmark corpus) — but batching helps
  less as models grow (compute-bound at 8B+).
- **Token budgets truncate silently**: 4096 output tokens truncated ~25% of dense record pages in
  the measured corpus; 8192 recovered 91 vs 60 records (+52%, zero truncation). (The same lesson
  resurfaced post-freeze as the 2048-token native-tier table truncation — ROUTING.md changelog.)
- **VRAM exhaustion + zombie servers are the operational failure mode**: oversized images
  (>100 MP decompression-bomb architectural maps) hang VLM servers; a naive retry loop
  accumulated 10 hung server instances holding reserved VRAM (31.8/32.6 GB). Countermeasures now
  baked into operating discipline: strict single-launch process cleanup between batches, and
  downsample/tile above ~89 MP before inference.
- **Model-specific quirks matter at the adapter level** (one example: one "full" repo turned out
  to ship only a LoRA adapter — the merged GGUF had to be sourced separately). Verify what you
  actually downloaded before racing it.

## 4. The Phase-A finding that reshaped routing (2026-05-28)

A deep-research pass (model×runtime matrix over ~23 candidate models) produced the single
highest-leverage finding of the program:

> **GLM-OCR scores 26.2% on Cyrillic** (GlotOCR Bench Acc@5; dots.ocr 86.0, Qwen3-VL-8B 79.0) —
> while GLM-OCR was then the champion for scanned/degraded regions. On Cyrillic corpora this was
> **silent quality degradation**.

The consequence — route Cyrillic to dots.ocr, never GLM-OCR for Cyrillic text emission — was
confirmed by the 2026-05-31 Cyrillic shootout on 100 real printed pre-1917 Russian pages (dots.ocr
CER 0.051 vs GLM-OCR 0.167, and the mechanism measured: archaic-letter recall 0.92 vs 0.24 —
GLM-OCR silently modernizes ~76% of pre-reform letters). That rule now lives in
FROZEN_CHAMPIONS.md and the routing table. The same pass also established that the entire
next-generation OCR roster was runnable **that day** on the frozen llama.cpp/GGUF stack — no new
infrastructure — which is why the local program could race properly.

## 5. Cost model — local vs cloud (2026-06-12, MEASURED/ESTIMATED discipline)

Every number below is labeled. MEASURED = cited artifact; ESTIMATED = method shown.

| Path | $/1k pages | Basis |
|---|---|---|
| Local, text-only (electricity) | **$0.08–0.21** | MEASURED throughput (25.32 p/min fresh at -np4; n=48 pp; 0 errors) + ESTIMATED power (575 W TDP × 70–90% + 150 W system, $0.15–0.25/kWh) |
| Local, full 4-artifact pipeline | **$0.21–0.94** | MEASURED small-n full-pipeline run (8 pp, 113 s wall, ~80 s one-time loads; peak VRAM 20.6/32.6 GB) → throughput RANGE 4–25 p/min + same power estimate |
| Local, incl. hardware amortization | $0.34–0.51 (text) · $0.85–2.2 (full) | + ESTIMATED $2,000 / 3 yr / 50% duty |
| Cloud agent-reading pipeline | **$6–30** (central ~$13) | ESTIMATED from architecture facts (10-page chunks; processor + validation model split; <18k output tokens/processor) + 2026-06 API rates; cross-checked against one real campaign datapoint ($2.5–3k for ~2,248 batches ≈ $11–13/1k) |

**Bottom line (as estimated then): local is ~30–300× cheaper on marginal cost, ~15–150× including
amortization; even the most pessimistic local case (~$2.2/1k) beat the most optimistic cloud case
(~$6/1k) by ~3×.** The honest gaps were stated with it: power was not wall-metered, full-pipeline
throughput was a range not a point, and no per-chunk cloud token telemetry existed. The deeper
point for a subscription-operated shop: a local engine sustaining ~20+ pages/min (~30k pages/day)
does not touch weekly cloud-model caps at all — it frees the subscription for work that genuinely
needs it.

## 6. Language axes beyond English (race cards, external evidence — clearly labeled)

These are **external benchmark results and researched race cards, not our gold races**; they are
recorded because they shaped scope decisions:

- **Printed Arabic — solvable with open weights; never raced locally (de-scoped 2026-06-11).**
  The researched roster: Qari-OCR v0.2.2.1 printed-CER **0.059** (accuracy champ), Katib 0.065,
  DIMI-Arabic-OCR-V2 0.112, AIN-7B 0.20 (MIT; KITAB-native anchor); stock Qwen2.5-VL-7B ≈1.2.
  Gold path if ever raced: KITAB-Bench printed subsets (1,278 images across 5 sub-sets) + the
  Apache-2.0 Qari v0.3 dataset (37k printed). Execution-recipe traps verified on HF 2026-06-19:
  the Qari "model repo" is a LoRA adapter only — use the merged GGUF; AIN ships full weights
  (native runner); two roster entries are adapter-only. Handwritten Arabic remains an open gap.
- **Modern Cyrillic** — page-level gold thin (directional word-crop result only: olmOCR-2-7B CER
  0.184); pre-reform Cyrillic IS frozen (dots.ocr 0.051, see §4).

## 7. Lineage note

`method/ROUTING.md` is the public form of the internal `DEFINITIVE_ROUTING_TABLE_20260612.md`
("the deliverable the program existed to produce": content × era → model → config → verifier →
escalation, every cell evidence-cited). The internal gold registry, race harness, and per-run
artifacts behind every cell are not shipped; their methodology is documented in
[GOLD_AND_HARNESS_METHODOLOGY.md](GOLD_AND_HARNESS_METHODOLOGY.md) and their aggregate verdicts in
the results files of this repository.
