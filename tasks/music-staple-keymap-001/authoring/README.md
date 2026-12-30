# Key map audit — provisional annotations

The solver gets only the performance and a numbered reference image. The
reference preserves the three physical rows. The video is a 1040 by 400 crop
at (96,84) from the supplied 1280 by 720 recording. All frames and the AAC
track were retained. See NOTICE for provenance.

## Proposed solution and limitations

Detect positive changes in log spectral energy at about 5 ms intervals.
Compare spectral peaks in the first 95 ms of each attack to the preceding
window. Check fingertip release at approximately 2–4 frames before the
detected attack. Use each wire's repeated observations to distinguish
motion of a passing hand from a new attack. F11 and F12 can have strong
secondary peaks near 1458 and 1349 Hz. Treating each peak as a new pluck
would double count. The attached CSV lists selected evidence, not every event.

The 24-slot map is a single reconstruction. The first diagnostic compares
the zero mask. The second additionally requires the entire front row.
The final diagnostic requires both rear rows as well. All are exact.
With the submitted hypothesis, a uniform guess of the nine inactive
positions alone has chance 1 / C(24,9) if their number is known.
This calculation is not evidence against a layout shortcut.

## Open issues before public submission

This is a working reference, not independent ground truth. Human review
changed F3 from 4 to 3, L4 from 6 to 5 and L5 from 5 to 4. These labels
reflect interpreted musical roles. Nearest natural pitches under A4=440
need not agree. F1, F3 and L5 have one selected event each. F3/F4 overlap
in fast passages. F6 and L3 have ambiguous occlusions. Zeros mean no
separately substantiated attack, not proof that a wire never moved.
Confirm the physical key layout, intended degrees and activity mask with
the performer or independent calibration before treating the score as final.
Check that the descending layout alone does not solve the item. See the accompanying validation report for model and shortcut trials. Confirm source usage before release.
