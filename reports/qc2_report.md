# QC Round 2 handoff (Role B)

## Completed

- Inspected 60 seeded annotation samples against source frames and overlays. Coverage: c01 12, c03 12, c05 12, c06 6, c07 12, c09 6.
- Class coverage: drivable 21, traffic_sign 15, lane 11, crosswalk 7, traffic_light 6.
- No clear label or geometry mismatch was visible in these sampled frames. The QC is AI-assisted and is not human review or Coach approval.
- `reports/qc2_sheet.csv` is UTF-8 with Vietnamese notes. QCD-27 c08 is a separate dataset row, not part of the 60 annotation samples.
- `check_tracks.py` produced 11 QCV-23 movement prompts for c05 and 33 for c06. These are motion outlier candidates requiring visual interpretation; they are not automatic error findings. Checker code was not changed. The outputs are in `reports/check_tracks.md` and `.csv`.

## Round 2 readiness

- Latest `main`: `cd965121bd2488800303562fb1ba4e72102cb301`.
- A PR #9 remains open at `029e701c7dd230f1ad0183419ccc4edfae7ca5b3`; E PR #8 remains open at `daa87bb79b1cc9e01a1945339444a238f49205b3`. No D PR/branch is present in the current open PR list.
- The prior Role B comparison flagged out-of-frame geometry in A/E exports, c02 crosswalk frame/occlusion disagreements, and c04 `traffic_light.facing` disagreement for owner/Coach resolution. Review notes are on PRs #8 and #9. These inputs are not group-final.
- GNU Make is unavailable in this Windows environment, so `make check` could not be invoked. The equivalent `code/check_dataset.py` was invoked from this isolated PR worktree, but ignored source frames are not materialized here and it reports missing `frames/` folders for all clips. This is a worktree limitation, not evidence that all shared source frames are missing; the source workspace contains c01-c07 and c09, while c08 is absent.
- Do not generate team-gold or IAA v1 from the current unresolved PR state. `reports/iaa_v0.*` was left unchanged.

## Handoff to C

Use the sheet as an AI-assisted sample QC input. C/Lead should confirm whether the PR #8/#9 geometry and crosswalk/facing findings are resolved and whether the six c02/c04 XMLs are group-final. Run the gold and IAA v1 targets from a checkout where source frames are available after resolution. No other member's annotations, guideline, CR form, or approval status was changed here.
