#!/usr/bin/env python3
"""Build docs/AtTinyEnvSensor.epub, an EPUB 3 (with an NCX for older readers),
from the project's Markdown. Run it again after changing any page or picture:

    python3 -m venv /tmp/epub-venv && /tmp/epub-venv/bin/pip install markdown
    /tmp/epub-venv/bin/python docs/build_epub.py [output.epub]

It also needs google-chrome (to draw the SVGs) and ImageMagick (magick). To add
a page, add it to PAGES. It fails if a link or picture is broken.
"""
import datetime, html, pathlib, re, subprocess, sys, tempfile, uuid, zipfile, os
import xml.etree.ElementTree as ET
import markdown
R=pathlib.Path(__file__).resolve().parent.parent
tmp=tempfile.TemporaryDirectory(prefix='epub-',ignore_cleanup_errors=True); W=pathlib.Path(tmp.name); IMG=W/'img'; IMG.mkdir()
OUT=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else R/'docs/AtTinyEnvSensor.epub'
TITLE='ATtiny85 Temperature / Humidity Sensors'
PAGES=['README.md','docs/parts.md','docs/sensors.md','docs/wiring.md','docs/programming.md','docs/building.md',
       'docs/power.md','docs/protocol.md','docs/future-plans.md','hardware/README.md','digispark/README.md','poc/README.md']
SIDEWAYS={'breadboard-layout','pcb-schematic','stripboard-layout'}
name=lambda p:p.lower().replace('/','-').replace('.md','')+'.xhtml'
def slug(v,sep='-'): return re.sub(r'\s','-',re.sub(r'[^\w\s-]','',v.strip().lower()))
def chrome(src,out,w,h,scale):
    subprocess.run(['google-chrome','--headless','--disable-gpu','--hide-scrollbars',f'--user-data-dir={W}/prof-{out.stem}',
        f'--force-device-scale-factor={scale}',f'--window-size={w},{h}',f'--screenshot={out}',src.as_uri()],check=True,capture_output=True,timeout=60)
images={}
def image(path):
    if path in images: return images[path]
    if any(q.stem==path.stem and q.read_bytes()!=path.read_bytes() for q in images): sys.exit(f'two different pictures are called {path.stem}')
    if path.suffix=='.svg':
        out=IMG/(path.stem+'.png'); w,h=map(float,re.search(r'viewBox="0 0 (\S+) (\S+)"',path.read_text()).groups())
        page=IMG/(path.stem+'.html'); page.write_text(f'<body style="margin:0;background:#fff"><img src="{path.as_uri()}" style="display:block;width:{w}px;height:{h}px">')
        chrome(page,out,int(w),int(h),2)
        if path.stem in SIDEWAYS: subprocess.run(['magick',out,'-rotate','90',IMG/(path.stem+'-sideways.png')],check=True,capture_output=True)
    else:
        out=IMG/path.name; subprocess.run(['magick',path,'-resize','1400x1400>','-strip',out],check=True,capture_output=True)
    images[path]=out; return out
chapters=[]; ids={}
for p in PAGES:
    src=R/p; t=src.read_text()
    # Markdown needs a blank line before a list or fence that GitHub accepts without one
    md=markdown.Markdown(extensions=['tables','fenced_code','sane_lists','toc','md_in_html'],extension_configs={'toc':{'slugify':slug}},tab_length=2)
    # fenced_code only handles fences at column 0: turn indented ones (in lists) into raw HTML placeholders
    held=[]
    def fence(m):
        ind=len(m[1]); code='\n'.join(l[ind:] if l[:ind].isspace() else l for l in m[3].splitlines())
        held.append(f'<pre><code class="language-{m[2] or "text"}">{html.escape(code,quote=False)}\n</code></pre>')
        return f'\n{m[1]}HELDFENCE{len(held)-1}X\n'
    t=re.sub(r'^([ ]+)```(\w*)\n(.*?)\n[ ]+```[ ]*$',fence,t,flags=re.S|re.M)
    body=md.convert(t)
    for i,h in enumerate(held):
        body,n=re.subn(rf'<p>HELDFENCE{i}X</p>',lambda _:h,body)
        assert n==1,(p,i,n)
    ids[name(p)]=set(re.findall(r' id="([^"]+)"',body))
    chapters.append([p,name(p),body,md.toc_tokens])
broken=[]
for ch in chapters:
    p,fn,body,_=ch; base=(R/p).parent
    def link(m):
        u=html.unescape(m[1])
        if re.match(r'[a-z]+:',u): return m[0]
        f,_,a=u.partition('#'); tgt=(base/f).resolve() if f else R/p
        rel=os.path.relpath(tgt,R)
        if rel in PAGES:
            if a and a not in ids[name(rel)]: broken.append((p,u))
            return f'<a href="{name(rel)}{"#"+a if a else ""}">{m[2]}</a>'
        return m[2]     # source files aren't in the book: keep the text only
    body=re.sub(r'<a href="([^"]*)">(.*?)</a>',link,body,flags=re.S)
    def img(m):
        s=re.search(r'src="([^"]+)"',m[0])[1]; alt=re.search(r'alt="([^"]*)"',m[0])[1]
        path=(base/s).resolve(); out=image(path)
        r=f'<img src="{out.name}" alt="{alt}"/>'
        return r
    body=re.sub(r'<img [^>]*>',img,body)
    for s in SIDEWAYS:
        body=re.sub(rf'<p>(<img src="{s}\.png" alt="([^"]*)"/>)</p>',rf'<p>\1</p><div class="side"><img src="{s}-sideways.png" alt="\2, turned sideways"/></div>',body)
    def pre(m):
        n=max(len(html.unescape(l)) for l in m[2].splitlines()); art='language-' not in m[1]
        return f'<pre class="{"art" if art else "code"}"'+(f' style="font-size:{min(.8,46/n):.2f}em"' if art else '')+f'><code>{m[2]}</code></pre>'
    ch[2]=re.sub(r'<pre><code([^>]*)>(.*?)</code></pre>',pre,body,flags=re.S)
css='''body{margin:0 .4em;line-height:1.35}h1{font-size:1.5em;page-break-before:always}h2{font-size:1.25em}h3,h4{font-size:1.05em}
h1,h2,h3,h4{page-break-after:avoid;text-align:left}img{max-width:100%;height:auto}.side{page-break-before:always;page-break-after:always;text-align:center}
.side img{max-height:100%;max-width:100%}table{border-collapse:collapse;width:100%;font-size:.75em;margin:.8em 0}
th,td{border:1px solid #666;padding:.25em .35em;text-align:left;vertical-align:top}code,pre{font-family:monospace}code{font-size:.88em}pre code{font-size:1em}
pre{border-left:2px solid #888;padding-left:.4em;line-height:1.2}pre.code{font-size:.75em;white-space:pre-wrap;word-wrap:break-word}pre.art{white-space:pre}
.cover{text-align:center;margin:0}.cover img{max-height:100%}'''
def x(title,body,extra=''): return f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en-GB" lang="en-GB"><head><title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head><body{extra}>{body}</body></html>'
rev=subprocess.run(['git','-C',R,'log','-1','--format=%h'],capture_output=True,text=True).stdout.strip(); today=datetime.date.today()
(IMG/'cover.html').write_text(f'''<body style="margin:0;width:1072px;height:1448px;background:#fff;font-family:sans-serif;box-sizing:border-box;border:14px solid #111;padding:110px 70px;position:relative">
<div style="font-size:92px;font-weight:bold;line-height:1.1">ATtiny85<br>Temperature / Humidity Sensors</div><div style="font-size:40px;margin-top:40px;color:#333">Build notes, wiring, programming and protocol</div>
<img src="{(R/'docs/images/stripboard-layout.svg').as_uri()}" style="width:904px;margin-top:110px"><div style="position:absolute;bottom:70px;font-size:32px;color:#333">{today:%-d %B %Y} · revision {rev}</div>''')
chrome(IMG/'cover.html',IMG/'cover.png',1072,1448,1)
files={'cover.xhtml':x(TITLE,'<div class="cover"><img src="cover.png" alt="Cover"/></div>')}
for p,fn,b,toc in chapters: files[fn]=x(toc[0]['name'],b)
esc=lambda s:html.escape(html.unescape(re.sub('<[^>]+>','',s)))
nav='<h1>Contents</h1><nav epub:type="toc"><ol>'
for p,fn,b,toc in chapters:
    k=toc[0]['children']; nav+=f'<li><a href="{fn}">{esc(toc[0]["name"])}</a>'+('<ol>'+''.join(f'<li><a href="{fn}#{c["id"]}">{esc(c["name"])}</a></li>' for c in k)+'</ol>' if k else '')+'</li>'
files['nav.xhtml']=x('Contents',nav+'</ol></nav>')
uid='urn:uuid:'+str(uuid.uuid5(uuid.NAMESPACE_URL,'AtTinyEnvSensor-docs'))
n=0;pts=''
for p,fn,b,toc in chapters:
    n+=1; pts+=f'<navPoint id="n{n}" playOrder="{n}"><navLabel><text>{esc(toc[0]["name"])}</text></navLabel><content src="{fn}"/></navPoint>'
files['toc.ncx']=f'<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{uid}"/></head><docTitle><text>{TITLE}</text></docTitle><navMap>{pts}</navMap></ncx>'
pngs=sorted(IMG.glob('*.png')); order=['cover.xhtml','nav.xhtml']+[c[1] for c in chapters]
man=''.join(f'<item id="i{i}" href="{f}" media-type="application/xhtml+xml"{" properties=\"nav\"" if f=="nav.xhtml" else ""}/>' for i,f in enumerate(order))
man+=''.join(f'<item id="{"cover-image" if g.stem=="cover" else "g"+str(i)}" href="{g.name}" media-type="image/png"{" properties=\"cover-image\"" if g.stem=="cover" else ""}/>' for i,g in enumerate(pngs))
files['content.opf']=f'''<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">{uid}</dc:identifier><dc:title>{TITLE}</dc:title><dc:creator>AtTinyEnvSensor project</dc:creator><dc:language>en-GB</dc:language><meta property="dcterms:modified">{today}T00:00:00Z</meta><meta name="cover" content="cover-image"/></metadata><manifest>{man}<item id="css" href="style.css" media-type="text/css"/><item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/></manifest><spine toc="ncx">{"".join(f'<itemref idref="i{i}"/>' for i in range(len(order)))}</spine></package>'''
for f,c in files.items():
    try: ET.fromstring(c)
    except ET.ParseError as e: sys.exit(f'{f}: not well-formed: {e}')
with zipfile.ZipFile(OUT,'w') as z:
    z.writestr('mimetype','application/epub+zip',zipfile.ZIP_STORED)
    d=zipfile.ZIP_DEFLATED
    z.writestr('META-INF/container.xml','<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>',d)
    for f,c in files.items(): z.writestr('OEBPS/'+f,c,d)
    z.writestr('OEBPS/style.css',css,d)
    for g in pngs: z.write(g,'OEBPS/'+g.name,zipfile.ZIP_DEFLATED)
    names=set(z.namelist())
for f,c in files.items():
    for s in re.findall(r'(?:src|href)="([^"#:]+)[#"]',c):
        if 'OEBPS/'+s not in names: broken.append((f,s))
left=[f for f,c in files.items() if '```' in re.sub('<[^>]+>','',c) or 'HELDFENCE' in c]
print('stray fences',left)
print('chapters',len(chapters),'images',len(pngs),'size',OUT.stat().st_size,'broken',broken)
if broken or left: sys.exit(1)
