> **▶ Live site: [mematron.github.io/serix](https://mematron.github.io/serix/)** — run the G16 playground in your browser, read the white paper as a web page, or download the full package.
>
> **The paper as a page: [mematron.github.io/serix/paper.html](https://mematron.github.io/serix/paper.html)**

# SERIX G16 · Proposed computational alphabet 0.1

Original glyphs by Jason German (Mematron) for Integument. This experimental interpretation assigns roles by case. It derives the locations affected by each glyph directly from its contour geometry. The assignment of roles, grid size, traversal and shift rule are design choices. The font contains no preassigned executable semantics.

## Run

Open SERIX_G16.html offline. With Python 3.10 or newer run `python serix.py ABa` or `python serix.py --test`. These use the embedded or bundled tables. To regenerate glyphs.json in a working copy, install fonttools (tested with 4.61.1) and run `python serix.py --derive /path/to/ASCIISuperuser.ttf`. The original TTF is included as a reference. Run python verify.py --font --js with fontTools 4.61.1 and Node.js 24.24.0 to reproduce results.txt without overwriting the table. The HTML contains a frozen copy of the same table.

Reference font ASCIISuperuser.ttf, 1,000 units per em. SHA-256 `acf912f0658b864eb8857197376c7ff1090e86d5364c2e09d72176d070fc032e`. Reject changed font bytes when deriving this edition. Keep this digest and the profile version alongside the case-sensitive source text. Font appearance on screen, installed fallback fonts and keyboard layout never enter evaluation.

## Definition

1. Resolve ASCII A–Z and a–z by the font's Unicode cmap. Use unhinted TrueType outlines, y positive upward. Expand implied on-curve midpoints. Close each contour. Replace each quadratic by 16 chords through equal parameter steps from 0 to 1. Preserve straight segments.
2. From the resulting vertices calculate the bounding-box center (cx, cy) and the longer side S. The JSON square stores [cx, cy, S]. For row r and column c in 0 through 15, sample x = cx + (2c − 15)S/32 and y = cy + (15 − 2r)S/32. Ignore advance and bearings.
3. Cast a ray right. Count edges whose lower y is inclusive and upper y exclusive and whose intersection lies strictly right of the sample. Add one for upward edges and subtract one for downward edges. Nonzero winding sets the bit. Index i = 16r + c, most significant bit first. Store as 64 lowercase hexadecimal digits, retaining leading zeros. The JSON path uses font-space SVG commands, with y increasing upward.
4. A program matches [A-Z]{0,64}[a-z] exactly. Reject whitespace, punctuation, spaces and all other forms. The final letter initializes a 256-bit register to its mask. Apply preceding letters right to left. An uppercase letter gathers the ascending list p of set-bit indices of its own mask. With n entries and C original closed contours, copy old[p[j]] to new[p[(j+C) mod n]] simultaneously for all j. Copy all other bits unchanged. Invert with −C in reverse execution order.
5. An operation moves zeros as well as ones. It preserves the count of ones. Because 0 < C < n, each selected position moves, so distinct uppercase masks imply distinct permutations. Different programs can still have equal results. A recovered pattern cannot reproduce the original artwork. Preserve the source and font for that. This separate classical profile does not change HFS v1.1 integer syntax or imply quantum execution.

## Dictionary

Every row pairs two independent keys for convenience. Use glyphs.json for the precise cell addresses. Uppercase columns show affected cells and forward shift. Lowercase shows the complete literal.

| Operator | Cells | Shift | Literal | Ones | Literal hex |
|---|---:|---:|---|---:|---|
| A | 33 | 7 | a | 30 | `00000000040004000600080000005000100093809000920013ff080000000000` |
| B | 34 | 8 | b | 46 | `3f801c0006c001a040500020002000004240420023001f0003fe020002000000` |
| C | 42 | 5 | c | 36 | `000001e82800010441200100010011001f8010801080008000f0200820040002` |
| D | 30 | 4 | d | 21 | `0000000000000000000010f018004100200020004000004880200000001f0000` |
| E | 33 | 4 | e | 29 | `008000000000a80084008500140004002a008200420001000100019e00400040` |
| F | 34 | 8 | f | 26 | `0000000003000a00060004000c008600da000200000021800060000e00000000` |
| G | 49 | 8 | g | 29 | `0000000000000400040004000400044004008480dc80450005ff000000000000` |
| H | 42 | 4 | h | 18 | `0000000000000000000004400000010000408d008100d800003c000000000000` |
| I | 35 | 6 | i | 25 | `000000000000300020005000500040008000a0009800a703003c000000000000` |
| J | 19 | 5 | j | 29 | `0800140014001400100018005000740010001800100010001000100016000068` |
| K | 41 | 5 | k | 29 | `00000100800080008000800080c080008000f800800084008000cf00001e0000` |
| L | 24 | 4 | l | 19 | `100010000000080008000800000004001000100010000000200000001700007c` |
| M | 39 | 5 | m | 42 | `00000300008026104700028081908110c300790001001000120017e110000000` |
| N | 53 | 5 | n | 30 | `0000000000000c001c004600820081008080800044007f804407000000000000` |
| O | 30 | 6 | o | 36 | `0000000000000fe018c060400000504010001800100070c01f1f000000000000` |
| P | 22 | 3 | p | 27 | `00f80404080000000000000020000000400042000000260090008000e3c18000` |
| Q | 38 | 5 | q | 33 | `0000070000000800002000201fa00020382003a040200020007f002000000000` |
| R | 58 | 6 | r | 50 | `01ffc50861082508510011ff01800a0008000200000004e04000680000002000` |
| S | 35 | 7 | s | 62 | `01c00ff810081e004380006081a081a0c08071c01c4000400040431e6b003800` |
| T | 45 | 10 | t | 34 | `0000197842000000400860006000e000c000c0000000400040006f8020180000` |
| U | 44 | 7 | u | 37 | `000003c00b0000801c309e100220020006000600060006000600021800060000` |
| V | 52 | 9 | v | 34 | `0000000000000f001080104000401940830081808100c39f3800000000000000` |
| W | 31 | 5 | w | 23 | `0000000000001100400083c00840020022400800007000072400000000000000` |
| X | 42 | 7 | x | 26 | `000000000000008020804000100004003f8084008400828f8100000000000000` |
| Y | 38 | 5 | y | 27 | `000000800f00008010801200820082008a003c00006024000200020000000000` |
| Z | 31 | 5 | z | 27 | `0000000002000600030001104100400062001200020002503910049000000000` |

## Expected outputs

- a gives `00000000040004000600080000005000100093809000920013ff080000000000`
- Aa gives `00000000002004000600080000005000100893800000024083ff400006000000`
- ABa gives `00800000002004000600080000005000100891800000024083ff020006000000`
- BAa gives `00000008002004000600080000005000100891800000024083ff420004000000`
- Dk gives `00000100800080008000800080c080008000f800800084008000cf00001e0000`

Unchanged pairs across this alphabet are Dk, Dl, Fl, Iq, Jd, Jh, Ji, Jj, Jn, Lt, Pj, Pl, Wl. The operation still changes some other inputs. No external state, lookup of arbitrary payloads, or host effects are part of evaluation.

## Version 1.2, revised 14 December 2026

The G16 rules and glyph table are unchanged. The revised demo verifies the recovered state and rejects excess characters. Run the checks without Python optimization. The 18,304 programs include the exhaustive set through two operations (18,278) and 26 cases at the maximum length. The additional substring calculation uses the same masks. The JavaScript comparison runs in Node with simulated page controls. File checksums apply to the unmodified files extracted from this ZIP.
