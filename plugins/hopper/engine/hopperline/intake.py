"""Hopper Line — INTAKE station (Station 1).

Turns raw PDFs on disk into the line's canonical starting state:

  * a content-addressed, stable ``doc_id`` (via the catalog),
  * one rendered page image per PDF page under
    ``Processing/<doc_id>/pages/p0001.png ...`` (rasterized by reusing the
    existing ``engine.ingest`` PyMuPDF path — not reinvented),
  * a quick *born-digital* scan (what fraction of pages carry a usable
    embedded text layer), and
  * a fully populated :class:`~hopperline.schema.DocManifest`, written to
    ``Processing/<doc_id>/manifest.json`` and registered in the catalog.

Designed for Windows + Cyrillic + ``[ ]``-bracketed filenames: every path is a
literal :class:`pathlib.Path`, never a glob string passed to a shell.
"""
from __future__ import annotations

import hashlib
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import fitz  # PyMuPDF

from hopperline.schema import DocManifest, dumps
from hopperline import catalog

# Reuse the engine's battle-tested rasterizer rather than reimplementing it.
from engine.ingest import ingest_pdf

# A page is considered to have a "healthy" text layer if PyMuPDF returns at
# least this many non-whitespace characters from its text extractor. Scanned
# pages typically return 0; digital-native pages return hundreds+.
_TEXT_LAYER_MIN_CHARS = 20


def compute_md5(pdf_path: str | Path, chunk: int = 1 << 20) -> str:
    """Return the hex md5 of a file, read in 1 MiB chunks (memory-safe)."""
    h = hashlib.md5()
    with Path(pdf_path).open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def born_digital_scan(doc: fitz.Document) -> tuple[float, list[bool]]:
    """Scan an open PDF for a usable embedded text layer.

    Returns ``(fraction, per_page)`` where ``fraction`` is the share of pages
    whose PyMuPDF text extraction yields at least ``_TEXT_LAYER_MIN_CHARS``
    non-whitespace characters, and ``per_page`` is the boolean verdict per page.
    A fraction near 0 means a scan that needs the VLM; near 1 means born-digital.
    """
    per_page: list[bool] = []
    for pno in range(doc.page_count):
        text = doc.load_page(pno).get_text("text")
        healthy = sum(not c.isspace() for c in text) >= _TEXT_LAYER_MIN_CHARS
        per_page.append(healthy)
    if not per_page:
        return 0.0, per_page
    fraction = sum(per_page) / len(per_page)
    return fraction, per_page


def intake_pdf(
    pdf_path: str | Path,
    processing_root: str | Path,
    dpi: int = 200,
) -> DocManifest:
    """Intake a single PDF into the processing tree and catalog.

    Steps: md5 -> stable doc_id (catalog) -> rasterize every page to
    ``Processing/<doc_id>/pages/pNNNN.png`` (via ``engine.ingest``) -> record
    geometry + born-digital fraction -> build and persist a ``DocManifest``
    (``manifest.json``) -> register the row in the catalog. Idempotent on md5:
    re-intaking the same bytes reuses the doc_id and refreshes all page images.
    Use a new processing root to change the requested DPI.

    Returns the populated :class:`DocManifest`.
    """
    pdf_path = Path(pdf_path)
    processing_root = Path(processing_root)
    if not pdf_path.is_file():
        raise FileNotFoundError(f"no such PDF: {pdf_path}")

    if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi <= 0:
        raise ValueError("DPI must be a positive integer")
    md5 = compute_md5(pdf_path)
    size_bytes = pdf_path.stat().st_size
    doc_id = catalog.next_doc_id(processing_root, md5)

    doc_dir = processing_root / "Processing" / doc_id
    pages_dir = doc_dir / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    # A changed render scale invalidates every downstream bounding box.
    # Keep previous results intact and require a fresh processing root.
    manifest_path = doc_dir / "manifest.json"
    if manifest_path.exists():
        previous = json.loads(manifest_path.read_text(encoding="utf-8"))
        if previous.get("stats", {}).get("dpi") != dpi:
            raise ValueError("Cached DPI differs. Use a separate processing root.")

    # Open once for geometry + born-digital scan.
    doc = fitz.open(pdf_path)
    try:
        page_count = doc.page_count
        born_fraction, per_page_textlayer = born_digital_scan(doc)
        page_geometry: list[dict] = []
        for pno in range(page_count):
            rect = doc.load_page(pno).rect
            page_geometry.append(
                {
                    "page_idx": pno,
                    "width_pt": round(rect.width, 2),
                    "height_pt": round(rect.height, 2),
                    "has_text_layer": per_page_textlayer[pno]
                    if pno < len(per_page_textlayer)
                    else False,
                }
            )
    finally:
        doc.close()

    # Validate every physical page number BEFORE publishing the manifest.
    # Lexicographic sorting fails after p9999, so order by the integer index.
    if not page_count:
        raise RuntimeError("Document has no pages")
    page_images: list[str] = []
    with tempfile.TemporaryDirectory(dir=doc_dir) as stage:
        chunks = ingest_pdf(pdf_path, out_dir=stage, dpi=dpi, chunk_size=10**9)
        rendered = sorted((n, src) for chunk in chunks for n, src in chunk.pages)
        if ([n for n, _ in rendered] != list(range(1, page_count + 1))
                or any(not src.is_file() for _, src in rendered)):
            raise RuntimeError("Incomplete page render. No new manifest was registered.")
        for n, src in rendered:
            dest = pages_dir / f"p{n:04d}.png"
            src.replace(dest)
            page_images.append(str(dest))

    manifest = DocManifest(
        doc_id=doc_id,
        source_name=pdf_path.name,
        md5=md5,
        page_count=page_count,
        date_in=datetime.now(timezone.utc).isoformat(),
        languages=[],                # filled by assess/language.py downstream
        classification="",           # filled downstream
        born_digital_fraction=round(born_fraction, 4),
        page_images=page_images,
        pipeline="",
        models_used={},
        status="PENDING",
        artifacts={"manifest": str(doc_dir / "manifest.json")},
        stats={
            "size_bytes": size_bytes,
            "dpi": dpi,
            "page_geometry": page_geometry,
            "n_pages_with_text_layer": sum(per_page_textlayer),
            "source_path": str(pdf_path),
        },
    )

    # Persist the manifest next to the page images.
    manifest_path.write_text(dumps(manifest), encoding="utf-8")

    # Register (idempotent on md5) in the catalog.
    catalog.add_document(processing_root, manifest)

    return manifest


def cached_intake_pdf(
    pdf_path: str | Path, cache_root: str | Path, *, extractor: str, dpi: int = 200,
) -> DocManifest:
    """Opt-in isolated intake cache. Existing intake_pdf always refreshes.

    Pass a versioned extractor/configuration label. Each key owns a separate
    processing root and catalog. Scope the key to the source path as well as
    the PDF bytes so a renamed copy never inherits another source's metadata.
    The digest covers page boxes and rotation. A failed or concurrent
    fill must be inspected or retried under a fresh root, never overwritten.
    This does not invoke or cache the downstream extractor itself.
    """
    if not isinstance(extractor, str) or not extractor.strip():
        raise ValueError("A versioned extractor label is required")
    if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi <= 0:
        raise ValueError("DPI must be a positive integer")

    def digest(path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1 << 20), b""):
                h.update(block)
        return h.hexdigest()

    source = Path(pdf_path).absolute()
    fingerprint = digest(source)
    identity = json.dumps(["intake-v2", str(source), fingerprint, dpi, fitz.VersionBind, extractor])
    key = hashlib.sha256(identity.encode()).hexdigest()
    root = Path(cache_root).resolve() / key
    receipt = root / "intake.json"
    try:
        root.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        if not receipt.is_file():
            raise ValueError("Incomplete intake cache. Inspect before retrying.")
        saved = json.loads(receipt.read_text(encoding="utf-8"))
        manifests = list((root / "Processing").glob("*/manifest.json"))
        if len(manifests) != 1:
            raise ValueError("Ambiguous or missing cache manifest")
        try:
            manifest = DocManifest(**json.loads(manifests[0].read_text(encoding="utf-8")))
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid intake cache manifest") from exc
        if (manifest.source_name != source.name or manifest.md5 != compute_md5(source) or
                not isinstance(manifest.stats, dict) or
                manifest.stats.get("source_path") != str(source) or
                manifest.doc_id != manifests[0].parent.name or
                not isinstance(manifest.artifacts, dict) or
                manifest.artifacts.get("manifest") != str(manifests[0]) or
                type(manifest.page_count) is not int or
                not isinstance(saved, dict) or not isinstance(saved.get("pages"), list) or
                manifest.page_count != len(saved["pages"])):
            raise ValueError("Invalid intake cache provenance. Original files preserved.")
        pages = [manifests[0].parent / "pages" / f"p{i:04d}.png"
                 for i in range(1, manifest.page_count + 1)]
        if (saved.get("key") != key or not pages or
                list(map(str, pages)) != manifest.page_images or
                manifest.stats.get("dpi") != dpi or
                saved.get("geometry") != manifest.stats.get("page_geometry") or
                not all(p.is_file() for p in pages) or
                saved.get("pages") != [digest(p) for p in pages]):
            raise ValueError("Invalid intake cache. Original files preserved.")
        return manifest

    manifest = intake_pdf(source, root, dpi=dpi)
    if fingerprint != digest(source):
        raise ValueError("Source changed while populating cache")
    saved = {"key": key, "geometry": manifest.stats["page_geometry"],
             "pages": [digest(Path(name)) for name in manifest.page_images]}
    staged = root / "intake.tmp"
    staged.write_text(json.dumps(saved), encoding="utf-8")
    staged.replace(receipt)
    return manifest


def intake_folder(
    input_dir: str | Path,
    processing_root: str | Path,
    dpi: int = 200,
) -> list[DocManifest]:
    """Intake every ``*.pdf`` under `input_dir` (recursively) into the line.

    Walks the tree with :func:`pathlib.Path.rglob` so Cyrillic and
    ``[ ]``-bracketed directory/file names are handled as literal paths (no
    shell globbing). Each PDF is intaken and catalogued; the manifests are
    returned in sorted-path order. Failures on one PDF are logged and skipped
    so a bad file does not abort the whole folder.
    """
    input_dir = Path(input_dir)
    if not input_dir.is_dir():
        raise NotADirectoryError(f"not a directory: {input_dir}")

    pdfs = sorted(p for p in input_dir.rglob("*") if p.suffix.lower() == ".pdf")
    manifests: list[DocManifest] = []
    for pdf in pdfs:
        try:
            manifests.append(intake_pdf(pdf, processing_root, dpi=dpi))
        except Exception as exc:  # noqa: BLE001 — keep the line moving
            print(f"  [intake_folder] SKIP {pdf} -> {type(exc).__name__}: {exc}")
    return manifests


def _resolve_sample() -> Path | None:
    """Locate the sample chunk_001.pdf (Cyrillic-named folder)."""
    batch = Path(
        __import__("os").path.join((__import__("os").environ.get("HOPPER_HOME") or __import__("os").path.expanduser("~/hopper")), "sample_batch")
    )
    if not batch.is_dir():
        return None
    # First (sorted) doc folder's chunks/chunk_001.pdf.
    for doc_dir in sorted(p for p in batch.iterdir() if p.is_dir()):
        cand = doc_dir / "chunks" / "chunk_001.pdf"
        if cand.is_file():
            return cand
    return None


if __name__ == "__main__":
    import tempfile

    print("[intake] smoke test")
    sample = _resolve_sample()
    if sample is None:
        print("  no sample found; skipping real intake")
        raise SystemExit(0)
    print(f"  sample = {sample}")

    proc_root = Path(tempfile.mkdtemp(prefix="hopper_intake_"))
    print(f"  processing_root = {proc_root}")

    manifest = intake_pdf(sample, proc_root, dpi=150)

    print("  --- DocManifest ---")
    print(dumps(manifest))

    # Confirm page PNGs landed on disk.
    pages_dir = proc_root / "Processing" / manifest.doc_id / "pages"
    pngs = sorted(pages_dir.glob("p*.png"))
    print(f"  page PNGs written: {len(pngs)} (expected {manifest.page_count})")
    for p in pngs[:3]:
        print(f"    {p.name}  {p.stat().st_size} bytes")
    assert len(pngs) == manifest.page_count, "page image count mismatch"
    assert (proc_root / "Processing" / manifest.doc_id / "manifest.json").exists()

    # Confirm catalog registration + idempotency.
    rows = catalog.list_documents(proc_root)
    assert len(rows) == 1, rows
    manifest2 = intake_pdf(sample, proc_root, dpi=150)
    assert manifest2.doc_id == manifest.doc_id, "doc_id not stable on re-intake"
    assert len(catalog.list_documents(proc_root)) == 1, "duplicate catalog row"
    print(f"  catalog rows: {len(catalog.list_documents(proc_root))} (idempotent)")
    print(f"  born_digital_fraction: {manifest.born_digital_fraction}")
    print("[intake] OK")
