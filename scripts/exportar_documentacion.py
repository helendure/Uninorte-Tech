from pathlib import Path
import base64
import html
import json
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'documentacion'
doc = Document(OUT / 'UNINORTE_TECH_Documentacion.docx')
pages = [[]]
for node in doc.element.body:
    if node.tag.endswith('}p'):
        para = Paragraph(node, doc)
        if node.xpath('.//w:br[@w:type="page"]'):
            pages.append([])
            continue
        pictures = node.xpath('.//a:blip')
        if pictures:
            for blip in pictures:
                rel = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                part = doc.part.related_parts[rel]
                width = int(node.xpath('.//wp:extent')[0].get('cx')) / 360000
                data = base64.b64encode(part.blob).decode()
                pages[-1].append(f'<figure><img style="width:{width}cm" src="data:{part.content_type};base64,{data}"></figure>')
            continue
        text = html.escape(para.text).replace('\n', '<br>')
        style = para.style.name
        if style == 'Heading 1':
            tag = 'h1'
        elif style == 'Heading 2':
            tag = 'h2'
        elif style == 'Title':
            tag = 'hgroup'
        else:
            tag = 'p'
        if '\t' in text:
            left, right = text.split('\t', 1)
            pages[-1].append(f'<div class="toc"><span>{left}</span><b>{right}</b></div>')
        else:
            pages[-1].append(f'<{tag} class="{style.lower().replace(" ", "-")}">{text or "&nbsp;"}</{tag}>')
    elif node.tag.endswith('}tbl'):
        table = Table(node, doc)
        rows = []
        for i, row in enumerate(table.rows):
            tag = 'th' if i == 0 else 'td'
            cells = ''.join(f'<{tag}>{html.escape(cell.text)}</{tag}>' for cell in row.cells)
            rows.append(f'<tr>{cells}</tr>')
        pages[-1].append('<table>' + ''.join(rows) + '</table>')

css = '''
@page {size:A4; margin:20mm 22mm 19mm}
* {box-sizing:border-box}
body {margin:0;color:#1d2939;font:11pt/1.15 Calibri,Arial,sans-serif}
.sheet {height:257mm;position:relative;break-after:page;padding-top:10mm;padding-bottom:8mm}
.sheet:last-child {break-after:auto}
.cover {padding-top:0}
header {position:absolute;top:0;font-size:8pt;color:#526174;letter-spacing:.5pt}
footer {position:absolute;bottom:0;right:0;font-size:9pt;color:#526174}
h1 {font-size:22pt;line-height:1.1;color:#172b4d;margin:0 0 12pt;font-weight:700}
h2 {font-size:13pt;line-height:1.12;color:#087f8c;margin:12pt 0 7pt}
hgroup {display:block;font-size:44pt;font-weight:bold;line-height:1.08;color:#172b4d;margin:5mm 0}
p {margin:0 0 7pt;orphans:2;widows:2}
.subtitle {font-size:16pt;color:#526174;line-height:1.25}
.caption {font-size:9pt;color:#526174;line-height:1.15;margin:3pt 0 8pt}
table {border-collapse:collapse;width:100%;margin:5pt 0 7pt;table-layout:auto;font-size:9.5pt;line-height:1.12}
th {background:#172b4d;color:white;text-align:left;font-weight:bold}
td,th {padding:6pt 7pt;vertical-align:top;border-bottom:1px solid #dae2ea;overflow-wrap:anywhere}
tr:nth-child(odd) td {background:#f0f5f8}
tr {break-inside:avoid}
figure {text-align:center;margin:8pt 0 4pt}
img {max-width:100%;height:auto}
.toc {display:flex;justify-content:space-between;border-bottom:1px dotted #ccd6df;gap:15pt;padding:4pt 0;font-size:10pt}
.cover table {width:82%;margin:8mm 0}
.cover p {margin-bottom:10pt}
'''
sections = []
for i, content in enumerate(pages, 1):
    header = '' if i == 1 else '<header>UNINORTE TECH / SISTEMA DE GESTIÓN Y TRAZABILIDAD</header>'
    footer = '' if i == 1 else f'<footer>Proyectos informáticos · {i}</footer>'
    sections.append(f'<section class="sheet {"cover" if i == 1 else ""}">{header}<main>{"".join(content)}</main>{footer}</section>')
output = '<!doctype html><html lang="es"><meta charset="utf-8"><title>UNINORTE TECH — Documentación del proyecto</title><style>' + css + '</style>' + ''.join(sections) + '</html>'
review = ROOT / 'instance' / 'documentacion'
review.mkdir(exist_ok=True)
source = review / 'informe.html'
source.write_text(output, encoding='utf-8')
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width':627, 'height':1100}, device_scale_factor=1)
    page.goto(source.as_uri())
    page.evaluate('document.fonts.ready')
    result = page.locator('.sheet').evaluate_all('''items => items.map((x,i) => ({page:i+1, title:x.querySelector('h1')?.textContent || 'Portada', available:x.clientHeight-68, content:x.querySelector('main').getBoundingClientRect().height}))''')
    for item in result:
        if item['content'] > item['available']:
            raise RuntimeError(f'Contenido excedido: {item}')
    page.pdf(path=str(OUT / 'UNINORTE_TECH_Documentacion.pdf'), print_background=True, prefer_css_page_size=True)
    for number in [1, 2, 10, 15, 18, 27]:
        if number <= len(pages):
            page.locator('.sheet').nth(number-1).screenshot(path=str(review / f'pagina_{number:02}.png'))
    (review / 'revision.json').write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
    browser.close()
print(f'PDF exportado: {len(pages)} páginas')
