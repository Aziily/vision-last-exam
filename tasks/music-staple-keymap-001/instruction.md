# Which wires actually sounded?

Watch and listen to the entire performance in /workspace/input.mp4. Use /workspace/map.jpg for the wire IDs. The same physical layout is used throughout. Solve three nested questions with one key map.

1. Which wires have no identifiable sounding pluck anywhere in the recording? Mark those positions with the integer 0. A hand passing over a wire or remaining near it is insufficient. Look for a release and a corresponding new attack, allowing for a small consistent audiovisual offset. A sustained overtone does not count as a new pluck.
2. For every sounding front wire, identify its intended natural scale degree.
3. Complete the same mapping for the back rows. A wire retains one label across all its appearances.

Use integers 1 through 7 for Do, Re, Mi, Fa, Sol, La, Si respectively. Use fixed Do (C). Ignore octave, and infer the intended diatonic degree from repeated attacks, relative intervals and local tuning of this handmade instrument. For an altered pitch, give its underlying natural degree without the accidental. Do not identify the song or transcribe the performance.

Write only /workspace/answer.json as a JSON object with exactly one field named "keys". Its value must be an array of exactly 24 JSON integers in the range 0 through 7. Use front F1 through F14, then rear left L1 through L5, then rear right R1 through R5, in numerical order within each row. Repeated labels are allowed.

Level 1 requires the exact set of zero positions. Level 2 also requires all front entries correct. Level 3 also requires both rear rows correct. The binary reward is 1 only for level 3, otherwise 0. Lower levels are diagnostics. Missing files, extra or duplicate fields, invalid JSON, non-integers (including booleans), and files over 65536 bytes receive 0.
