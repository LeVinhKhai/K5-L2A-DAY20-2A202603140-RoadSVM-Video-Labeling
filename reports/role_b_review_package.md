# Role B review package - 2026-12-04

This is a review handoff for the best current candidates. Nothing here claims human acceptance. Raster overlays are local-only under `reports/evidence/` and are excluded from Git.

## Highest-priority review items

1. **c06 drivable, task 33/job 33** - [CVAT task](http://localhost:8080/tasks/33/jobs/33), [pending-review XML](../cvat_export/candidates/teamA_c06_drivable_pending_review.xml), [candidate notes](c06_drivable_candidate.md). All 20 polygons pass a segment-intersection/positive-area/bounds check after correction. The prior closing-vertex defects at frames 1, 17, 18, 19 (0-based) were removed. Before/after full-resolution overlays and an all-20 contact sheet: `reports/evidence/c06_drivable_topology/`. The live readback matches the candidate and preserves the 10 other tracks; round-trip precision is a serialization check, not an annotation-accuracy metric.
2. **c04 drivable, task 31/job 31** - [CVAT task](http://localhost:8080/tasks/31/jobs/31). Confirmed defect: all 20 candidate polygons contain coordinates outside 1280x720 and frame index 1 self-intersects. [20-frame overlay](evidence/clip_drivable_audit/c04/c04_all20.jpg). The clip has no clear ego/opposing boundary in several views; redraw the direct area only after the reviewer confirms that boundary. Do not clip the invalid polygon mechanically.
3. **c02 signs and crosswalk, task 30/job 30** - [CVAT task](http://localhost:8080/tasks/30/jobs/30), [pending-review XML](../cvat_export/candidates/teamA_c02_signs_pending_review.xml), [sign notes](c02_signs_candidate.md), [20-frame drivable overlay](evidence/clip_drivable_audit/c02/c02_all20.jpg). Two missed signs are now candidate tracks (track 18, 9 visible frames + exit state; track 19, all 20 frames). The task 30 readback confirms box geometry and attributes. Crosswalk markings are visible in frames 9-16 but partly occluded; the extent rule is in `reports/edge_cases.csv` for Coach decision.
4. **c05 drivable, task 32/job 32** - [CVAT task](http://localhost:8080/tasks/32/jobs/32), [20-frame drivable overlay](evidence/clip_drivable_audit/c05/c05_all20.jpg). Confirm ego-lane extent where lane separators are obscured.
5. **c07 signs/crosswalk, task 29/job 29** - [CVAT task](http://localhost:8080/tasks/29/jobs/29), [pending-review sign XML](../cvat_export/candidates/teamA_c07_signs_pending_review.xml), [sign notes](prelabel_c07.md). Two visible signs have candidate tracks; worn crosswalk extent is a second Coach question.

## Warning queue

Current `check_tracks` output contains 277 warnings: QCV-21 54, QCV-22 4, QCV-23 127, QCV-24 92. The row-level queue is [track_warning_audit.csv](track_warning_audit.csv). It records 18 confirmed c04 drivable geometry errors, 5 camera-motion false alarms on c02 signs with overlay evidence, and 254 cases needing human review. Classification is not correction; the c04 issue and human-review items remain open.

## Remaining handoff blockers

- c04 direct-lane boundary needs a human decision before a safe replacement can be drawn.
- c02/c07 crosswalk occlusion extent needs Coach guidance.
- All five tasks still need complete human review; Round 1 final exports are not accepted.
- c08 frames are missing. Other annotator Round 2 exports and approved guideline v1 are absent, so IAA v1, gold, real QC, and Slide 3 cannot be produced.
