# c02 missed traffic-sign candidate

Two clear signs missing from the original candidate were added to CVAT task 30/job 30 as pending-review tracks:

- Track 18: red no-left-turn restriction sign, group `prohibitory`, facing `front`; visible frames 0-8, with an outside keyframe at frame 9 after it leaves the left image edge.
- Track 19: red-bordered 40 speed-limit sign on the overpass, group `prohibitory`, facing `front`; boxed in all 20 frames.

Candidate XML: `cvat_export/candidates/teamA_c02_signs_pending_review.xml`. Local full-resolution overlays for all frames are in `reports/evidence/c02_signs/`. The boxes follow red sign faces; no pole or support is included.

Import/readback: task 30 contains 20 tracks and the two sign tracks contain 10 and 20 box states. Box coordinates, outside flags, and group/facing attributes match the CVAT readback; all 18 non-sign tracks match the pre-import snapshot. This is serialization/readback verification, not annotation accuracy. Candidate work only; the full clip still needs human review, including the occluded crosswalk in frames 9-16.
