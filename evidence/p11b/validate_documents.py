"""Check the feature contract references and the one-page PRD print length."""
from pathlib import Path
import re

import pymupdf as fitz
import yaml
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
contract = yaml.safe_load((ROOT / 'openapi.yaml').read_text())
assert contract['openapi'] == '3.0.3'


def check_refs(node):
    if isinstance(node, dict):
        if '$ref' in node:
            assert node['$ref'].startswith('#/')
            target = contract
            for segment in node['$ref'][2:].split('/'):
                target = target[segment]
        for value in node.values():
            check_refs(value)
    elif isinstance(node, list):
        for value in node:
            check_refs(value)


check_refs(contract)
assert set(contract['paths']['/favorites']['get']['responses']) == {'200', '401'}
assert set(contract['paths']['/favorites']['post']['responses']) == {'201', '401', '409', '422'}
assert set(contract['paths']['/favorites/{book}']['delete']['responses']) == {'204', '401', '404'}
print('PASS: OpenAPI YAML parses; all internal references resolve; response codes match AC.')

prd = (ROOT / 'PRD.md').read_text()
assert re.findall(r'^## (.+)$', prd, re.M) == [
    'Masalah', 'Penggunanya siapa', 'Out of scope', 'Acceptance criteria',
]
assert len(re.findall(r'^\d+\. \*\*AC', prd, re.M)) == 7
body = ParagraphStyle('body', fontName='Helvetica', fontSize=10.5, leading=14, spaceAfter=7)
heading = ParagraphStyle('heading', fontName='Helvetica-Bold', fontSize=12, leading=16, spaceBefore=5, spaceAfter=7)
title = ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=16, leading=20, spaceAfter=12)
parts = []
for block in re.split(r'(^#{1,2} .+$)', prd, flags=re.M):
    block = block.strip()
    if not block:
        continue
    if block.startswith('# '):
        parts.append(Paragraph(escape(block[2:]), title))
    elif block.startswith('## '):
        parts.append(Paragraph(escape(block[3:]), heading))
    else:
        # Numbered acceptance criteria are individual paragraphs.
        for item in re.split(r'\n(?=\d+\. \*\*AC)', block):
            text = escape(' '.join(item.split()))
            text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text).replace('`', '')
            parts.append(Paragraph(text, body))
qa = Path('D:/tmp/p11b-pdf-qa')
qa.mkdir(parents=True, exist_ok=True)
preview = qa / 'PRD-preview.pdf'
SimpleDocTemplate(str(preview), pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                  topMargin=17*mm, bottomMargin=17*mm).build(parts)
pdf = fitz.open(preview)
assert len(pdf) == 1, f'PRD exceeds one A4 page: {len(pdf)} pages'
pdf[0].get_pixmap(matrix=fitz.Matrix(1.2, 1.2)).save(qa / 'PRD-preview.png')
print('PASS: PRD has exactly four required sections, seven measurable ACs, and prints on one A4 page.')
