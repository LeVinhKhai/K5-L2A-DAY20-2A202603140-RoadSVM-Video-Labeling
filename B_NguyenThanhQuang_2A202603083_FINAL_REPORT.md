# Lab Day 20 - Role B status

Student: Nguyen Thanh Quang (2A202603083), teamA. Updated 2026-12-04.

## Git and PR

- Branch: `ThanhQuang`; latest work is committed and pushed to `origin/ThanhQuang`.
- Pull request: [#1](https://github.com/LeVinhKhai/K5-L2A-DAY20-2A202603140-RoadSVM-Video-Labeling/pull/1), open and Draft.
- No merge or main-branch push performed.

## Annotation state

- CVAT 2.74.1, project ID 5. Tasks/jobs: c07 29/29, c02 30/30, c04 31/31, c05 32/32, c06 33/33. All are candidate annotations pending review.
- c06: corrected drivable contour on all 20 frames; simple, positive-area, in-bounds polygons; imported and read back from task 33. Existing 10 other tracks preserved. Status: AI_FIXED_PENDING_REVIEW.
- c02: two missed prohibitory signs (turn restriction and 40 km/h) added to task 30 as pending-review tracks; all 18 other tracks preserved and sign geometry/attributes verified by CVAT readback.
- c07: two traffic-sign tracks added to a candidate. Automated comparison retains 20 source tracks and counts two additions; status PROVISIONAL, not accuracy or human acceptance.
- c04: confirmed geometry defects in the live candidate: all 20 drivable polygons have out-of-frame coordinates and frame index 1 self-intersects. A correct replacement needs human confirmation of the ego-lane boundary.
- c02 crosswalk is visible but partly occluded; c07 crosswalk is worn under night lighting. Both need Coach guidance for polygon extent.
- Current checker queue: 277 warnings (QCV-21 54, QCV-22 4, QCV-23 127, QCV-24 92); 18 c04 drivable cases classified as confirmed geometry errors, 5 c02 sign motion warnings are evidenced camera-motion false alarms, and 254 still need human review. See `reports/track_warning_audit.csv` and `reports/role_b_review_package.md`.

## Dataset and rubric blockers

- Dataset check runs and flags QCD-27: c08 frames are missing; 8/9 clips are present although the configured target is 10.
- No final accepted Round 1 XML exports exist yet. Human review remains pending for all five tasks.
- No approved guideline v1, teammate Round 2 exports, team gold, IAA v1, real QC of 60 labels, or valid Slide 3 metrics are available. No score or human approval is claimed.

## Verification

- `code/selftest.py`: PASS, including regression for `prelabel_acceptance.py --first` sample/full-clip scope.
- Report evidence tests: 10/10 PASS; reviewer workflow tests: 7/7 PASS.
- `hand_check.py`, `compileall`, `check_dataset.py`, `check_tracks.py`, geometry validation, CVAT task 33 readback, and `git diff --check` completed. Dataset content is still incomplete due to c08.
