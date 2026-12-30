# Reconstructing the reverse walk

The source is one continuous walk beginning at source second 858 in the working excerpt, sampled at 20 fps. The 15 selected 80-frame windows are disjoint. Each input block starts with 10 slate frames. Scene frames of block j are 90j+10 through 90j+89 inclusive (zero-based). Match the travel through the narrowing lantern corridor, wall signs, open gate, red railing, ring-handled partition and exhibition panels. Use camera rotation at the gate to distinguish the two directions of the same door. The first and last clips come from the lantern corridor and display panels respectively. No guide image is supplied.

The solution sorts the source windows by decreasing start time. The closest starts differ by 100 frames, leaving at least 20 omitted frames. The order remains identical if each time boundary is perturbed independently by up to 9 frames. This proves the chronological key is unique, not that any arbitrary crop can be uniquely localized by a human. There is no partial credit. The near-static exhibit views and gate turn are the most ambiguous visual links.

The original seven-anchor version was solved 6/6. We removed the explicit anchors and tested the complete longer chain. The signed-overlap control is a separate local experiment and does not supply any hints to the solver.
