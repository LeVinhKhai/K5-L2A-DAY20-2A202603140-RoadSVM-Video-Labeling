# Role B Round 1 review package

Four pending candidates are backed up from CVAT and imported for review. None is marked human-reviewed or final. Raster evidence is local-only under `reports/evidence/`.

| Clip | Candidate XML | CVAT job | Work and review focus |
|---|---|---|---|
| c02 | [`teamA_c02_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c02_ann2_pending_review.xml) | [task 30/job 30](http://localhost:8080/tasks/30/jobs/30) | Added two sign tracks and a crosswalk track for frames 9–16 with `occluded` states. Readback preserved all 20 prior tracks. Coach should confirm crosswalk extent. Review [crosswalk overlay](evidence/c02_signs/c02_crosswalk_candidate.jpg), then inspect other classes. |
| c04 | [`teamA_c04_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c04_ann2_pending_review.xml) | [task 31/job 31](http://localhost:8080/tasks/31/jobs/31) | Source is 1280×960. Redrew all 20 direct polygons using your selected wider green corridor; geometry now passes bounds/topology. Readback preserved the 11 lane tracks. Also corrected lane track 4 position at frame index 9 from L2 to L1, matching adjacent shapes; CVAT readback verified it. Review the [20-frame overlay](evidence/c04_drivable_review/c04_all20_wide_direct.jpg), especially hood/road-edge placement, before acceptance. |
| c05 | [`teamA_c05_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c05_ann2_pending_review.xml) | [task 32/job 32](http://localhost:8080/tasks/32/jobs/32) | Added two blue information-sign tracks and two crosswalk tracks. Readback preserved all 11 prior tracks. Review [sign boxes](evidence/c05_sign_review/c05_sign_boxes_1to4.jpg) and [crosswalk polygons](evidence/c05_sign_review/c05_crosswalk_candidate.jpg), plus drivable/lane geometry. |
| c06 | [`teamA_c06_ann2_pending_review.xml`](../cvat_export/candidates/teamA_c06_ann2_pending_review.xml) | [task 33/job 33](http://localhost:8080/tasks/33/jobs/33) | All 20 drivable polygons pass topology/area/bounds checks at 1280×720; readback preserved 10 other tracks. Review lane attributes and remaining classes. |

## Validation and remaining work

- Each XML declares 20 frames. Independent geometry check: c02 has 28 simple polygons, c04 20, c05 25, c06 20; all candidate coordinates are within source dimensions. CVAT polygon rings have no interior-hole representation.
- The latest candidate checker produced 149 QCV warnings across c02/c04/c05/c06; the existing c07 queue adds 71. The row-level audit has 221 rows including one fixed c04 geometry item: 213 human-review items, 7 evidence-backed camera-motion false alarms, and 1 AI fix pending review. The four-candidate QCV counts are QCV-21 42, QCV-22 3, QCV-23 90, QCV-24 14. Checker warnings are prompts, not confirmed errors.
- c02 crosswalk extent still needs Coach confirmation. All four candidates still need a human pass before official `teamA_c0x_ann2.xml` exports. Candidate filenames remain clearly marked pending review.
- c08 is still unavailable; this does not block the Round 1 candidate handoff to Lead/C.