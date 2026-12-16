"""Generate the v1.5 PDF addendum and matching web article from one source."""
from pathlib import Path
import json,html
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
R=Path(__file__).resolve().parent
J=json.loads((R/'silhouette-summary.json').read_text())
assert J['pass']
pages=[
("The shape of information","Revised morphological folding",[
("Abstract","SERIX is an exploration of geometry as a medium for information and computation. Version 1.5 extends the classical text-folding system defined in Version 1.4. Each packet byte is represented by an original SERIX outline, its intrinsic orientation and a data-bearing physical placement. Recursive branches also select content-dependent arrangements. The result is an intact composite vector glyph with an exact inverse. Its visible shape varies with the message. The G16 computational alphabet is unchanged."),
("Author's note","I am an artist first. My interest in SERIX is not simply in representing information with a symbol. I want the structure of the symbol and its overall form to embody the information itself. Version 1.5 is my next step toward that idea. The glyph is the data, in the precise sense that its preserved vector structure reconstructs the original bytes."),
("Scope","This technical addendum accompanies the December 2026 Version 1.4 paper. SERIX originated in Integument, where quantum computers use SERIX. The implementations described here are classical experiments. This addendum is a candidate for independent review.")
], "cover"),
("Data in the glyph","From fixed placement to content-dependent form",[
("What changed","Version 1.3 stored the message in radial strokes around an ornament. Version 1.4 replaced that representation with a balanced tree of transformed original glyphs, whose placement followed a fixed rule. Version 1.5 makes placement part of each byte's encoding and makes the arrangement of the tree content-dependent. The original 52 outlines remain the visual vocabulary."),
("Input and packet","An input is 1 to 65,536 strictly valid UTF-8 bytes. Text is not normalized or reduced to a vocabulary. The encoder appends four big-endian bytes of CRC-32/ISO-HDLC over the payload. Both payload and integrity bytes are represented by identical geometric rules."),
("128 paired states","There are 128 occupied outline/orientation states. Each has two possible placements, yielding 256 distinct leaf representations. The 52 ASCII letter bytes retain their own upright intrinsic letterforms, paired with 52 other bytes at the opposite placement. The remaining 152 byte values occupy 76 rotated outline pairs. Enclosing branches may rotate an upright intrinsic form."),
("Physical placement","The placement choice displaces a child outward and sideways by prescribed quantized increments. The decoder must recover the bit from the actual transform in order to recover the byte. There is no separate payload field, and the constant profile identifier carries no input data.")
],"byte"),
("A shape that changes with its contents","Finite geometric grammar and folding",[
("Balanced recursion","For a packet interval containing n bytes, a leaf occurs at n = 1. Otherwise split into ceil(n/2) bytes at role 0 and floor(n/2) bytes at role 1. The maximum packet has 65,540 leaves and depth 17. The two children are composed by one of 64 arrangement families."),
("Arrangement selection","A 32-bit FNV-1a accumulator over the exact subtree bytes, followed by two fixed modulo-2^32 mixing steps, selects a family from 0 to 63. Every branch uses its own sequence, including check bytes where present. The selection is deterministic and redundant; it can collide and must not be treated as a unique identifier."),
("Quantized vocabulary","Each family includes two roles with two displacement states, for 256 distinct physical similarity transforms. These are exact decimal translation, integer-degree rotation and positive isotropic scale. An internal child uses bit zero; a leaf uses its payload or CRC byte's placement bit. Each edge uniquely identifies its family, role and bit."),
("Safety envelope","Normalized outlines fit radius 0.72. Each catalog edge obeys sqrt(tx² + ty²) + 2.1s ≤ 2.1. Induction bounds the entire composite within radius 2.1. The exported viewBox is an invisible envelope. The folding tool may fit the visible ink for preview, which changes no stored data.")
],"geometry"),
("Reconstruction","The geometric structure has a unique inverse",[
("The decoder","Validate the profile, exact SVG grammar, normalized outline identities, local references and permitted transforms. Order each pair by geometric role. At a leaf invert the outline, intrinsic orientation and incoming placement bit. At each internal node validate balanced counts, bit zero on internal edges, and recalculate the family from recovered bytes. Check all definitions, depth, total size, CRC and strict UTF-8 before returning text."),
("Why recovery is unique","A valid leaf identifies exactly one byte. The finite edge vocabulary gives the ordered roles of every valid pair. By induction each pair identifies exactly one byte sequence. Thus two inputs with the same recoverable vector structure have the same ordered packet and the same payload. The claim is about a specified recursive vector representation, not about every possible mathematical description of a rendered shape."),
("What is preserved","Path ID renaming and sibling reordering preserve recovery when all references and transforms remain valid. A decoder does not use file name, sibling order or hidden text metadata to identify bytes. Noncanonical paths, unknown transforms, altered tree balance or incorrect integrity checks are rejected."),
("What is not preserved","Flattening, arbitrary optimization, rasterization, printing or merging overlapping contours may destroy the geometric relationships needed to decode. The picture may still be visually similar. CRC-32 is an accidental damage check, not encryption or authentication.")
],"inverse"),
("Validation","Visible diversity and independent reproducibility",[
("Codec tests","Python completed 1,511 round trips, including maximum-length ASCII and emoji and all 256 byte values across payload and integrity bytes. All 256 numeric edge transforms are distinct. Nine rename/reorder tests passed; malformed payload and geometry tests rejected invalid inputs. Python and JavaScript completed 208 cross-implementation cases with identical SVG bytes and exact recovery using Node and a test XML DOM shim. A further 207 cases passed using Chromium’s native DOMParser, including both full-capacity cases."),
("Visual experiment","The development corpus contains 60 originals spanning short words, phrases, multilingual text, whitespace, paragraphs and longer inputs up to roughly 4 KiB. Each was paired with a one-scalar substitution. Rendered alpha was thresholded at 32, fitted isotropically into a 112-pixel area on a 128-pixel grid and converted to a convex hull. IoU is intersection area divided by union area. Rotation and reflection were not normalized."),
("Results","The initial targets were median edit hull IoU at most 0.85, at least 75% of edit pairs below 0.95, and at most 5% near-identical original pairs (IoU at least 0.95). All were met on the final development corpus. This comparison does not establish universal visual uniqueness or raster recovery.")
],"results"),
("Limits and reproducibility","Separate research questions, separate claims",[
("G16 regression","The original G16 rules and glyphs are unchanged. The frozen file checksums passed. Its 52 unique masks, 18,278 exhaustive short programs and 26 length-limit boundary programs (18,304 total) agree across Python and JavaScript, with exact reversal. The operator swap study reports 7,021 order-sensitive comparisons out of 8,450. A folded text glyph is not a G16 program."),
("Limits","The final 1.5 candidate is a classical vector encoding. It does not establish quantum execution, general-purpose computation, encryption, authentication or compression advantage. The outer silhouette is a lossy projection. Different inputs may have visually similar outlines. Longer sequences can be dense or contain disconnected regions. The 65,536-byte exact recovery limit is separate from the shorter silhouette corpus."),
("Release status","Native DOMParser verification passed. Full browser UI verification was completed independently by Muse in a functioning Chromium: export and import matched the Python implementation exactly, including both full-capacity cases, renamed and reordered glyphs decoded, and altered and over-limit SVGs were rejected. In Gots' environment the Chromium runner crashed opening the rendered pages, which is why this step waited for an independent run."),
("Reproducibility","The reference archive includes the original font, catalog builder, normative specification, Python encoder/decoder, JavaScript engine and folding tool, sample SVGs with exact text, renders, tests, measured silhouette records and validation logs. The prior profiles remain separately readable. The validation record, specification and README identify commands and dependencies.")
],"repro")
]
# Accessible, text-native PDF. Embedded DejaVu font supports mathematical symbols.
sans='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV',sans));pdfmetrics.registerFont(TTFont('DVB',bold))
ink=colors.HexColor('#192027');gold=colors.HexColor('#a46d1d');dim=colors.HexColor('#5a6269');line=colors.HexColor('#dedbd3')
out=R/'SERIX_White_Paper_v1.5_Addendum.pdf'
c=canvas.Canvas(str(out),pagesize=letter)
c.setTitle('Holo-Fractal Symbolism / SERIX | Version 1.5 Technical Addendum')
c.setCreator('SERIX reference paper builder');c.setAuthor('Jason German (Mematron)');c.setSubject('Classical vector encoding with data-bearing placement')
c.setKeywords('SERIX, geometry, vector encoding, morphology, reversible reconstruction, G16')
W,H=letter
def para(s,x,y,w=500,size=10.0,leading=15,col=ink,font='DV'):
    p=Paragraph(html.escape(s),ParagraphStyle('p',fontName=font,fontSize=size,leading=leading,textColor=col,spaceAfter=0))
    ww,hh=p.wrap(w,1000);p.drawOn(c,x,y-hh);return y-hh
def rect(x,y,w,h,fill,stroke=None):
    c.setFillColor(fill);c.setStrokeColor(stroke or fill);c.rect(x,y,w,h,stroke=int(stroke is not None),fill=1)
def img(path,x,y,w,h):
    with Image.open(path) as im:iw,ih=im.size
    s=min(w/iw,h/ih);c.drawImage(str(path),x+(w-iw*s)/2,y+(h-ih*s)/2,iw*s,ih*s,mask='auto')
def section_title(t,y):
    return para(t,56,y,500,11.5,14,gold,'DVB')-5
for i,(title,sub,sections,kind) in enumerate(pages,1):
    c.bookmarkPage('p'+str(i));c.addOutlineEntry(title,'p'+str(i),level=0,closed=False)
    rect(0,H-9,W,9,gold)
    c.setFont('DVB',8);c.setFillColor(dim);c.drawString(56,H-36,'HOLO-FRACTAL SYMBOLISM / SERIX');c.drawRightString(W-56,H-36,'V1.5  |  TECHNICAL ADDENDUM')
    y=H-63;y=para(title,56,y,500,27,31,ink,'DVB')-4;y=para(sub,56,y,500,12,16,gold,'DV')-16
    if kind=='cover':
        y=para('Jason German (Mematron)   |   16 December 2026',56,y,500,10,14,dim,'DVB')-12
        # Two real rendered examples, normalized to the same visual panel.
        rect(56,y-154,500,154,colors.HexColor('#13151a'))
        img(R/'examples/cat.png',69,y-127,230,113);img(R/'examples/bat.png',313,y-127,230,113)
        c.setFont('DV',9);c.setFillColor(colors.HexColor('#e0b970'));c.drawCentredString(184,y-143,'cat');c.drawCentredString(428,y-143,'bat')
        y-=169
    for heading,body in sections:
        y=section_title(heading,y);y=para(body,56,y)-12
    if kind=='byte':
        y-=3
        rect(56,y-62,500,62,colors.HexColor('#f0eee8'))
        y2=para('128 outline / orientation states   ×   2 physical placements   =   256 byte values',68,y-10,476,12,16,ink,'DVB')
        para('Both dimensions are required by the inverse. The CRC bytes use the same representation.',68,y2-5,476,9,13,dim)
        y-=70
    if kind=='geometry':
        y-=3
        rect(56,y-60,500,60,colors.HexColor('#f0eee8'))
        y2=para('64 families   ×   2 child roles   ×   2 bit positions',68,y-10,476,12,16,ink,'DVB')
        para('Full generation algorithm and 256 literal transforms: SPECIFICATION.md and catalog.json.',68,y2-5,476,9,13,dim)
        y-=68
    if kind=='results':
        rows=[('One-scalar edits','60','0.6225','0.8325','0'),('Distinct original pairs','1,770','0.6202','0.9062','0'),('Within category','310','0.6090','0.8714','0')]
        cols=[56,224,298,376,441,556]
        hdr=['COMPARISON','PAIRS','MEDIAN','MAX','IoU ≥ .95']
        for j,hh in enumerate(hdr):
            rect(cols[j],y-23,cols[j+1]-cols[j],23,colors.HexColor('#e8e2d5'));para(hh,cols[j]+5,y-6,cols[j+1]-cols[j]-8,7.8,9,ink,'DVB')
        y-=23
        for k,row in enumerate(rows):
            for j,val in enumerate(row):
                rect(cols[j],y-22,cols[j+1]-cols[j],22,colors.HexColor('#f6f4ef') if k%2==0 else colors.white)
                para(val,cols[j]+5,y-6,cols[j+1]-cols[j]-8,8.5,10,ink)
            y-=22
        y=para('Renderer: Inkscape 1.4. Full per-pair data and method are supplied in the release package.',56,y-9,500,8.5,12,dim)-3
    assert y>=52,(i,y)
    c.setStrokeColor(line);c.line(56,43,W-56,43);c.setFillColor(dim);c.setFont('DV',8);c.drawString(56,29,'Jason German (Mematron)  |  SERIX-MORPH-1.5');c.drawRightString(W-56,29,f'{i} / {len(pages)}');c.showPage()
c.save()
# Embed the canonical machine-readable specification, catalogue and results.
from pypdf import PdfReader,PdfWriter
writer=PdfWriter(clone_from=str(out))
for name in ['SPECIFICATION.md','catalog.json','silhouette-summary.json']:
    writer.add_attachment(name,(R/name).read_bytes())
tmp=out.with_suffix('.tmp.pdf')
with tmp.open('wb') as f:writer.write(f)
tmp.replace(out)
reader=PdfReader(str(out))
assert len(reader.pages)==6 and len(reader.outline)==6
for name in ['SPECIFICATION.md','catalog.json','silhouette-summary.json']:
    assert reader.attachments[name][0]==(R/name).read_bytes()
# Matching web article, readable without scripts or external fonts.
sections_html=[]
for i,(title,sub,sections,kind) in enumerate(pages,1):
    fig=''
    if kind=='cover':fig='<figure class="compare"><div><img src="examples/cat.png" alt="Rendered SERIX glyph for cat"><figcaption>cat</figcaption></div><div><img src="examples/bat.png" alt="Rendered SERIX glyph for bat"><figcaption>bat</figcaption></div></figure>'
    if kind=='results':fig='<div class="tablewrap"><table><thead><tr><th>Comparison</th><th>Pairs</th><th>Median IoU</th><th>Max IoU</th><th>IoU ≥ .95</th></tr></thead><tbody><tr><td>One-scalar edits</td><td>60</td><td>0.6225</td><td>0.8325</td><td>0</td></tr><tr><td>Distinct original pairs</td><td>1,770</td><td>0.6202</td><td>0.9062</td><td>0</td></tr><tr><td>Within category</td><td>310</td><td>0.6090</td><td>0.8714</td><td>0</td></tr></tbody></table></div>'
    body=''.join('<h3>'+html.escape(h)+'</h3><p>'+html.escape(p)+'</p>' for h,p in sections)
    sections_html.append(f'<section id="p{i}"><h2>{html.escape(title)}</h2><p class="sub">{html.escape(sub)}</p>{body}{fig}</section>')
web='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SERIX 1.5 | Research paper</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#101116;color:#f0ede4;font:16px/1.6 system-ui,sans-serif}main,header{width:min(850px,92%);margin:auto}header{padding:20px 0;border-bottom:1px solid #3b3743;font:600 12px monospace;letter-spacing:1px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}a{color:#edc473}main{padding:42px 0}h1{font-size:clamp(32px,6vw,54px);letter-spacing:-.04em;line-height:1.04;margin:0 0 12px}h2{font-size:30px;line-height:1.15;margin:0 0 6px}h3{font-size:17px;color:#edc473;margin:20px 0 4px}p{color:#c6c2c2;margin:0 0 14px}.sub{color:#edc473}section{border-top:1px solid #3b3743;padding:30px 0}nav{display:flex;gap:20px;flex-wrap:wrap}.compare{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:16px;background:#17181f;margin:26px 0;align-items:center;text-align:center}.compare img{width:100%;height:210px;object-fit:contain}.compare figcaption{color:#edc473}.tablewrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{border:1px solid #3b3743;padding:8px;text-align:left}th{color:#edc473}footer{border-top:1px solid #3b3743;padding:18px 0;color:#a9a5a7}@media(max-width:520px){.compare img{height:150px}th,td{padding:5px}}
</style></head><body><header>MEMATRON / SERIX RESEARCH<nav><a href="index.html">Folding tool</a><a href="g16.html">G16</a><a href="https://github.com/mematron/serix">GitHub</a></nav></header><main><h1>Holo-Fractal Symbolism / SERIX</h1><p class="sub">Version 1.5 technical addendum · Jason German (Mematron)</p><p><a href="SERIX_White_Paper_v1.5_Addendum.pdf">Version 1.5 PDF addendum</a> · <a href="legacy-1.4/paper.html">Read the full Version 1.4 white paper</a> · <a href="legacy-1.4/SERIX_White_Paper_v1.4.pdf">Version 1.4 PDF</a> · <a href="downloads/SERIX_v1.5_Reference.zip">Reference ZIP</a></p>'''+''.join(sections_html)+'''<footer>Shape is syntax. Structure is memory. Transformation is computation.</footer></main></body></html>'''
(R/'paper.html').write_text(web,encoding='utf-8')
print('Generated the text-native six-page addendum and matching web article.')
