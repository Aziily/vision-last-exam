# Cross-trial binding

Subject and trial identifiers independently pair each camera recording with its corresponding Noitom file in MM-Motion, pose 16, repetition 1. All five curves use the right foot. Two are distractors. The video is cropped to the lower body and uniformly resampled to 90 frames per trial. Neither clip length nor the identity of the joint selects a curve.

The image-only baseline reads the green curves from the PNG and estimates shoe height from foreground motion in the central half of each frame. It matches the second jump using correlations over the same frames 36 through 77 of every clip, requiring a one-to-one assignment. The largest total wins. See solution/derive.py. These parameters were chosen during development on this small sample. This is a feasibility demonstration, not a held-out performance estimate. C and D are close, so independent review of their timing is warranted. A uniform blind injective guess has probability 1/60.
