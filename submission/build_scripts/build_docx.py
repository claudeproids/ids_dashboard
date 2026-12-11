# Builds the ACM submission DOCX from content.py inside the unpacked template.
import sys, re, shutil, os
from xml.sax.saxutils import escape
sys.path.insert(0, '/tmp/acm')
import content as C
from PIL import Image

SRC = '/tmp/acm/t'
OUT = '/tmp/acm/build'
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT)
W = OUT + '/word'

def runs(text, base_rpr=''):
    """*italic* and **bold** markup to runs."""
    out = []
    for tok in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if not tok:
            continue
        rpr = base_rpr
        if tok.startswith('**'):
            tok = tok[2:-2]; rpr += '<w:b/>'
        elif tok.startswith('*'):
            tok = tok[1:-1]; rpr += '<w:i/>'
        rp = f'<w:rPr>{rpr}</w:rPr>' if rpr else ''
        out.append(f'<w:r>{rp}<w:t xml:space="preserve">{escape(tok)}</w:t></w:r>')
    return ''.join(out)

def para(style, text, extra_ppr='', base_rpr=''):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{extra_ppr}</w:pPr>{runs(text, base_rpr)}</w:p>'

NONUM = '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>'

def table(caption, widths, rows, note):
    total = sum(widths)
    x = [para('TableCaption', caption)]
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    t = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/>'
         f'<w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>'
         '<w:tblBorders><w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/><w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
         '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/><w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
         '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/><w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/></w:tblBorders>'
         '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>'
         '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
         f'<w:tblGrid>{grid}</w:tblGrid>')
    n = len(rows)
    for i, row in enumerate(rows):
        tr = '<w:tr><w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if i == 0 else '') + '</w:trPr>'
        for w, cell in zip(widths, row):
            b = []
            if i == 0:
                b.append('<w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>')
            elif i == n - 1:
                b.append('<w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>')
            bd = f'<w:tcBorders>{"".join(b)}</w:tcBorders>' if b else ''
            rpr = '<w:b/>' if i == 0 else ''
            keep = '<w:keepNext/>' if i < n - 1 else ''
            tr += (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{bd}</w:tcPr>'
                   f'<w:p><w:pPr><w:pStyle w:val="TableCell"/>{keep}<w:ind w:firstLine="0"/></w:pPr>{runs(cell, rpr)}</w:p></w:tc>')
        tr += '</w:tr>'
        t += tr
    t += '</w:tbl>'
    x.append(t)
    if note:
        x.append(para('TableFootnote', note, '<w:spacing w:before="60" w:after="160"/>', '<w:rFonts w:ascii="Linux Libertine O" w:hAnsi="Linux Libertine O" w:cs="Linux Libertine O"/><w:sz w:val="14"/>'))
    else:
        x.append('<w:p><w:pPr><w:pStyle w:val="TableFootnote"/><w:spacing w:before="0" w:after="120"/></w:pPr></w:p>')
    return ''.join(x)

rels_add = []
img_id = [100]
def figure(fname, caption, alt, width_in):
    img_id[0] += 1
    rid = f'rIdFig{img_id[0]}'
    target = 'media/' + fname
    shutil.copy('/tmp/acm/fig/' + fname, W + '/' + target)
    rels_add.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{target}"/>')
    w, h = Image.open('/tmp/acm/fig/' + fname).size
    cx = int(width_in * 914400); cy = int(cx * h / w)
    a = escape(alt, {'"': '&quot;'})
    d = (f'<w:p><w:pPr><w:pStyle w:val="Image"/><w:spacing w:before="120" w:after="60"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
         f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
         f'<wp:docPr id="{img_id[0]}" name="Figure {img_id[0]-100}" descr="{a}"/>'
         '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
         '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
         f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{img_id[0]}" name="{fname}" descr="{a}"/><pic:cNvPicPr/></pic:nvPicPr>'
         f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
         f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
         '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    return d + para('FigureCaption', caption, '<w:keepNext w:val="0"/>')

body = []
prev = None
for blk in C.B:
    k = blk[0]
    if k == 'title':
        body.append(para('Titledocument', blk[1]))
    elif k == 'author':
        body.append(para('Authors', blk[1], '', ''))
    elif k == 'affil':
        body.append(para('Affiliation', blk[1]))
    elif k == 'abstract':
        body.append(para('Abstract', blk[1]))
    elif k == 'ccs':
        body.append('<w:p><w:pPr><w:pStyle w:val="CCSDescription"/></w:pPr>'
                    '<w:r><w:rPr><w:rStyle w:val="CCSHeadchar"/></w:rPr><w:t xml:space="preserve">CCS CONCEPTS </w:t></w:r>'
                    '<w:r><w:t xml:space="preserve">• </w:t></w:r>'
                    f'<w:r><w:rPr><w:b w:val="0"/></w:rPr><w:t>{escape(blk[1].replace("; ", " • "))}</w:t></w:r></w:p>')
    elif k == 'kw':
        body.append('<w:p><w:pPr><w:pStyle w:val="KeyWords"/></w:pPr>'
                    '<w:r><w:rPr><w:rStyle w:val="KeyWordHeadchar"/><w:b/></w:rPr><w:t xml:space="preserve">Keywords: </w:t></w:r>'
                    f'<w:r><w:t>{escape(blk[1])}</w:t></w:r></w:p>')
    elif k == 'h1':
        body.append(para('Head1', blk[1], NONUM + '<w:ind w:left="0" w:firstLine="0"/>'))
    elif k == 'h2':
        body.append(para('Head2', blk[1], NONUM + '<w:ind w:left="0" w:firstLine="0"/>'))
    elif k == 'p':
        st = 'PostHeadPara' if prev in ('h1', 'h2', 'table', 'fig', 'li') else 'Para'
        body.append(para(st, blk[1]))
    elif k == 'li':
        body.append(para('ListParagraph', blk[1], NONUM + '<w:spacing w:before="40" w:after="40"/><w:ind w:left="240" w:firstLine="0"/><w:contextualSpacing w:val="0"/>'))
    elif k == 'table':
        body.append(table(*blk[1:5]))
    elif k == 'fig':
        body.append(figure(*blk[1:5]))
    prev = k

body.append(para('ReferenceHead', 'VI. References'))
for r in C.REFS:
    body.append(para('Bibentry', r, NONUM + '<w:ind w:left="240" w:hanging="240"/><w:jc w:val="left"/>'))

doc = open(W + '/document.xml', encoding='utf-8').read()
b0 = doc.index('<w:body>') + len('<w:body>')
s0 = doc.rindex('<w:sectPr')
doc = doc[:b0] + ''.join(body) + doc[s0:]
open(W + '/document.xml', 'w', encoding='utf-8').write(doc)

# relationships: drop template images/hyperlinks no longer used, add figures
rels = open(W + '/_rels/document.xml.rels', encoding='utf-8').read()
used = set(re.findall(r'r:(?:id|embed)="([^"]+)"', doc))
def keep(m):
    rid = re.search(r'Id="([^"]+)"', m.group()).group(1)
    typ = re.search(r'Type="([^"]+)"', m.group()).group(1)
    if typ.endswith('/image') or typ.endswith('/hyperlink'):
        return m.group() if rid in used else ''
    return m.group()
rels = re.sub(r'<Relationship [^>]*/>', keep, rels)
rels = rels.replace('</Relationships>', ''.join(rels_add) + '</Relationships>')
open(W + '/_rels/document.xml.rels', 'w', encoding='utf-8').write(rels)
for f in os.listdir(W + '/media'):
    if f not in ('fig1_pipeline.png', 'fig2_monthly.png', 'fig3_eda.png'):
        os.remove(W + '/media/' + f)

# document properties: clear template title/author placeholders
for p in ('/docProps/core.xml',):
    fp = OUT + p
    if os.path.exists(fp):
        c = open(fp, encoding='utf-8').read()
        c = re.sub(r'<dc:title>.*?</dc:title>', '<dc:title>' + escape(C.B[0][1]) + '</dc:title>', c, flags=re.S)
        c = re.sub(r'<dc:creator>.*?</dc:creator>', '<dc:creator>Renz Kerby Sajueka; Euls Matrix Dollesin; Chezter Perez</dc:creator>', c, flags=re.S)
        c = re.sub(r'<dc:subject>.*?</dc:subject>', '<dc:subject></dc:subject>', c, flags=re.S)
        c = re.sub(r'<cp:keywords>.*?</cp:keywords>', '<cp:keywords>' + escape(C.B[[b[0] for b in C.B].index('kw')][1]) + '</cp:keywords>', c, flags=re.S)
        c = re.sub(r'<dc:description>.*?</dc:description>', '<dc:description></dc:description>', c, flags=re.S)
        c = re.sub(r'<cp:lastModifiedBy>.*?</cp:lastModifiedBy>', '<cp:lastModifiedBy></cp:lastModifiedBy>', c, flags=re.S)
        open(fp, 'w', encoding='utf-8').write(c)
print('ok', len(body))
