# Source alignment and grading

Use the longitudinal ball coordinate, not the vertical trajectory or apparent diameter. For each ABCD recording take the first finite maximum of ball_TX[mm], look up its FPGATime and select the nearest raw RGB timestamp, then subtract the trim in evidence.csv. The largest absolute nearest-sample residual was 8.204 ms. The inclusive three-frame allowance corresponds to 63 ms on the acquisition clock (21 ms spacing), not three frames of physical time at the slowed display rate. The residual measures sample rounding only. A systematic capture lag, lens distortion and visibility near the camera remain concerns.

Confirm camera-to-mocap delay independently. The tolerance was fixed before the model trials. The public sports footage contains distant people and needs a face-policy review.

See evidence.csv for the exact input-to-reference mapping. Frame numbers start at zero. Image correlations compare downsampled frames before and after re-encoding and are only integrity checks.
