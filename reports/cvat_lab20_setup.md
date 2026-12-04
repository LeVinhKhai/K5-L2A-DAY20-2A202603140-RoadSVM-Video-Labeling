# CVAT Lab20 setup - 2026-12-04

- Server: `http://localhost:8080`, version 2.74.1.
- SDK: `cvat-sdk==2.74.1` installed in `.venv`; login succeeded for `ThanhQuang`.
- Project: `Lab20`, ID 5; five labels loaded from `cvat/labels_road_v2.json`.
- Every task has 20 uploaded images in lexicographical order and one job. Candidate XMLs were imported using CVAT importer `CVAT 1.1`.
- Track counts reflect candidate XMLs and do not imply human review or acceptance.

| Clip/task | Task ID | Job ID | Candidate tracks | URL |
|---|---:|---:|---:|---|
| c07 / `teamA_c07_prelabel` | 29 | 29 | 20 | http://localhost:8080/tasks/29/jobs/29 |
| c02 / `teamA_c02_ann2` | 30 | 30 | 21 (20 existing + 1 crosswalk) | http://localhost:8080/tasks/30/jobs/30 |
| c04 / `teamA_c04_ann2` | 31 | 31 | 12 | http://localhost:8080/tasks/31/jobs/31 |
| c05 / `teamA_c05_ann2` | 32 | 32 | 15 (11 existing + 2 signs + 2 crosswalks) | http://localhost:8080/tasks/32/jobs/32 |
| c06 / `teamA_c06_ann2` | 33 | 33 | 11 | http://localhost:8080/tasks/33/jobs/33 |

## Status and review needs

The four Role B clips c02/c04/c05/c06 were reviewed and approved by the user; official XMLs are committed. The c07 pre-label comparison remains provisional. The original pre-label XML sources remain unchanged. c02 has two sign tracks and one user-approved crosswalk track (frames 9-16, occluded), imported into task 30 with all 20 previous tracks preserved. c05 has two blue information-sign tracks and two crosswalk candidates imported into task 32; all 11 existing tracks were verified unchanged. The current c06 candidate in `cvat_export/candidates/teamA_c06_drivable_pending_review.xml` has a valid 20-frame polygon contour and was re-imported to task 33; c07 has a two-sign candidate in `cvat_export/candidates/teamA_c07_signs_pending_review.xml`. The c07 task readback contains 22 tracks; its first-10 pre-label comparison is PROVISIONAL only and not human acceptance. The c04 source frames are 1280x960. All 20 drivable polygons were redrawn to the user-selected wider direct corridor and pass topology/bounds validation; the wider direct corridor was approved after full-resolution review. Role B accepted the four official exports; c02 crosswalk edge-case guidance remains pending Coach/D. c07 sign boxes remain pending reviewer confirmation.

Dataset blocker c08 remains: no verified c08 frames were found. Reviewer Round 2 and 60-label QC remain blocked pending approved guideline v1 and other annotators' annotation exports, including D's c09 XML.
