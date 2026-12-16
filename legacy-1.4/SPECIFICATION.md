# SERIX Morphological Folding 1.4

Profile: SERIX-FOLD-1.4. Original artwork and font by Jason German (Mematron). The following encoding convention is an experimental classical implementation.

## Input and alphabet

1 to 65,536 valid UTF-8 bytes. Encode without Unicode normalization or trimming. The browser textarea uses LF for typed or pasted line endings. The Python encoder accepts exact original UTF-8 bytes. Reject invalid UTF-8 and invalid Unicode rather than silently replacing it.

The source font fingerprint is acf912f0658b864eb8857197376c7ff1090e86d5364c2e09d72176d070fc032e (SHA-256). It is the same ASCIISuperuser font and outline table used by G16.

Keys K = ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz. For a byte in ASCII A–Z or a–z, use that key at rotation 0 degrees. Otherwise j is its zero-based position among the 204 nonletter byte values in ascending numerical order. Use K[j mod 52] at 72 × (1 + floor(j/52)) degrees. The 256 pairs are distinct. Four of the 260 theoretical pairs are unused.

The catalog contains only reusable original outline and normalization data plus the public byte mapping. The SVG contains the subset of shapes actually used. Normalize a source path with scale(0.001 -0.001) translate(-cx -cy), using the center from the frozen G16 square field. Apply the local byte rotation to the normalized shape. The intrinsic path and actual transforms determine the byte.

## Fold and unfold

Append CRC-32 (zlib-compatible) over the UTF-8 data as four unsigned big-endian bytes. All bytes, including the integrity check, are represented with the same shape rule.

Recursively bisect the byte array at ceil(n/2). A leaf contains one embedded outline instance with its rotation. A parent places the left and right children using the exact transforms below, starting at depth zero. Each child is scaled then translated according to SVG transform-list semantics.

| Depth | Left placement | Right placement |
|---|---|---|
| Even | translate(-0.19 -0.06) scale(0.65 0.91) | translate(0.19 0.06) scale(0.65 0.91) |
| Odd | translate(0.06 -0.19) scale(0.91 0.65) | translate(-0.06 0.19) scale(0.91 0.65) |

The resulting overlapping glyphs are recursively nested and use a single fill. Branch identity is defined by child transform. Decode each leaf by resolving its local path reference and matching the outline, normalization and rotation. Concatenate left before right at every parent. Confirm the tree is balanced as defined above. Separate the last four bytes, verify CRC-32 and validate UTF-8. Return the exact remaining bytes.

## SVG contract

Root SVG has namespace http://www.w3.org/2000/svg and exactly viewBox="-0.72 -0.72 1.44 1.44", width="1024", height="1024", fill="#cb963b". Its children are one defs and one root g. The defs elements are unique path definitions with attributes id, d and transform. IDs can be renamed consistently. The exact d and transform must identify one normalized catalog shape. All definitions must be used.

The root g has no attributes. Every other g has one transform attribute with the prescribed parent-side placement. A g has either one use element or two g children. A use has exactly href and transform attributes, with a local #reference and rotate(0), rotate(72), rotate(144), rotate(216) or rotate(288). Its key and rotation must identify a used pair. No SVG text, data attributes, comments, scripts, external references or independent payload elements are part of the profile. Do not load an imported file into a live DOM. Decode and validate it as XML, then render the reconstructed data using the local catalog.

Whitespace and ordering of the two geometry-bearing children may vary. Path IDs are arbitrary strings matching the implemented identifier grammar. The browser and Python decoders use shared outline data from the source font. They do not recognize arbitrary transformed or simplified vector paths. SVG XML formatting tolerance has limits. Retain exports intact.

Bounds: input SVG 24,000,000 bytes at file import, 65,540 leaves, depth 17. A file exceeding the cap is rejected. The UTF-8 payload byte limit is 65,536. All text leaves and CRC-32 leaves render as actual glyph geometry. The geometry is not cryptography or lossless compression. Rendering to pixels or merging overlapping shapes into a flat outline may destroy the boundaries required for exact inversion.

## Known answer

```text
cat     63 61 74
CRC32   9e 5e 43 a8
Leaves  c(0) a(0) t(0) C(216) Q(144) C(0) M(216)
```

The exact reference SVG is examples/cat.svg. The matching result is examples/cat.txt. The shape of each branch can be inspected in the studio. All leaf shapes belong to the payload or its integrity check. No surrounding data rings exist.

## Relationship to earlier releases

V1.3 placed recoverable UTF-8 data in radial strokes, with a separate center ornament. Those old files use the archived decoder. The current format is intentionally incompatible with 1.3. Convert by recovering old UTF-8 and refolding with 1.4. The original G16 profile and its white paper remain archived. Morphological Folding does not execute the input as a G16 program. Recursive generation of executable operators and partial reconstruction from missing vector elements remain open research questions.
