> **▶ Live site: [mematron.github.io/serix](https://mematron.github.io/serix/)**: fold text into a glyph in your browser (SERIX 1.3), run the G16 executable alphabet, and read the white paper as a web page.
>
> **The paper as a page: [mematron.github.io/serix/paper.html](https://mematron.github.io/serix/paper.html)** · **G16 playground: [mematron.github.io/serix/g16.html](https://mematron.github.io/serix/g16.html)**

# SERIX

Geometry as information. Geometry as computation.

SERIX explores geometry as a medium for storing information and performing computation.

[Try SERIX live](https://mematron.github.io/serix/)

## The shape of things

I am an artist first. SERIX grew from my interest in the relationship between form, information and computational power. I wanted to explore how a symbol could embody the information itself, rather than merely represent it. SERIX comes from [Integument](https://store.steampowered.com/app/2138990/Integument/), my interactive microscope illustration of the creatures that live on the surface of your skin. In that world it is the programming language of the quantum computers hooked up to the Nano Sphere Microscopes, the machines that image those microscopic creatures in real time.

## Two implementations, one principle

### Text Folding

Fold any UTF-8 text up to 65,536 bytes, including multilingual text, emoji and whitespace, into a single composite glyph saved as an SVG. Open the glyph in the live studio, or run `unfold.py`, to recover the original text byte for byte. The recoverable information is encoded in the radial geometry of the glyph, not in hidden metadata. Text Folding is classical vector encoding, not encryption.

### G16

An experimental computational alphabet derived from my 52 original SERIX glyphs. Their geometry defines data patterns and reversible operations on a 16 by 16 grid. Changing the order of operations can change the result. G16 is not yet a general-purpose programming language.

## Explore

- [Text Folding Studio](https://mematron.github.io/serix/)
- [G16 Computational Playground](https://mematron.github.io/serix/g16.html)
- [Research White Paper](https://mematron.github.io/serix/paper.html)
- [Source Code and Downloads](https://github.com/mematron/serix)

Created by Jason German (aka Mematron).

Shape is syntax. Structure is memory. Transformation is computation.

## Tested, not promised

Text Folding
- The supplied sample glyph decodes exactly to its original text.
- The word `cat` passes browser-based folding, unfolding and checksum verification.
- A mixed Japanese and English SVG export decodes exactly using the standalone Python decoder.

G16
- 52 unique geometric masks.
- 18,304 programs checked across Python and JavaScript.
- 7,021 order-sensitive comparisons.

## Technical documentation

# SERIX 1.3 • Text folding

Jason German (Mematron) · Integument

Open index.html in a browser. For GitHub Pages, put that one file in a new folder such as serix/ inside your publishing directory. Visit that folder's URL. No server code, external fonts, installation or network requests are required. The page contains the outline data, which will be visible to visitors.

1. Replace the sample with text. The glyph changes as you type.
2. Choose Unfold glyph to compare decoded text with the current input.
3. Choose Download SVG. Open a fresh page on another device and choose Open SVG to recover the message. Opening a valid file replaces the current input.
4. For independent verification run `python unfold.py glyph.svg > recovered.txt` in a shell with binary-safe redirection. Python checks the data strokes and CRC only. The browser also regenerates and compares the SVG.

## Technical addendum to v1.2

The original paper, font, Python interpreter and HTML experiment remain together in G16/. Their uppercase operations and lowercase literal still apply there. The new page uses a separate reversible text format. It does not execute input as a program.

The central ornament uses up to four ASCII letter outlines from ASCIISuperuser with checksum-based rotation and extra outline choices for short or non-Latin input. The outer strokes encode all text, including whitespace and non-Latin characters. No copy of the message is placed in metadata. The center alone cannot recover the text.

Encode the browser text field as UTF-8, without trimming or Unicode normalization. Browser line endings become LF. Append a big-endian CRC-32 (as in zlib). For each byte, draw the high nibble and then the low nibble as radial lines of length 5 plus the nibble value. Coordinates are rounded to hundredths and stored as integers in a group scaled by 0.01. Start at radius 166 and add 26 per ring. Each ring fits floor(0.62 × radius) bytes. Space the strokes evenly clockwise from the top, using only the bytes remaining for a partial ring. Read in path order, inner ring first. Round each length to the nearest unit and subtract 5. Pair nibbles, verify the checksum and decode UTF-8.

This is classical vector encoding. The SVG grows with the message and generally takes more space than plain text. CRC detects accidental damage and offers no authentication or privacy. Keep the original SVG bytes. The browser expects the exact exported format and can reject reserialized files. Screen captures, printouts and raster images are unsupported.

## Verification

Chromium tests covered cat, ice cream, whitespace only, combining marks, a leading U+FEFF, emoji, markup characters, repeated multilingual paragraphs and 65,536 ASCII bytes. Each export was decoded in a fresh browser context at a 390-pixel viewport and checked independently with Python. The browser rejected a modified file and blocked a 65,537-byte input. Other browsers and live hosting were not tested.

Try sample.svg with Open SVG. Its expected UTF-8 output is in sample.txt.
