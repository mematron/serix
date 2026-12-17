# Design iterations

1.6 note, December 2026: PARAM-MICRO, the single-glyph system, is now the headline. It writes into one Original Library glyph's own outline at microscopic precision instead of composing glyphs. The folding iterations below are the record of how the work got here; the 1.5 system is archived in legacy-1.5/.

# Morphological design iterations

The corpus and thresholds were specified before the experiment. The same 60 originals and single-scalar edits were retained throughout. These are development checks, not an independent held-out study.

1. Thin-scale family set: long inputs could fall below the alpha detection threshold at a fixed raster viewport. The test stopped during the long group. The failed log is retained. Replaced the thin scales with denser branch scales so long glyphs remain visible.
2. Wide placements with denser scales: drawing-fit rendering passed. Median edit hull IoU 0.5994. All 1,770 original-pair comparisons were below 0.95. The images were visually too dispersed for the intended sigil aesthetic.
3. Final candidate: multiply all placement vectors by 0.65, keeping byte disambiguation and finite family vocabulary. Retain the denser scales and drawing-fit measurement. This improves visual cohesion while retaining the predeclared diversity criteria. Only the final catalog is normative. See the final JSON and validation log for measured results.

The initial fixed-viewport measurement and the final drawing-fit measurement are different render procedures; no direct numerical comparison is claimed for iteration 1. Adjacent letterforms can overlap or remain disconnected. A visually single connected contour is not guaranteed.
