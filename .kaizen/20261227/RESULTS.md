# hopper-line · Second Kaizen review

Reviewed `496952f81344dec2c6a833b02cbc470770d5294b` on `kaizen/2026-12-26`. The first review logged **STATIC** for its selected check. This review records **PASS** for the scope below.

## Evidence

11 offline tests passed. The opt-in intake cache reuses reviewed images for the same source, DPI and extractor. Renames, crop changes and extractor revisions get separate roots. XY-Cut++ read repeated headers and columns in the labelled order.

## Discriminating controls

A renamed byte-identical copy first inherited the old source name. Tampered source names, paths and MD5 fields initially passed. All four cases now behave correctly. Corrupted images, incomplete renders and DPI conflicts were rejected without rewriting reviews. Frozen classic XY-Cut still reads the header fixture row-first.

## Reproduction

Run from a clean temporary checkout with the stated dependencies. Preserve the original inputs and earlier review records.

```sh
python3 .kaizen/20261227/test_pages.py
```

## Open scope

Requires PyMuPDF. Cache scope is intake images and manifests. Caller supplies the versioned extractor label. No VLM inference or historical accuracy claims. A failed fill needs inspection or a fresh root.

This is a scoped engineering check. The original data, application, device and release gates still apply. No metric limit was relaxed.

This is an experimental source change. The plugin differs from the frozen release and needs upstream regeneration and certification before packaging. Keep existing release digests intact.
