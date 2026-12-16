# SERIX 1.4

**Geometry as information. Geometry as computation.**

SERIX explores geometry as a medium for storing information and performing computation.

[Try SERIX live](https://mematron.github.io/serix/) (the live site may still be running an earlier release until 1.4 is published).

## The shape of things

I am an artist first. SERIX grew from my interest in the relationship between form, information and computational power. I want the structure of a symbol to embody the information itself.

## Two implementations, one principle

**Morphological Folding (1.4).** Fold text up to 65,536 UTF-8 bytes into a composite of my original SERIX glyphs. The letterforms, orientations and nested placement encode the complete message and its integrity check. Download the SVG and unfold it with the folding tool or with Python. Keep the vector structure intact. The format provides no encryption.

**G16.** An experimental computational alphabet derived from my 52 original SERIX glyphs. Their geometry defines data patterns and reversible operations on a 16 × 16 grid. Changing the order of operations can change the result. The G16 execution rules remain unchanged.

## Explore

- [The folding tool](index.html)
- [G16 Computational Playground](g16.html)
- [Research white paper](paper.html)
- [White paper PDF](SERIX_White_Paper_v1.4.pdf)
- [Reproducibility materials](downloads/SERIX_v1.4_Reference.zip)

Created by Jason German (aka Mematron).

*Shape is syntax. Structure is memory. Transformation is computation.*

## Tested

- 1,511 Python round trips, including 1,500 seeded Unicode cases.
- Eight browser export and fresh-page import cases, including 65,536-byte ASCII and emoji inputs. Each SVG matched the Python encoder.
- 200 additional seeded cross-engine cases.
- Renamed internal path IDs and reordered sibling elements preserved recovery in both decoders.
- G16 regression passed with 52 unique masks, 18,304 programs compared across Python and JavaScript, and 7,021 order-sensitive comparisons.

The test coverage applies to the supplied font, defined vector profile and Chromium. Longer inputs remain bounded by the 65,536-byte implementation limit. These results do not establish arbitrary image recognition, compression advantage, or general-purpose or quantum computation.

## Use the folding tool

Open index.html locally in a browser. Type or paste the text. Unfold to recover its contents. Download SVG, then reopen the generated vector in a fresh page. The two branch buttons expose the recursive geometry one level at a time. Whole glyph returns to the complete composition.

The process is local and requires no network, external font installation or backend. Browser text fields normalize line endings to LF. When importing a glyph encoded by Python, use Download recovered text to preserve the exact original UTF-8 bytes, including CR and NUL.

Keep the SVG in its original vector structure. Flattening, rasterization and some optimizers destroy information. CRC-32 detects many accidental modifications but is not authentication.

## Reproduce

Run with Python 3.10 or newer, with assertions enabled. No third-party Python package is required for text folding or decoding.

```sh
python build_catalog.py
python build_studio.py --check
python test_morphology.py
python morphology.py fold examples/cat.txt cat.svg
python unfold.py cat.svg recovered.txt
```

For browser tests, install Playwright and Chromium, or set CHROMIUM_PATH to the location of a compatible browser executable.

```sh
python -m pip install playwright
python -m playwright install chromium
python test_browser.py
```

Run the separate G16 tests with fontTools 4.61.1 and Node.js.

```sh
cd G16
python -m pip install fonttools==4.61.1
python verify.py --font --js
```

See [SPECIFICATION.md](SPECIFICATION.md) for the byte mapping, recursive transforms, SVG grammar and checks. See validation-python.txt and validation-browser.txt for the observed results.

## Publish

The package is the Version 1.4 candidate website. Extract it to a staging directory and publish its contents in the existing GitHub Pages publishing directory. Retain the same folder layout. The front page is self-contained, but the paper, examples and download links require the other packaged files. Preserve any repository-level license, history and unrelated files. Review before deploying. The legacy-1.3 folder includes the earlier radial decoder and sample for access to existing 1.3 glyphs. G16/ includes the unchanged prior interpreter, font, specification and checks.

The inner downloadable reference archive contains the same folding code, original font, examples, tests, paper and documentation. It excludes the legacy radial folding tool and the nested reference download itself. The complete deployment package includes both.
