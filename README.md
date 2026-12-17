# SERIX 1.6

SERIX is a quantum computer language drawn as glyphs. I invented the alphabet in grammar school, and it grew into a language around 1984. In Integument, my video game on Steam, SERIX is the language the quantum computers attached to the Nano Sphere Microscopes are programmed in. The systems in this repository are classical experiments with it. They claim no quantum execution.

Site: https://mematron.github.io/serix/

## The systems

**PARAM-MICRO (1.6), the single glyph.** One glyph from the Original Library carries text inside its own outline: the original curves are subdivided, and the added endpoints hold data in microscopic coordinate offsets, at most 0.000016777215 font units per axis, invisible at any rendering size. The file must survive intact and exact; rounding, optimizing, or rasterizing destroys the data. Every one of the 52 glyphs has been demonstrated carrying 12,582,900 bytes in a single writing with the package under downloads/, independently reproduced from this repository (see verify-12m.log). There is no fixed cap; the file grows with the load. The web studio folds up to 2,000,000 bytes, a limit set so a fold cannot crash a browser.

**PARAM-HD.** The visible counterpart: data as bends in the glyph itself. The letter w is the recommended carrier at 175 bytes, R the tested maximum at 196 bytes.

**G16.** The computational alphabet: glyphs run as programs on a 16 by 16 grid, 18,304 programs checked, both implementations agreeing, every program reversing exactly. Unchanged since its first publication.

**Earlier systems.** Morphological Folding (1.5), which composed glyphs into a single composite symbol up to 65,536 bytes, is archived in legacy-1.5/, with 1.4 and 1.3 beside it. Each archive keeps its own decoder; each format reads only itself.

## Run the studio

Open index.html, or serve the folder: `python3 -m http.server` and visit the page. Choose a Library glyph, fold text, save the SVG, unfold it back. The studio is self-contained and needs no network.

## Limits and requirements

The web studio folds up to 2,000,000 bytes from a file; pasting into its box stops at 262,144 bytes. Reading glyphs on the web has no size limit. The downloadable package, run on your own computer, folds any size: its studio page carries no fold limit, and its codec (micro52.js, micro52.py) folds files directly. Memory grows with the load, measured on a server processor: about 320 MB at 2,000,000 bytes, about 865 MB at 12,582,900 bytes, about 1.42 GB at 22,083,465 bytes. The package README states the same figures with instructions for large folds.

## Reproduce the results

Python 3 (standard library only) or Node for the JavaScript codec.

- `python3 test_small.py` and `node test_small.js`: small-input round trips and damage cases, both engines.
- `python3 test_axis.py`: the scalar lattice over all 16,777,216 axis states.
- `python3 test_large.py`: large-load round trips.
- `python3 generate_sample.py A out.svg --bytes 12582900`: regenerate any glyph at the demonstrated load, byte for byte, and verify it against the ledger.
- `python3 unfold.py glyph.svg out.bin`: recover a payload.

## Downloads

- White paper, new edition: white-paper.html, or SERIX_White_Paper.pdf.
- Reference package: downloads/SERIX_v1.6_PARAM_MICRO_52_Core.zip, the codec, studio, specification, examples, and validation ledger.
- The normative format definition is SPECIFICATION.md (SERIX-MORPH-1.6-PARAM-MICRO-52).

Original SERIX concept and artwork by Jason German (Mematron). Shape is syntax. Structure is memory. Transformation is computation.
