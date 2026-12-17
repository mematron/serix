# SERIX-MORPH-1.6-PARAM-MICRO-52
Normative specification, 16 December 2026  
Original SERIX concept and artwork: Jason German (Mematron)

## Scope and profile identity

MICRO-52 is the single-glyph precision-outline branch for all 52 case-sensitive Original Library slots (A through Z and a through z). The Original Library remains immutable. Profile identifiers are `SERIX-MORPH-1.6-PARAM-MICRO-52-A`, `...-B`, through `...-z`. The suffix denotes a font slot, not a Latin letter shape. The 52 marker also separates the revised framing from the earlier A-only MICRO format. Those two encodings are intentionally incompatible. The profile is classical exact-vector encoding, not encryption, authentication, compression, or a G16 program.

One encoded writing is a single filled SVG path preserving all of that Library glyph's original contour subpaths. Additional endpoints lie on exact rational subdivisions of original line/quadratic segments before their microscopic displacements. There are no rings, extra paths, hidden text fields, glyph tiles or chains. The tag selects the immutable reference profile and contains no payload bytes.

## Reference and calibration

The supplied original catalog.json and ASCIISuperuser.ttf are byte-identical to the archived Original Library. Their SHA-256 hashes are in references.json and SHA256SUMS. build_references.py independently normalizes each source path to absolute M/L/Q/Z in y-down coordinates on a source lattice of eight ticks per font unit. H/V become L; nonzero implicit closing lines become explicit L before Z. No artwork is simplified or redrawn. The frozen references.json contains each calibrated path, contour count, control-polygon weight and fixed padded viewBox. All 52 normalized source outlines were compared with raw Library renders.

Let the source control polygon of each L or Q segment have positive integer L1 length w in source ticks, and W be their total. All 52 selected outlines have nonzero total weight, and there are no zero-weight individual segments. For N carriers, segment i is assigned floor(N*C_i/W)-floor(N*C_prev/W) inserted endpoints where C_i is cumulative weight. Subdivide that segment into p=k+1 equal parameter subintervals. The number of points assigned and their order depend on N and the immutable artwork, not on any metadata. Simpler glyphs receive more subdivisions per original segment at the same payload.

For line A,B, the endpoint at parameter j/p is ((p-j)A+jB)/p. For quadratic A,B,C, the endpoint is ((p-j)^2 A+2j(p-j)B+j^2 C)/p^2. The exact subcurve control for subinterval j, r=j-1, v=p-r, is (v^2 A+2rvB+r^2 C+v(B-A)+r(C-B))/p^2. These are exact rational de Casteljau-equivalent subdivisions, computed using integer recurrence in both engines.

Multiply each rational source coordinate by 125,000,000,000 to convert source ticks to 1e-12-font-unit ticks. Round the quotient to nearest integer, ties away from zero. Python uses arbitrary precision integers; JavaScript uses exact safe-integer recurrence where bounded and BigInt fallback for larger subdivisions, with BigInt rational rounding throughout. Output fixed coordinates fit JavaScript exact integer representation for all Library glyphs. No payload is decoded from the floating-point rendered image.

## Frame and capacity

For nonempty valid UTF-8 D, construct this frame:
- bytes 0..2: ASCII M52 discriminator.
- byte 3: padding count p in 0..5.
- bytes 4..11: big-endian CRC-64/ECMA-182 of D.
- bytes 12 onwards: D followed by p zero bytes, chosen to make frame length divisible by 6.

The CRC polynomial is 0x42F0E1EBA9EA3693, init 0, xorout 0, nonreflected, check value 0x6C40DF5F0B497347 for ASCII 123456789. No fixed-size length field: derive message length from six times the recovered carrier count minus 12 and padding. No arbitrary point-count, SVG-size or payload cap in the codec. Empty input is rejected. Integer, string, memory and storage limits of actual runtimes still apply; this is not a claim of physically unlimited capacity.

For each of the N six-byte words, the first three bytes are an unsigned 24-bit big-endian x value, the last three an analogous y value. A scalar state v in 0..16,777,215 has displacement 2*v-16,777,215 integer ticks. Add these residuals to the reference endpoint of each subinterval j<p, in source contour/command order. All original terminal endpoints, M and Z commands, and computed Q controls are exact fixed guards, not extra independent data. There is no free geometric decoration.

N=ceil((L+12)/6) for L payload bytes; for a specified point budget N, net payload is at most 6N-12. Without a point budget, this is a capacity formula, not a maximum. The decoder counts commands minus the calibrated original command count and reconstructs the same exact plan. Read six-byte words from the residuals; every residual must be odd and within the specified range. Validate all fixed coordinates, frame discriminator, padding, CRC and strict UTF-8. Require all expected coordinates and contour commands, no additions or omissions.

## Geometry and preservation

Each axis has 2^24 distinguishable exact states at spacing 2e-12 font units, and each added point carries 48 bits (6 bytes). Maximum displacement relative to rounded reference is 0.000016777215 font units per axis. With half-tick reference rounding included, the maximum Euclidean deviation from the exact subdivided source control polygon is sqrt(2)*(16,777,215+0.5)*1e-12 = 0.000023726566 font units. Bernstein basis coefficients are nonnegative and sum to one, so this bound also applies to corresponding parameters on the curve. This is a geometric proximity bound, not a universal topology, pixel-identity or perceptual proof. At extreme densities, some source subdivision endpoints can approach or coincide, especially near stationary tangents; recovery depends on exact ordered path structure, not distinguishing spatially separate points at a given display resolution.

The supported SVG wrapper has fixed namespace, calibrated viewBox, width and height 1024, fill #cb963b, and exact profile tag, in the generated order. Exactly one self-closing path with d, no other attributes/elements. Absolute M/L/Q/Z; exactly 12 fractional decimal digits, canonical integer part, no negative zero. ASCII whitespace inside the path token stream and around the wrapper is permitted. Arbitrary equivalent vector reserialization is not guaranteed. The exact integer inverse proves injectivity of the supported serialized path structure; raster silhouettes and arbitrary equivalent geometric renderings need not be unique.

### Fragility

A single tick change can make an axis off-grid. A legal-state alteration changes the recovered frame; integrity and structural checks reject the tested mutations. CRC-64 detects nonzero contiguous bursts up to 64 bits within the checked payload (a 48-bit carrier word); broader coordinated changes can collide or be intentionally valid re-encodings. CRC is not authentication or error correction. Rounding, ordinary SVG editing or optimization, tracing, simplifying, deletion, or converting to pixels can destroy the data even if the glyph looks the same. Rasterizing/printing/scanning does not preserve the required exact ordered numerical path. Retain the original SVG bytes; lossless archive/extraction is acceptable. The supported decoder cannot reconstruct from the rendered image.

## Demonstrated capacity versus theoretical extension

See the per-glyph validation.csv and validation.json. Every glyph's tested payload is recorded with actual SVG byte size, carrier points, source segments, exact SHA-256, both engines' round-trip outcomes and sampled large-file damage tests. A higher successful load is a new demonstrated capacity, not a new profile cap. At increased density, practical memory, runtime, file size, geometric spacing and renderer limits still matter; the codec cannot promise recovery from infinitely precise physical shape. The 52-glyph suite is finite empirical evidence, not a proof for every larger load. No native binary glyph compression format has been implemented.
