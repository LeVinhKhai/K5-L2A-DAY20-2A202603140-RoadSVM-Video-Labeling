import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lab20.cvat_io import Annotation, Shape, Track
import reviewer_workflow as rw


class ReviewerWorkflowRegression(unittest.TestCase):
    def _annotation(self, label="drivable", kind="polygon", points=None):
        points = points or [(10, 10), (90, 10), (90, 90), (10, 90)]
        shape = Shape(0, kind, points, attrs={"area_type": "direct"}, bbox=(min(x for x,y in points), min(y for x,y in points), max(x for x,y in points), max(y for x,y in points)))
        return Annotation("", 100, 100, 1, {"1": Track("1", label, kind, {0: shape})})

    def test_cross_clip_compare_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / "teamA_c02_ann1.xml"
            b = Path(td) / "teamA_c04_ann2.xml"
            rw.cvat_io.dump(self._annotation(), a)
            rw.cvat_io.dump(self._annotation(), b)
            with self.assertRaisesRegex(SystemExit, "cross-clip"):
                rw.read_annotations([a, b])

    def test_candidate_cannot_be_mixed_with_annotator_round(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / "teamA_c02_ann1.xml"
            b = Path(td) / "teamA_c02_prelabel.xml"
            rw.cvat_io.dump(self._annotation(), a)
            rw.cvat_io.dump(self._annotation(), b)
            with self.assertRaisesRegex(SystemExit, "like-for-like"):
                rw.read_annotations([a, b])

    def test_self_intersection_is_rejected(self):
        ann = self._annotation(points=[(10,10),(90,90),(10,90),(90,10)])
        with self.assertRaisesRegex(SystemExit, "self-intersecting"):
            rw.validate_annotation("bad.xml", ann)

    def test_lane_attributes_are_validated(self):
        shape = Shape(0, "polyline", [(10,90),(50,10)], attrs={"position":"L1","style":"dashed","color":"purple","kind":"single"})
        ann = Annotation("",100,100,1,{"1":Track("1","lane","polyline",{0:shape})})
        with self.assertRaisesRegex(SystemExit, "invalid lane color"):
            rw.validate_annotation("bad.xml", ann)

    def test_matched_polygon_iou_is_reported(self):
        a = self._annotation()
        b = self._annotation(points=[(15,10),(95,10),(95,90),(15,90)])
        rows, disagrees = rw.pair_frame(a,b,0)
        self.assertTrue(disagrees)
        self.assertTrue(any(kind == "geometry" and "IoU" in note for _,kind,note,_ in rows))

    def test_qc_sampling_is_stratified_unique_and_keeps_source(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            paths = []
            for clip in ("c02", "c04"):
                path = root / f"teamA_{clip}_ann1.xml"
                rw.cvat_io.dump(self._annotation(), path)
                paths.append(path)
            out = root / "qc.csv"
            rw.qc_mode(paths, 2, 17, out)
            import csv
            with out.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual({r["clip"] for r in rows}, {"c02", "c04"})
            self.assertTrue(all(Path(r["source_xml"]).exists() for r in rows))
            self.assertTrue(all("unverified" in r["review_origin"] for r in rows))

    def test_qc_sampling_rejects_ai_candidate_sources(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "teamA_c02_prelabel.xml"
            rw.cvat_io.dump(self._annotation(), path)
            with self.assertRaisesRegex(SystemExit, "excludes AI candidates"):
                rw.qc_mode([path], 1, 3, Path(td) / "qc.csv")


if __name__ == "__main__":
    unittest.main()


