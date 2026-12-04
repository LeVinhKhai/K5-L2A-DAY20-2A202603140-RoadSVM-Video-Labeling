# Task 6 QC handoff (Role B)

## Annotation sample

- Preserved the existing 60 seeded sample rows; did not repeat or reselect them. Coverage remains six clips: c01 12, c03 12, c05 12, c06 6, c07 12, c09 6; all five classes are represented.
- The 60 examples were AI-assisted visual QC, not human review or Coach approval. No newly reviewed sample issue was found.
- A separate visual pass found and corrected a true drivable under-annotation at c05 frames 16-17: an irregular notch excluded visible road along the left image edge. The two polygons were repaired in this PR; a pre-edit XML backup is saved outside the repository.

## Dataset checks

- QCD-25: `python code/check_dataset.py` in the source workspace found no source or consent/licence errors or warnings in `sources.csv`.
- QCD-26: this update sent no image evidence outside the group, so no new external image required face/plate blurring or GPS masking. This is a scope check, not a general privacy certification.
- QCD-27: c01-c07 and c09 each have 20 sequential 1280px frames with valid names. c08 has no `frames/c08` directory (one QCD-27 issue). The dataset has 9/10 clips; the checker accepts continuation at 8 but reports the missing c08 issue.
- The full `reports/check_dataset.md` from the source-workspace run is included. The all-team saved `reports/check_tracks.md` and `.csv` in the source workspace were not overwritten.

## c05/c06 geometry review

- After the c05 repair, both XMLs pass the existing annotation validator: 20 frames at 1280x720, taxonomy, bounds, and polygon topology.
- A read-only call to the checker logic reports 10 QCV-23 prompts for c05 and 33 for c06. The larger remaining c05 jumps occur as the camera pans; the drivable boundary stays continuous in the current overlays. c06 lane lines continue to track the visible road markings. These are visual review cues, not confirmed errors.
- The checker report writer was not invoked. The existing PR two-clip `check_tracks` snapshot remains at its pre-fix count (11 c05, 33 c06); the read-only post-fix check is 10 c05 and 33 c06. The snapshot was not overwritten and is not an all-team report.

## Round 2 readiness

- Latest checked `main`: `cd965121bd2488800303562fb1ba4e72102cb301`.
- A PR #9 (`029e701c7dd230f1ad0183419ccc4edfae7ca5b3`), E PR #8 (`daa87bb79b1cc9e01a1945339444a238f49205b3`), and D PR #11 (`9bf4ce7779510c8b41d8d009e52ef9aa94dcb665`) are open with the c02/c04 ann1/ann3/ann2 pairs submitted.
- A/E PRs still have Role B findings on out-of-frame geometry, c02 crosswalk frame/occlusion differences, and c04 `traffic_light.facing`. D PR #11 has no Lead review/approval yet. The six XMLs are available but are not confirmed group-final.
- Do not generate team-gold or IAA v1 until Lead confirms all six Round 2 XMLs. `reports/iaa_v0.*` remains unchanged.

## Handoff to C

Use `reports/qc2_sheet.csv`, this summary, and `reports/check_dataset.md`. Once Lead confirms the six Round 2 XMLs, create team-gold for c02/c04 and run the requested IAA v1, report comparison, and gold comparison commands. No other member's annotations, guideline, CR form, or approval status was changed.
