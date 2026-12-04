# Lab Day 20 - Role B status

Student: Nguyen Thanh Quang (2A202603083), teamA. Updated 2026-12-04.

## Git and PR

- Branch: `ThanhQuang`; Role B Round 1 exports are committed and pushed.
- Pull request: [#1](https://github.com/LeVinhKhai/K5-L2A-DAY20-2A202603140-RoadSVM-Video-Labeling/pull/1), open and ready for review.
- No merge or main-branch push performed.

## Round 1 annotation state

- Reviewed and approved by Role B: c02, c04, c05, c06 (80 frames total). Official CVAT for video 1.1 exports are `cvat_export/teamA_c02_ann2.xml`, `teamA_c04_ann2.xml`, `teamA_c05_ann2.xml`, and `teamA_c06_ann2.xml`.
- c02 crosswalk candidate covers frames 9?16 with `occluded=1`. Existing B edge case `B-T1-c02-f11` was updated once; Coach/D rule confirmation remains pending.
- c04: all 20 direct drivable polygons use the user-selected wider green corridor; lane track 4 position flicker was corrected.
- c05: CVAT?s default group on two new blue signs was corrected from prohibitory to information and verified before export; two crosswalk tracks were retained.
- c06: all 20 drivable polygons pass geometry checks; the lane track 3 warning remains unchanged pending interpretation.
- Final exports each declare 20 frames and pass CVAT 1.1, taxonomy, attribute-value, bounds, polygon topology, and `check_tracks.py` checks. Checker output is 149 review prompts, not 149 confirmed errors.
- The repository currently contains 12 structurally valid `teamA_*_ann*.xml` files against the stated 13-file target. The c08 XML is present; one team XML is absent from this checkout. This PR does not fabricate it.

## c07 pre-label follow-up

- First 10 pre-label tracks compared automatically against the fixed candidate: 10 kept, 0 edited, 0 deleted, 2 unmatched additions, 0 detected ID switches. Whole-clip context: 20/20 pre-label tracks kept and two sign additions.
- This acceptance comparison remains PROVISIONAL, not human acceptance or accuracy. The two signs still need reviewer confirmation. See `reports/prelabel_c07.md`.

## Remaining rubric inputs

- c08 source frames remain unavailable, but do not block the four Role B exports.
- Approved guideline v1, remaining team XML, team-gold c02/c04, IAA v1, QC of at least 60 labels, and Slide 3 need their source data and/or reviewer decisions. No score or Coach approval is claimed.

## Verification

- `code/check_tracks.py` run on the four final CVAT exports: QCV-21 42, QCV-22 3, QCV-23 90, QCV-24 14.
- Independent validation: 80 frames total; all four XMLs are CVAT 1.1 with 20 frames each, valid taxonomy values, in-bounds geometry, and simple positive-area polygons.
- CVAT task/job readback confirmed c05 sign groups `information`. `git diff --check` passed before commit.
