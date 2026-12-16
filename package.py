"""Build and verify complete and nested reference archives."""
import hashlib,zipfile,shutil
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
R=Path(__file__).resolve().parent
def files(reference=False):
    result=[]
    for p in sorted(R.rglob('*')):
        rel=p.relative_to(R)
        if not p.is_file() or '__pycache__' in rel.parts or rel.as_posix()=='SHA256SUMS':continue
        if reference and ('downloads' in rel.parts):continue
        result.append(p)
    return result
def archive(out,src):
    names=[p.relative_to(R).as_posix() for p in src]
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p,n in zip(src,names):z.write(p,n)
        z.writestr('SHA256SUMS',''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+n+'\n' for p,n in zip(src,names)))
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        for line in z.read('SHA256SUMS').decode().splitlines():
            h,n=line.split('  ',1);assert hashlib.sha256(z.read(n)).hexdigest()==h,n
class LinkParser(HTMLParser):
    def __init__(self):super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        if tag in ['a','img','link']:
            self.urls.extend(v for k,v in attrs if k in ['href','src'] and v)
def linkcheck():
    for name in ['index.html','paper.html','g16.html','legacy-1.4/index.html','legacy-1.4/paper.html','legacy-1.3/index.html']:
        p=R/name;parser=LinkParser();parser.feed(p.read_text())
        for u in parser.urls:
            s=urlsplit(u)
            if s.scheme or s.netloc or not s.path:continue
            assert (p.parent/unquote(s.path)).is_file(),(name,u)
    print('Static local link check passed across current studio, paper, G16 and both archived profiles.')
(R/'downloads').mkdir(exist_ok=True)
# Write initial log, create once so URLs exist, check and update both manifests.
(R/'validation-site.txt').write_text('Static local navigation targets, PDF and ZIP paths checked. Native rendered UI test remains pending; see validation-browser.txt.\n')
ref=R/'downloads/SERIX_v1.5_Reference.zip';archive(ref,files(True))
linkcheck()
archive(R.parent/'SERIX_v1.5_Package.zip',files())
for src,dst in [('index.html','SERIX_v1.5.html'),('SERIX_White_Paper_v1.5_Addendum.pdf','SERIX_White_Paper_v1.5_Addendum.pdf'),('MUSE_REVIEW.md','SERIX_v1.5_Muse_Review.md'),('examples/comparison.png','SERIX_v1.5_Examples.png'),('examples/cat.svg','SERIX_v1.5_cat.svg')]:
    shutil.copy2(R/src,R.parent/dst)
print('Both archives and all manifest hashes verified.')
