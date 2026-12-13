"""Build the Word version of report.md, including its plots."""

from pathlib import Path
import re
from struct import unpack
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "report.md"
OUT = HERE / "report.docx"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
def w(name): return f"{{{W}}}{name}"

document = Element(w("document"))
body = SubElement(document, w("body"))
image_files = []

def run(p, text, bold=False, italic=False, size=21, color=None):
    r = SubElement(p, w("r")); rp = SubElement(r, w("rPr"))
    SubElement(rp, w("rFonts"), {w("ascii"):"Aptos", w("hAnsi"):"Aptos", w("eastAsia"):"Aptos"})
    if bold: SubElement(rp, w("b"))
    if italic: SubElement(rp, w("i"))
    SubElement(rp, w("sz"), {w("val"):str(size)})
    if color: SubElement(rp, w("color"), {w("val"):color})
    SubElement(r, w("t"), {"{http://www.w3.org/XML/1998/namespace}space":"preserve"}).text = text

def paragraph(text, style=None, center=False, italic=False, size=21, after=100):
    p = SubElement(body, w("p")); pp = SubElement(p, w("pPr"))
    if style: SubElement(pp, w("pStyle"), {w("val"):style})
    if center: SubElement(pp, w("jc"), {w("val"):"center"})
    SubElement(pp, w("spacing"), {w("after"):str(after), w("line"):"285", w("lineRule"):"auto"})
    text = text.replace("**", "")
    run(p, text, italic=italic, size=size)
    return p

def parse_table(lines):
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r"[:\- ]+", cell or "-") for cell in cells):
            continue
        rows.append(cells)
    if not rows: return
    cols = max(map(len, rows)); total_width = 10300
    tbl = SubElement(body, w("tbl")); pr = SubElement(tbl, w("tblPr"))
    SubElement(pr, w("tblW"), {w("w"):"0", w("type"):"auto"})
    SubElement(pr, w("tblLayout"), {w("type"):"fixed"})
    borders = SubElement(pr, w("tblBorders"))
    for edge in ("top","left","bottom","right","insideH","insideV"):
        SubElement(borders, w(edge), {w("val"):"single", w("sz"):"4", w("color"):"C6D4DD"})
    for ri, row in enumerate(rows):
        tr = SubElement(tbl, w("tr"))
        if ri == 0:
            trpr = SubElement(tr, w("trPr")); SubElement(trpr, w("tblHeader"))
        for ci in range(cols):
            tc = SubElement(tr, w("tc")); tcp = SubElement(tc, w("tcPr"))
            width = total_width // cols
            SubElement(tcp, w("tcW"), {w("w"):str(width), w("type"):"dxa"})
            fill = "174A6E" if ri == 0 else ("F1F6F9" if ri % 2 == 0 else "FFFFFF")
            SubElement(tcp, w("shd"), {w("fill"):fill, w("val"):"clear"})
            p = SubElement(tc, w("p")); ppr = SubElement(p, w("pPr")); SubElement(ppr, w("spacing"), {w("after"):"45"})
            value = row[ci] if ci < len(row) else ""
            run(p, value.replace("`", "").replace("**", ""), bold=(ri == 0), size=18, color="FFFFFF" if ri == 0 else None)
    paragraph("")

def add_image(path):
    rel_id = f"rId{3 + len(image_files)}"
    image_files.append((rel_id, path))
    p = SubElement(body, w("p")); ppr = SubElement(p, w("pPr")); SubElement(ppr, w("jc"), {w("val"):"center"}); SubElement(ppr, w("spacing"), {w("after"):"80"})
    drawing = SubElement(SubElement(p, w("r")), w("drawing"))
    inline = SubElement(drawing, f"{{{WP}}}inline", {"distT":"0","distB":"0","distL":"0","distR":"0"})
    with path.open("rb") as f:
        f.seek(16); px_w, px_h = unpack(">II", f.read(8))
    cx = 5_800_000; cy = round(cx * px_h / px_w)
    SubElement(inline, f"{{{WP}}}extent", {"cx":str(cx),"cy":str(cy)})
    SubElement(inline, f"{{{WP}}}docPr", {"id":str(len(image_files)),"name":path.name,"descr":path.stem})
    frame = SubElement(inline, f"{{{WP}}}cNvGraphicFramePr")
    SubElement(frame, f"{{{A}}}graphicFrameLocks", {"noChangeAspect":"1"})
    graphic = SubElement(inline, f"{{{A}}}graphic")
    gd = SubElement(graphic, f"{{{A}}}graphicData", {"uri":PIC})
    pic = SubElement(gd, f"{{{PIC}}}pic")
    nv = SubElement(pic, f"{{{PIC}}}nvPicPr"); SubElement(nv, f"{{{PIC}}}cNvPr", {"id":"0","name":path.name}); SubElement(nv, f"{{{PIC}}}cNvPicPr")
    fill = SubElement(pic, f"{{{PIC}}}blipFill"); SubElement(fill, f"{{{A}}}blip", {f"{{{R}}}embed":rel_id}); stretch = SubElement(fill, f"{{{A}}}stretch"); SubElement(stretch, f"{{{A}}}fillRect")
    shape = SubElement(pic, f"{{{PIC}}}spPr"); xfrm = SubElement(shape, f"{{{A}}}xfrm"); SubElement(xfrm, f"{{{A}}}off", {"x":"0","y":"0"}); SubElement(xfrm, f"{{{A}}}ext", {"cx":str(cx),"cy":str(cy)})
    geom = SubElement(shape, f"{{{A}}}prstGeom", {"prst":"rect"}); SubElement(geom, f"{{{A}}}avLst")

lines = SOURCE.read_text(encoding="utf-8").splitlines()
i = 0; in_code = False; code = []
while i < len(lines):
    line = lines[i]
    if line.startswith("```"):
        if in_code:
            paragraph("  ".join(code), size=18, after=120)
            code = []; in_code = False
        else:
            in_code = True
        i += 1; continue
    if in_code:
        code.append(line); i += 1; continue
    if line.startswith("|"):
        table_lines = []
        while i < len(lines) and lines[i].startswith("|"):
            table_lines.append(lines[i]); i += 1
        parse_table(table_lines); continue
    image = re.fullmatch(r"!\[[^\]]*\]\(([^)]+)\)", line.strip())
    if image:
        add_image((HERE / image.group(1)).resolve()); i += 1; continue
    if line.startswith("# "):
        paragraph(line[2:], "Title", center=True, size=40, after=150)
    elif line.startswith("## "):
        paragraph(line[3:], "Heading1", size=28, after=120)
    elif line.startswith("### "):
        paragraph(line[4:], "Heading2", size=23, after=100)
    elif line.startswith("*Hình") or line.startswith("**Chủ đề:"):
        paragraph(line.strip("*"), italic=True, size=18, after=100)
    elif line.startswith("- "):
        p = paragraph(""); run(p, "▪  ", bold=True, color="1976A5"); run(p, line[2:])
    elif line.strip():
        paragraph(line)
    i += 1

sect = SubElement(body, w("sectPr")); SubElement(sect, w("pgSz"), {w("w"):"12240",w("h"):"15840"}); SubElement(sect, w("pgMar"), {w("top"):"900",w("right"):"1000",w("bottom"):"900",w("left"):"1000",w("header"):"400",w("footer"):"400",w("gutter"):"0"})

styles = Element(w("styles"))
for style_id, name, size, color, bold in (
    ("Normal","Normal",21,"202B34",False),
    ("Title","Title",40,"174A6E",True),
    ("Heading1","heading 1",28,"174A6E",True),
    ("Heading2","heading 2",23,"1976A5",True),
):
    st = SubElement(styles, w("style"), {w("type"):"paragraph",w("styleId"):style_id}); SubElement(st,w("name"),{w("val"):name})
    if style_id != "Normal": SubElement(st,w("basedOn"),{w("val"):"Normal"})
    pp = SubElement(st,w("pPr"))
    if style_id.startswith("Heading"): SubElement(pp,w("keepNext"))
    rp = SubElement(st,w("rPr")); SubElement(rp,w("rFonts"),{w("ascii"):"Aptos",w("hAnsi"):"Aptos",w("eastAsia"):"Aptos"}); SubElement(rp,w("sz"),{w("val"):str(size)}); SubElement(rp,w("color"),{w("val"):color})
    if bold: SubElement(rp,w("b"))

types = Element(f"{{{CT}}}Types")
SubElement(types,f"{{{CT}}}Default",{"Extension":"rels","ContentType":"application/vnd.openxmlformats-package.relationships+xml"})
SubElement(types,f"{{{CT}}}Default",{"Extension":"xml","ContentType":"application/xml"})
SubElement(types,f"{{{CT}}}Default",{"Extension":"png","ContentType":"image/png"})
for part, kind in (("/word/document.xml","document.main+xml"),("/word/styles.xml","styles+xml")):
    SubElement(types,f"{{{CT}}}Override",{"PartName":part,"ContentType":f"application/vnd.openxmlformats-officedocument.wordprocessingml.{kind}"})
rootrels = Element(f"{{{PKG}}}Relationships"); SubElement(rootrels,f"{{{PKG}}}Relationship",{"Id":"rId1","Type":"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument","Target":"word/document.xml"})
docrels = Element(f"{{{PKG}}}Relationships"); SubElement(docrels,f"{{{PKG}}}Relationship",{"Id":"rId1","Type":"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles","Target":"styles.xml"})
for rel_id, path in image_files:
    SubElement(docrels,f"{{{PKG}}}Relationship",{"Id":rel_id,"Type":"http://schemas.openxmlformats.org/officeDocument/2006/relationships/image","Target":f"media/{path.name}"})

with ZipFile(OUT,"w",ZIP_DEFLATED) as archive:
    archive.writestr("[Content_Types].xml",tostring(types,encoding="utf-8",xml_declaration=True))
    archive.writestr("_rels/.rels",tostring(rootrels,encoding="utf-8",xml_declaration=True))
    archive.writestr("word/document.xml",tostring(document,encoding="utf-8",xml_declaration=True))
    archive.writestr("word/styles.xml",tostring(styles,encoding="utf-8",xml_declaration=True))
    archive.writestr("word/_rels/document.xml.rels",tostring(docrels,encoding="utf-8",xml_declaration=True))
    for _, path in image_files:
        archive.write(path, f"word/media/{path.name}")
print(f"Wrote {OUT} with {len(image_files)} embedded figures")
