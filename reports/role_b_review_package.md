# Role B Round 1 review package

Four CVAT candidates were reviewed by Role B and exported as official CVAT for video 1.1 XMLs after user confirmation on 2026-12-04. Raster evidence is local-only under `reports/evidence/`. The c02 occluded-crosswalk rule still awaits Coach/D; no Coach approval is recorded.

| Clip | Candidate XML | CVAT job | Work and review focus |
|---|---|---|---|
| c02 | [`teamA_c02_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c02_ann2_pending_review.xml) | [task 30/job 30](http://localhost:8080/tasks/30/jobs/30) | Added two sign tracks and a crosswalk track for frames 9–16 with `occluded` states. Readback preserved all 20 prior tracks. Role B approved the proposed extent; the existing B-type edge case remains pending Coach/D rule confirmation. Review [crosswalk overlay](evidence/c02_signs/c02_crosswalk_candidate.jpg). |
| c04 | [`teamA_c04_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c04_ann2_pending_review.xml) | [task 31/job 31](http://localhost:8080/tasks/31/jobs/31) | Source is 1280×960. Redrew all 20 direct polygons using your selected wider green corridor; geometry now passes bounds/topology. Readback preserved the 11 lane tracks. Also corrected lane track 4 position at frame index 9 from L2 to L1, matching adjacent shapes; CVAT readback verified it. The [20-frame overlay](evidence/c04_drivable_review/c04_all20_wide_direct.jpg) records the approved wider green corridor. |
| c05 | [`teamA_c05_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c05_ann2_pending_review.xml) | [task 32/job 32](http://localhost:8080/tasks/32/jobs/32) | Added two blue information-sign tracks and two crosswalk tracks. CVAT initially read the new signs as the default prohibitory group; corrected both live track attributes to information before final export. Readback now matches the approved candidate, including all 11 prior tracks; evidence: [sign boxes](evidence/c05_sign_review/c05_sign_boxes_1to4.jpg), [crosswalk polygons](evidence/c05_sign_review/c05_crosswalk_candidate.jpg). |
| c06 | [`teamA_c06_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c06_ann2_pending_review.xml) | [task 33/job 33](http://localhost:8080/tasks/33/jobs/33) | All 20 drivable polygons pass topology/area/bounds checks at 1280×720; readback preserved 10 other tracks. The approved candidate retains existing lane attributes and all other present classes. |

## Validation and remaining work

- Each XML declares 20 frames. Independent geometry check: c02 has 28 simple polygons, c04 20, c05 25, c06 20; all candidate coordinates are within source dimensions. CVAT polygon rings have no interior-hole representation.
- The checker on the four final CVAT exports (after correcting the c05 sign group readback) produced 149 QCV review prompts across c02/c04/c05/c06; the existing c07 queue adds 71. The row-level audit has 221 rows including one fixed c04 geometry item: 213 human-review items, 7 evidence-backed camera-motion false alarms, and 1 AI fix pending review. The four-candidate QCV counts are QCV-21 42, QCV-22 3, QCV-23 90, QCV-24 14. Checker warnings are prompts, not confirmed errors.
- Role B approved all four candidates. Official exports are `teamA_c02_ann2.xml`, `teamA_c04_ann2.xml`, `teamA_c05_ann2.xml`, and `teamA_c06_ann2.xml`. The crosswalk edge-case rule still awaits Coach/D confirmation.
- c08 is still unavailable; this does not block the Round 1 candidate handoff to Lead/C.

## Review record and handoff

Role B confirmed review and approved all four candidates on 2026-12-04. CVAT exports are saved at the four official paths listed above; no candidate was hand-labelled as Coach-approved. The c04 wider green direct corridor is the user-selected version. The c02 crosswalk candidate uses one polygon over frames 9-16 with `occluded=1`; the existing `B-T1-c02-f11` record was updated in place, with Coach/D rule confirmation still pending.

The c06 lane track 3 geometry and ID remain unchanged through the flagged segment; the checker warning remains visible in the report. c08 and Round 2 inputs do not block this Round 1 handoff.
