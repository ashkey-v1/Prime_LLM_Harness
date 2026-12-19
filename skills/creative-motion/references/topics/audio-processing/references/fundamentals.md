# Audio Processing Fundamentals

## Signal inspection
Check sample rate, bit depth, channel count, peak level, clipping, noise floor, hum, phase and dynamic range before processing. Listen to the full recording; meters and waveforms cannot reveal every artifact.

## Processing chain
Prefer editing/repair first, then noise reduction, corrective EQ, dynamics, de-essing and loudness/export. Keep processing non-destructive and compare against the original at matched playback level.

## Levels and loudness
Peak normalization controls sample peaks, not perceived loudness. Use integrated loudness and true-peak targets specified by the destination. Leave headroom through processing and avoid clipping between plugins.

## Noise and artifacts
Steady noise can be reduced more safely than changing background noise. Aggressive denoising causes watery/metallic artifacts. Gating can cut word endings and breaths. Compression can raise room noise and pumping.

## Delivery
Match codec, sample rate, bit depth and channel layout to the use case. Avoid repeated lossy encoding. Reopen the export, inspect metadata and audition the entire file.
