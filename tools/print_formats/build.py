"""Builds the Dune Code print format JSON and a preview with sample data.

Edit quotation.html / quotation.css in this folder, then run: python3 build.py
"""
import json, os, re, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "dune_code")
HERE = os.path.dirname(os.path.abspath(__file__))


def logo_svg():
	s = open(f"{REPO}/public/images/dunecode-logo-dark.svg").read()
	return re.sub(r'\s*role="img"', "", s)


def build(name, doc_type, html_file, css_file):
	html = open(os.path.join(HERE, html_file)).read().replace("__LOGO__", logo_svg())
	css = open(os.path.join(HERE, css_file)).read()
	folder = name.lower().replace(" ", "_").replace("-", "_")
	path = f"{REPO}/dune_code/print_format/{folder}"
	os.makedirs(path, exist_ok=True)
	open(f"{REPO}/dune_code/print_format/__init__.py", "a").close()
	open(f"{path}/__init__.py", "a").close()
	data = {
		"align_labels_right": 0, "absolute_value": 0, "creation": "2026-12-16 00:00:00.000000",
		"css": css, "custom_format": 1, "default_print_language": "en", "disabled": 0,
		"doc_type": doc_type, "docstatus": 0, "doctype": "Print Format", "font_size": 0,
		"html": html, "line_breaks": 0, "margin_bottom": 15.0, "margin_left": 12.0,
		"margin_right": 12.0, "margin_top": 12.0, "modified": "2026-12-16 00:00:00.000000",
		"modified_by": "Administrator", "module": "Dune Code", "name": name, "owner": "Administrator",
		"page_number": "Hide", "print_format_builder": 0, "print_format_builder_beta": 0,
		"print_format_type": "Jinja", "raw_printing": 0, "show_section_headings": 0, "standard": "Yes",
	}
	with open(f"{path}/{folder}.json", "w") as f:
		json.dump(data, f, indent=1)
		f.write("\n")
	return html, css


# ---------------------------------------------------------------- preview harness
class Row:
	def __init__(self, **kw):
		self.__dict__["_d"] = kw
	def __getattr__(self, k):
		return self._d.get(k)
	def __setattr__(self, k, v):
		self._d[k] = v
	def get(self, k, default=None):
		return self._d.get(k, default)
	def get_formatted(self, field, doc=None):
		v = self.get(field)
		if field == "qty":
			return f"{v:g}"
		if isinstance(v, (int, float)):
			return f"QAR {v:,.2f}"
		return v


def preview(html, css, out_html, doc):
	from jinja2 import Environment
	from types import SimpleNamespace as NS
	import datetime
	env = Environment()
	env.filters["striptags"] = lambda s: re.sub(r"<[^>]+>", "", s or "")
	co = {"company_name": "Dune Code", "phone_no": "+974 0000 0000", "email": "hello@dunecode.qa", "website": "www.dunecode.qa", "tax_id": "CR 000000"}
	frappe = NS(
		utils=NS(get_url=lambda: "BASEURL",
			formatdate=lambda d: datetime.date.fromisoformat(d).strftime("%d-%m-%Y") if d else "",
			flt=lambda v, p=2: round(float(v or 0), p)),
		db=NS(get_value=lambda dt, n, f=None, as_dict=0: co if dt == "Company" else "Muhammed Nishal"),
	)
	body = env.from_string(html).render(doc=doc, frappe=frappe, _=lambda s: s)
	body = body.replace("BASEURL/assets/dune_code", f"file://{REPO}/public")
	page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
	body {{ margin: 0; background: #fff; }}
	.print-format {{ width: 186mm; margin: 0 auto; padding: 12mm 0 !important; }}
	#footer-html {{ margin-top: 14px; }}
	{css}</style></head><body><div class="print-format">{body}</div></body></html>"""
	open(out_html, "w").write(page)


if __name__ == "__main__":
	html, css = build("Dune Code Quotation", "Quotation", "quotation.html", "quotation.css")
	items = [
		Row(idx=1, item_name="Website Design & Development", description="<p>Corporate website, up to 8 pages, bilingual English/Arabic, responsive design, contact forms and WhatsApp button. Includes 2 rounds of design revisions.</p>", qty=1, uom="Project", rate=12500.0, amount=12500.0),
		Row(idx=2, item_name="Web Hosting", description="Web Hosting", qty=1, uom="Year", rate=900.0, amount=900.0),
		Row(idx=3, item_name="Domain Registration", description="<p>dunecode-client.qa, 1 year</p>", qty=1, uom="Year", rate=250.0, amount=250.0),
		Row(idx=4, item_name="Social Media Management", description="<p>Instagram, Facebook and LinkedIn: 12 posts + 4 reels per month, monthly report.</p>", qty=3, uom="Month", rate=2500.0, amount=7500.0),
		Row(idx=5, item_name="Client Training Session", description="<p>Website admin training for 2 staff (online).</p>", qty=1, uom="Session", rate=0.0, amount=0.0),
	]
	sched = [Row(idx=1, description="Advance on confirmation", due_date="2026-12-20", invoice_portion=50, payment_amount=10575.0),
		Row(idx=2, description="On website launch", due_date="2027-01-31", invoice_portion=50, payment_amount=10575.0)]
	doc = Row(name="SAL-QTN-2026-00001", company="DUNE CODE", customer_name="Al Noor Trading W.L.L.", party_name="Al Noor Trading W.L.L.",
		contact_display="Mr. Ahmed Hassan", contact_mobile="+974 5555 1234", contact_email="ahmed@alnoor.qa",
		address_display="Building 12, Street 340<br>Al Sadd, Doha, Qatar", company_address_display="Doha, Qatar",
		transaction_date="2026-12-16", valid_till="2026-12-31", currency="QAR", owner="admin",
		dc_subject="New company website, hosting and 3-month social media launch package",
		items=items, total=21150.0, discount_amount=0, additional_discount_percentage=0, taxes=[], rounding_adjustment=0,
		grand_total=21150.0, rounded_total=21150.0, in_words="QAR Twenty One Thousand, One Hundred And Fifty only.",
		payment_schedule=sched,
		terms="<ol><li>Prices are in Qatari Riyals.</li><li>50% advance to start, balance on launch.</li><li>Content (text, photos, logo) to be provided by the client.</li><li>Hosting and domain renew yearly at the rates in force at renewal.</li><li>3 months free support after launch for bugs and small fixes.</li></ol>")
	preview(html, css, "/home/claude/pf/preview_quotation.html", doc)
	print("built")
