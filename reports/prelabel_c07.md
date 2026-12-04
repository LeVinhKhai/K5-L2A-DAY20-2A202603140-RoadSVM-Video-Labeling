# c07 pre-label review status

**Status: candidate improved, pending human review.** The original pre-label remains unchanged at `cvat_export/teamA_c07_prelabel.xml` (SHA-256 `8fe0741d335c1c1cdecb6ea312f40e95b68a4a2e4ee90ec0cfce60764212ef6f`). The CVAT task is [29/job 29](http://localhost:8080/tasks/29/jobs/29).

## Confirmed correction

A full-resolution review of all 20 original c07 frames found two round traffic signs present throughout the sequence and absent from the AI candidate: a red no-entry sign (`group=prohibitory`) and a blue mandatory-direction sign (`group=mandatory`). They face the camera. Separate rectangles were added as stable tracks, one box per frame for each sign, with bounds derived from the sign pixels and expanded to cover each complete sign face.

- Pending-review XML: `cvat_export/candidates/teamA_c07_signs_pending_review.xml`
- Before/after overlays: `reports/evidence/c07_signs/` (before/after at frames 1 and 20; after overlays for all 20 frames). The raster overlays stay local because `.gitignore` excludes image data from GitHub.
- CVAT now contains 22 tracks. The two new `traffic_sign` tracks each have 20 boxes and the expected immutable `group` and `facing` attributes. Existing 20 tracks' geometry was unchanged from the pre-import backup.
- Checklist: `reports/b_review_checklist.csv`; c07 rows are `AI_FIXED_PENDING_REVIEW`, not human-reviewed.

## Still unresolved

The c07 crosswalk is visibly worn and still needs a human-confirmed polygon. The drivable polygon, lane geometry/attributes and all 5 original traffic-light tracks still need frame-level review. The 71 c07 checker warnings have not been adjudicated as label errors or false alarms. No acceptance result or final XML has been produced.

The five-task pre-import backup is in `.tmp_sheet/cvat_backup_20261204/`. The c07 candidate correction above is a reviewable draft; it is not a human sign-off.
