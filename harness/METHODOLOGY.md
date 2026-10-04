> **Provenance**: distilled from the internal race-harness README and its eight methodology
> notes; absolute paths normalized to `<internal path>`; internal note filenames kept as bare
> record pointers. Companion to [results/GOLD_AND_HARNESS_METHODOLOGY.md](../results/GOLD_AND_HARNESS_METHODOLOGY.md)
> (gold construction, scoring, audit) and [results/METRICS.md](../results/METRICS.md) (metric definitions).

# Harness Methodology — how a race is run

How races are run and scored. Metric definitions (CER, fair-CER, TEDS/TEDS-S,
CDM, chart series RMS-F1) live in `METRICS.md` — not restated here. Record
pointers (internal notes, bare filenames): `launch_commands.md`,
`PARSE_TUNING_NOTES.md`, `CE_FUSION_NOTES.md`, `POST_CORRECTION_PREP.md`,
`WAVE2_HARNESS_PREP.md`, `NATIVE_RUNTIME_SETUP.md`, `CHART_RACE_PREP.md`,
`CASCADE_HARNESS_NOTES.md`, `EVAL_CLOSEOUT_FINDINGS.md`,
`QUALITATIVE_AUDIT_LOG.md`.

## Race harness

**Build code never touches the GPU.** The race runner queries an already-running
inference-server endpoint (or a mock); it never starts a server, and the CPU build
path never imports the GPU stack. All model calls flow through one injectable
client contract — `client(endpoint, image, prompt, **opts) -> (text, latency_s)` —
with three implementations: a **mock** client (canned dry-run outputs), an
**http** client (the running server), and a **native** client (in-process
transformers model, lazy process-global singleton; importing the module does zero
GPU work). The only models the CPU path runs directly are CPU helpers: an ONNX
layout router and an OpenCV image-quality probe.

**Single-launch discipline.** Motivation: the 12-zombie incident — twelve stacked
inference-server and engine Pythons left by unattended earlier runs (December
2025), which made this discipline absolute. One GPU process tree at a time on the
32 GB card; every launch binds the same port, so co-residency is impossible by
construction. Before *every* launch a three-part preflight must pass — all three
checks: (1) GPU idle (VRAM used < ~3 GB), (2) no server process alive, (3) no
orphaned engine Pythons. After launch, wait for `/health` to return 200 before
racing. After racing, reap **only the PID you launched** — never blanket-kill the
server binary — then confirm the process list is empty and re-preflight before the
next model. The native client mirrors the preflight in code and refuses to allocate
VRAM when it fails (it once refused a smoke while an unrelated job held the GPU).

**Serial, human-driven shootouts.** Real races are driven by a human, one model at a
time: preflight → launch → race (`--client http --models <model> --append`) →
PID-scoped kill → preflight → next model; a routing-decision pass runs afterwards.
Serial for two reasons: **attribution** (each appended column is exactly one
model's run, no cross-contamination) and **VRAM** (one resident VLM at a time).
A self-cleaning runner script encodes the same loop.

**Dry-runs and smokes.** Mock-client races run on synthetic fixtures explicitly
labeled synthetic, never real gold; real verdicts require real verified gold.
Chart-wiring validation ran this way: 120/120 rows scored, 0 errors, all 1.0 —
gold-as-output sanity proving the path, not the model. The native client adds a
dry import check and a preflight-guarded one-image smoke.

**Per-run artifacts.** Each race writes a per-cell results CSV, raw per-model
outputs, a routing recommendation, and archaic-letter-insertion tallies (the Cyrillic
insertion canary, by model). Saved raw outputs enable offline re-scoring without
re-inference; each results row records the full config (model, prompt id, sampling,
context, image settings), so selection is over model × prompt.

## Transferable rules

1. **Harness code never launches models.** It queries running endpoints through
   injectable clients; launching is a separate, human-supervised step.
2. **One resident GPU process tree at a time.** Three-check preflight before every
   launch; verify the process is dead before the next launch.
3. **Reap only the PID you launched — never blanket-kill.** Wait for a health
   check (HTTP 200) before racing; set UTF-8 env vars — OCR output is not ASCII.
4. **Dry-runs are wiring checks, not measurements** — synthetic-labeled fixtures,
   gold-as-output ~1.0 sanity; real verdicts need real verified gold.
5. **Save raw outputs; re-score offline.** A score is a property of (output,
   parser, scorer, gold) — improve parsing and re-apply with no re-inference.
6. **Normalize both sides identically and parse format-agnostically**, or you
   under-measure models whose output format differs from the incumbent's.
7. **Guard your aggregates.** Flag reading-order/length-mismatch rows (keep in the
   CSV, exclude from the trusted mean), match the metric to the gold's shape, prefer
   the median when crop or coverage artifacts inflate the mean.
8. **Manually read best/worst rows with a faithfulness rubric.** A floor breach
   holds the batch — read-audits catch gold defects aggregates hide.
9. **Record negative results; hand production flips to the user.** Nothing ships
   silently; refuted hypotheses go in the log so they are not re-litigated.
