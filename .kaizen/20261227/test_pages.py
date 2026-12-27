"""Run against the local checkout. No network, private data or GPU."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import fitz

HOP = Path(__file__).resolve().parents[2] / "plugins" / "hopper" / "engine"
sys.path.insert(0, str(HOP))
from hopperline import catalog, intake
from hopperline.assess.triage import triage_page
from hopperline.assess.readingorder import reading_order
from hopperline.schema import Region
from hopperline.verify.table_crossfoot import check_crossfoot, coerce_number


class Scratch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.pdf = self.folder / "[Fixture] Å.pdf"
        with fitz.open() as doc:
            page = doc.new_page(width=300, height=300)
            page.insert_text((10, 40), "December 1936. Repeated material for testing the digital text route.", fontsize=8)
            doc.new_page(width=300, height=300)
            doc.save(self.pdf)


class Hopper(Scratch):
    def test_layer_and_page_indices(self):
        self.assertTrue(triage_page(self.pdf, 0)["has_text_layer"])
        self.assertFalse(triage_page(self.pdf, 1)["has_text_layer"])
        result = intake.intake_pdf(self.pdf, self.folder, dpi=72)
        self.assertEqual(result.born_digital_fraction, .5)
        self.assertEqual([Path(p).name for p in result.page_images], ["p0001.png", "p0002.png"])
        again = intake.intake_pdf(self.pdf, self.folder, dpi=72)
        self.assertEqual(result.doc_id, again.doc_id)
        self.assertEqual(len(catalog.list_documents(self.folder)), 1)

    def test_cached_dpi_must_match_or_stop(self):
        first = intake.intake_pdf(self.pdf, self.folder, dpi=72)
        self.assertEqual(fitz.Pixmap(first.page_images[0]).width, 300)
        with self.assertRaisesRegex(ValueError, "DPI"):
            intake.intake_pdf(self.pdf, self.folder, dpi=144)
        saved = json.loads(Path(first.artifacts["manifest"]).read_text(encoding="utf-8"))
        self.assertEqual(saved["stats"]["dpi"], 72)

    def test_skipped_page_cannot_become_complete_manifest(self):
        rasterize = intake.ingest_pdf
        def incomplete(*args, **kwargs):
            chunks = rasterize(*args, **kwargs)
            chunks[0].pages.pop(0)
            return chunks
        with patch.object(intake, "ingest_pdf", side_effect=incomplete):
            with self.assertRaisesRegex(RuntimeError, "page"):
                intake.intake_pdf(self.pdf, self.folder, dpi=72)
        self.assertEqual(catalog.list_documents(self.folder), [])
        self.assertEqual(list(self.folder.rglob("manifest.json")), [])

    def test_cached_extract_preserves_reviews(self):
        def call(**kw):
            return intake.cached_intake_pdf(self.pdf, self.folder, dpi=72, **kw)
        with patch.object(intake, "ingest_pdf", wraps=intake.ingest_pdf) as render:
            first = call(extractor="model-a@1")
            saved = Path(first.artifacts["manifest"])
            document = json.loads(saved.read_text(encoding="utf-8"))
            document["status"] = "REVIEWED"
            saved.write_text(json.dumps(document), encoding="utf-8")
            reviewed = saved.read_bytes()
            self.assertEqual(call(extractor="model-a@1").status, "REVIEWED")
            self.assertEqual(render.call_count, 1)
            alternate = call(extractor="model-b@2")
            resized = self.folder / "resized.pdf"
            with fitz.open(self.pdf) as pdf:
                pdf[0].set_cropbox(fitz.Rect(0, 0, 250, 250))
                pdf.save(resized)
            new = intake.cached_intake_pdf(resized, self.folder, dpi=72, extractor="model-a@1")
            self.assertEqual(len({m.artifacts["manifest"] for m in (first, alternate, new)}), 3)
            self.assertEqual(render.call_count, 3)
            Path(first.page_images[0]).write_bytes(b"damaged")
            with self.assertRaisesRegex(ValueError, "cache"):
                call(extractor="model-a@1")
            self.assertEqual(saved.read_bytes(), reviewed)

    def test_same_bytes_new_source(self):
        copy = self.folder / "second name.pdf"
        copy.write_bytes(self.pdf.read_bytes())
        first = intake.cached_intake_pdf(self.pdf, self.folder, dpi=72, extractor="model-a@1")
        before = Path(first.artifacts["manifest"]).read_bytes()
        again = intake.cached_intake_pdf(copy, self.folder, dpi=72, extractor="model-a@1")
        self.assertEqual(again.source_name, copy.name)
        self.assertEqual(again.stats["source_path"], str(copy.absolute()))
        self.assertEqual(first.md5, again.md5)
        self.assertNotEqual(first.artifacts["manifest"], again.artifacts["manifest"])
        self.assertEqual(Path(first.artifacts["manifest"]).read_bytes(), before)

    def test_tampered_provenance_is_not_reused(self):
        def call():
            return intake.cached_intake_pdf(self.pdf, self.folder, dpi=72, extractor="model-a@1")
        saved = Path(call().artifacts["manifest"])
        original = saved.read_text(encoding="utf-8")
        for field, value in [("source_name", "other.pdf"), ("md5", "0" * 32),
                             ("source_path", "other/folder.pdf")]:
            with self.subTest(field=field):
                changed = json.loads(original)
                target = changed["stats"] if field == "source_path" else changed
                target[field] = value
                saved.write_text(json.dumps(changed), encoding="utf-8")
                corrupt = saved.read_bytes()
                with self.assertRaisesRegex(ValueError, "cache"):
                    call()
                self.assertEqual(saved.read_bytes(), corrupt)

    def test_repeated_header_two_columns(self):
        for _ in range(2):
            regions = [Region("header", [20, 0, 520, 20])]
            regions += [Region("text", box) for box in
                        ([320, 220, 510, 250], [30, 220, 220, 250],
                         [320, 150, 510, 180], [30, 150, 220, 180])]
            # The legacy XY-Cut splits rows first here. The default XY-Cut++
            # masks the header before ordering the two columns.
            self.assertEqual(reading_order(regions, mode="xycut_pp"), [0, 4, 2, 3, 1])

    def test_sparse_text(self):
        class Sparse:
            page_count = 1
            def load_page(self, i): return self
            def get_text(self, mode): return "A" + " " * 25 + "B"
        self.assertEqual(intake.born_digital_scan(Sparse()), (0.0, [False]))

    def test_ledger_columns(self):
        good = "Item,First,Second,Total\nA,10,20,30\nB,40,30,70\n"
        self.assertEqual(check_crossfoot(good), [])
        errors = check_crossfoot(good.replace("70", "999"))
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["delta"], 929.0)

    def test_accounting(self):
        self.assertEqual(coerce_number("$(1,209)"), -1209.0)
        self.assertEqual(coerce_number("($1,209)"), -1209.0)
        self.assertEqual(coerce_number("12.5%"), 12.5)
        self.assertEqual(coerce_number("−15"), -15.0)
        for value in ["1$2", "$$5", "1e400", float("inf"), True, "3,5", "—", "(-25)"]:
            self.assertIsNone(coerce_number(value), value)

    def test_reading_order(self):
        regions = [Region("text", box) for box in
                   ([320, 200, 510, 250], [30, 200, 220, 250],
                    [320, 20, 510, 80], [30, 20, 220, 80])]
        self.assertEqual(reading_order(regions, mode="xy_cut"), [3, 1, 2, 0])


if __name__ == "__main__":
    unittest.main()
