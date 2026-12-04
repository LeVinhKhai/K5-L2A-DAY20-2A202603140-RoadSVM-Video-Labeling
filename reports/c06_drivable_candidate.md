# c06 drivable candidate ? pending review

## Image-supported change

Review of all 20 original 1280?720 c06 frames showed that the pre-label `direct` polygon crossed the dashed yellow centerline and covered both traffic directions. The updated candidate follows the visible yellow centerline on the left and the asphalt/shoulder boundary on the right, and stops above the hood. The polygon remains one connected area per frame; no holes or guessed opposite-direction `alternative` area were added.

Each frame uses a separate polygon fitted to its visible centerline and road edge. For short dashed-line gaps, adjacent visible marks and the same clip's perspective provide the interpolation support. The candidate preserves the existing lane, light, sign and crosswalk tracks.

- Candidate: `cvat_export/candidates/teamA_c06_drivable_pending_review.xml`
- Evidence: `reports/evidence/c06_drivable/` contains before/after overlays for all 20 frames; raster overlays are local because repository policy ignores image files.
- Status: `AI_FIXED_PENDING_REVIEW`; no human review is claimed.
- CVAT task: 33/job 33. The live annotation was re-read after import: the drivable geometry matches the 20-frame XML candidate within 0.02 px, and all 10 non-drivable tracks match the pre-import snapshot. Backup SHA256: XML `FD514CDC438B56BC2FBBECA70847D876EC781B513FC3A8783D150596AC7A7A20`; annotations JSON `CBE56B557A62C8490A7B975D9A8B5BED691BBBB785FB70A002E6A8DA879DEE57`.

The road has one visible lane per direction, divided by the yellow center marking. No adjacent same-direction travel lane is supported in this clip, so the label taxonomy's `alternative` area was not fabricated.


## Geometry correction and CVAT recheck (2026-12-04)

A second full-frame contour audit found topological defects in the prior candidate. The closing duplicate/near-duplicate vertex was removed on zero-based frames 1, 17, 18, and 19. Frames 1 and 19 then have no non-adjacent segment intersections; frames 17 and 18 no longer repeat the first vertex at the end. No buffer operation or broad coordinate clipping was used. The measured area changed by 4.11 px^2 and 5.95 px^2 on frames 1 and 19, respectively; it is unchanged on frames 17 and 18.

All 20 polygons were checked with segment intersection tests and shoelace area: each is simple, has positive area, and stays inside the 1280x720 image. CVAT polygon XML carries no interior-ring representation, so no holes are encoded. Full-resolution before/after overlays and a 20-frame contact sheet are in `reports/evidence/c06_drivable_topology/` (local-only raster evidence). The road boundaries were rechecked across the clip: the upper edge follows the visible road/horizon at about y=430-434, while the lower edge stops at y=670 above the hood; lateral points vary by frame.

The corrected candidate was imported again to CVAT task 33. Readback confirms all 20 drivable polygons match the candidate within the SDK round-trip precision and all 10 other tracks are unchanged. This remains AI_FIXED_PENDING_REVIEW; it is not a human acceptance.
