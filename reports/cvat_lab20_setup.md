# CVAT Lab20 setup - 2026-12-04

- Server: `http://localhost:8080`, version 2.74.1.
- SDK: `cvat-sdk==2.74.1` installed in `.venv`; login succeeded for `ThanhQuang`.
- Project: `Lab20`, ID 5; five labels loaded from `cvat/labels_road_v2.json`.
- Every task has 20 uploaded images in lexicographical order and one job. Candidate XMLs were imported using CVAT importer `CVAT 1.1`.
- Track counts reflect candidate XMLs and do not imply human review or acceptance.

| Clip/task | Task ID | Job ID | Candidate tracks | URL |
|---|---:|---:|---:|---|
| c07 / `teamA_c07_prelabel` | 29 | 29 | 20 | http://localhost:8080/tasks/29/jobs/29 |
| c02 / `teamA_c02_ann2` | 30 | 30 | 18 | http://localhost:8080/tasks/30/jobs/30 |
| c04 / `teamA_c04_ann2` | 31 | 31 | 12 | http://localhost:8080/tasks/31/jobs/31 |
| c05 / `teamA_c05_ann2` | 32 | 32 | 11 | http://localhost:8080/tasks/32/jobs/32 |
| c06 / `teamA_c06_ann2` | 33 | 33 | 11 | http://localhost:8080/tasks/33/jobs/33 |

## Status and review needs

All five tasks currently contain unreviewed AI candidate annotations. The original candidate XMLs remain unchanged locally. Review is required for all 80 Round 1 frames and all 20 c07 frames. Initial visual inspection found likely missed road markings/signs in c07 and crosswalk markings in c02; these are candidate observations that need frame-level validation in CVAT. No corrected/final XML, acceptance metrics, human QC entries, gold, IAA, or Slide 3 metrics have been produced.

Dataset blocker c08 remains: no verified c08 frames were found. Reviewer Round 2 and 60-label QC remain blocked pending approved guideline v1 and other annotators' annotation exports, including D's c09 XML.
