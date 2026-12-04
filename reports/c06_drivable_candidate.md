# c06 drivable candidate ? pending review

## Image-supported change

Review of all 20 original 1280?720 c06 frames showed that the pre-label `direct` polygon crossed the dashed yellow centerline and covered both traffic directions. The updated candidate follows the visible yellow centerline on the left and the asphalt/shoulder boundary on the right, and stops above the hood. The polygon remains one connected area per frame; no holes or guessed opposite-direction `alternative` area were added.

Each frame uses a separate polygon fitted to its visible centerline and road edge. For short dashed-line gaps, adjacent visible marks and the same clip's perspective provide the interpolation support. The candidate preserves the existing lane, light, sign and crosswalk tracks.

- Candidate: `cvat_export/candidates/teamA_c06_drivable_pending_review.xml`
- Evidence: `reports/evidence/c06_drivable/` contains before/after overlays for all 20 frames; raster overlays are local because repository policy ignores image files.
- Status: `AI_FIXED_PENDING_REVIEW`; no human review is claimed.
- CVAT task: 33/job 33. The live annotation was re-read after import: the drivable geometry matches the 20-frame XML candidate within 0.02 px, and all 10 non-drivable tracks match the pre-import snapshot. Backup SHA256: XML `FD514CDC438B56BC2FBBECA70847D876EC781B513FC3A8783D150596AC7A7A20`; annotations JSON `CBE56B557A62C8490A7B975D9A8B5BED691BBBB785FB70A002E6A8DA879DEE57`.

The road has one visible lane per direction, divided by the yellow center marking. No adjacent same-direction travel lane is supported in this clip, so the label taxonomy's `alternative` area was not fabricated.
