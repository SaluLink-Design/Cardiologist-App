from io import BytesIO
from typing import List, Dict
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm


def _draw_wrapped_text(c, text: str, x: int, y: int, max_width: int, line_height: int = 12):
	words = text.split()
	line = ""
	cur_y = y
	for w in words:
		test = (line + " " + w).strip()
		if c.stringWidth(test) > max_width:
			c.drawString(x, cur_y, line)
			cur_y -= line_height
			line = w
		else:
			line = test
	if line:
		c.drawString(x, cur_y, line)
		cur_y -= line_height
	return cur_y


def export_claim_pdf(
	condition_name: str,
	icd10_codes: List[str],
	icd10_descriptions: List[str],
	selected_items: List[Dict],
	evidence,
) -> bytes:
	buf = BytesIO()
	c = canvas.Canvas(buf, pagesize=A4)
	width, height = A4

	margin = 20 * mm
	x = margin
	y = height - margin

	c.setFont("Helvetica-Bold", 16)
	c.drawString(x, y, "SaluLink Specialist Claim")
	y -= 24

	c.setFont("Helvetica", 11)
	y = _draw_wrapped_text(c, f"Condition: {condition_name}", x, y, width - 2 * margin)
	y = _draw_wrapped_text(c, f"ICD-10: {', '.join(icd10_codes)}", x, y, width - 2 * margin)
	y = _draw_wrapped_text(c, f"Descriptions: {'; '.join(icd10_descriptions)}", x, y, width - 2 * margin)

	y -= 8
	c.setFont("Helvetica-Bold", 12)
	c.drawString(x, y, "Selected Procedures/Tests")
	y -= 16
	c.setFont("Helvetica", 10)

	for item in selected_items:
		line = f"- {item.get('category')}: {item.get('description')} (Code: {item.get('code')}, Qty: {item.get('qty')}, Limit: {item.get('limit')})"
		y = _draw_wrapped_text(c, line, x, y, width - 2 * margin, line_height=12)
		if y < margin:
			c.showPage()
			y = height - margin
			c.setFont("Helvetica", 10)

	y -= 8
	c.setFont("Helvetica-Bold", 12)
	c.drawString(x, y, "Supporting Evidence (attached separately)")
	y -= 16
	c.setFont("Helvetica", 10)

	for key, files in evidence.items():
		line = f"- {key}: {len(files)} file(s)"
		y = _draw_wrapped_text(c, line, x, y, width - 2 * margin, line_height=12)
		if y < margin:
			c.showPage()
			y = height - margin
			c.setFont("Helvetica", 10)

	c.showPage()
	c.save()
	pdf = buf.getvalue()
	buf.close()
	return pdf
