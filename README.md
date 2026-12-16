# SERIX 1.5

**Geometry as information. Geometry as computation.**

SERIX explores geometry as a medium for storing information and performing computation.

[Try SERIX live](https://mematron.github.io/serix/) (the public site may still be running an earlier version until this candidate is independently reviewed).

## The shape of things

I am an artist first. SERIX grew from my interest in the relationship between form, information and computational power. I want both the structure of a symbol and its overall form to embody the information itself.

## Two implementations, one principle

**Morphological Folding (1.5).** Fold text up to 65,536 UTF-8 bytes into a composite of my original SERIX glyphs. Letterforms, orientations and physical placement store the bytes; recursive arrangements change the overall shape with the content. Keep the SVG intact to recover the original text byte for byte. No text is stored in metadata. This is classical vector encoding, not encryption.

**G16.** An experimental computational alphabet from my 52 original SERIX glyphs. Their geometry defines data patterns and reversible operations on a 16 by 16 grid. Changing the order of operations can change the result. G16 remains a separate classical experiment.

[The folding tool](index.html) | [G16 playground](g16.html) | [Paper and addendum](paper.html) | [White paper (web page)](white-paper.html) | [White paper PDF](SERIX_White_Paper.pdf) | [Addendum PDF](SERIX_White_Paper_v1.5_Addendum.pdf) | [Reference downloads](downloads/SERIX_v1.5_Reference.zip)

Created by Jason German (aka Mematron).

*Shape is syntax. Structure is memory. Transformation is computation.*

## Tested, not promised

- 128 paired glyph states and 256 distinct transform tuples. All 256 byte values exercised.
- 1,511 valid UTF-8 Python round trips, including 65,536-byte ASCII and emoji inputs. 208 cross-engine deterministic SVG and recovery checks in Node with an XML DOM shim. 207 additional cross-engine cases passed in Chromium using its native DOMParser, including both full-capacity inputs. The full UI test was also completed independently by Muse in Chromium: 8 export/import cases matched Python exactly, renamed and reordered glyphs decoded, 200 cross-engine seeded cases passed, and over-limit and altered SVGs were rejected.
- 60 original texts and their one-Unicode-scalar edits yielded median convex-hull IoU 0.6225. None of 1,770 distinct-original comparisons reached the 0.95 near-identical threshold. The result applies only to this corpus and metric.
- G16: 52 unique masks, 18,278 exhaustive programs through two operations plus 26 length-limit cases (18,304 total), 7,021 of 8,450 order-sensitive comparisons. Frozen G16 file checksums passed.

The intact vector structure has a unique inverse. Visible outlines can still resemble one another, especially after flattening, resizing or rasterization. Shape-diversity tests are empirical, not a proof of uniqueness of every rendered image.

## Open the folding tool

Open index.html in a modern browser. The page is self-contained and requires no installed font or network connection. Type or paste any nonempty valid Unicode text within the byte limit. Use Unfold glyph to recover it, Download SVG to save it, and Open SVG to import it again. The branch controls allow inspection of individual recursive subtrees. Download recovered text gives the exact original bytes even if a textarea normalizes line endings.

Keep the nested SVG groups and transforms intact. Flattened or optimized artwork might be impossible to recover. CRC-32 detects many accidental changes, but is not authentication. The implementation is not a compression algorithm. G16 cannot execute folded text objects.

## Reproduce

Python 3.10+ with assertions enabled. The codec uses the standard library only.

```sh
python build_catalog.py
python build_studio.py --check
python test_morphology.py
python morphology.py fold examples/cat.txt cat.svg
python unfold.py cat.svg recovered.txt
```

Cross-engine check in Node 18+ (test-only dependency xml-js and its sax dependency):

```sh
npm install --no-save xml-js
python test_cross_engine.py
```

Real browser regression (required before publication):

```sh
python -m pip install playwright
python -m playwright install chromium
python test_native_dom.py
python test_browser.py
```

Or set CHROMIUM_PATH to an installed compatible browser executable. The test performs export, import into a fresh page, byte-level comparison to Python, mobile width check, branch navigation, Unicode, checksum/error handling and capacity boundaries. The isolated native DOMParser test passed. In Gots' environment the Chromium runner crashed opening the rendered pages; in Muse's environment the full UI regression ran to completion and passed, so the UI results above are full UI results.

Silhouette experiment (requires Inkscape CLI, Pillow, NumPy and SciPy):

```sh
python -m pip install pillow numpy scipy
python measure_silhouette.py
```

The fixed corpus, thresholds, metric, individual pairs and summary are included. See DESIGN_ITERATIONS.md for the development iterations. The metric uses actual SVG renderings, isotropic scale normalization, centered ink boxes and convex-hull overlap. It does not match rotations or reflections.

G16 regression:

```sh
cd G16
sha256sum -c SHA256SUMS
python -m pip install fonttools==4.61.1
python verify.py --font --js
```

See SPECIFICATION.md, catalog.json, the validation logs, and MUSE_REVIEW.md. The 1.5 paper addendum supplements the archived Version 1.4 paper.

## Archive and publication

Earlier incompatible profiles (1.3, 1.4) are kept in this repository under legacy-1.3/ and legacy-1.4/ for reproducibility; the site presents only the current version. Each decoder reads its own format. Recover old text using its own decoder and refold if conversion is desired.

Extract the complete deployment ZIP into a staging directory and preserve its relative paths. The inner reference ZIP excludes nested ZIP downloads and is for reproducibility, not as a complete website. Retain existing repository history, license and unrelated files. Publish only after the independent browser regression and review pass.
