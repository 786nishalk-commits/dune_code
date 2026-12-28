"""Builds the Dune Code print format JSON and a preview with sample data.

Edit document.html, receipt.html or document.css in this folder, raise STAMP below, then run: python3 build.py
"""
import json, os, re, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "dune_code")
HERE = os.path.dirname(os.path.abspath(__file__))
STAMP = "2026-12-28 21:00:00.000000"  # raise this on every change, or the ERP keeps the old design


def logo_svg():
	s = open(f"{REPO}/public/images/dunecode-logo-dark.svg").read()
	return re.sub(r'\s*role="img"', "", s)


def build(name, doc_type, html_file, css_file, words):
	html = open(os.path.join(HERE, html_file)).read().replace("__LOGO__", logo_svg())
	for k, v in words.items():
		html = html.replace(f"__{k}__", v)
	assert not re.search(r"__[A-Z0-9]+__", html), name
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
		"margin_right": 12.0, "margin_top": 12.0, "modified": STAMP,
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


def preview(html, css, out, doc, stamp=None, signature=None):
	"""Makes a sample PDF with the same engine the ERP uses (pip install plutoprint jinja2)."""
	from jinja2 import Environment
	from types import SimpleNamespace as NS
	import base64, datetime
	import plutoprint
	env = Environment()
	env.filters["striptags"] = lambda s: re.sub(r"<[^>]+>", "", s or "")
	co = {"company_name": "DUNE CODE", "dc_legal_name": "Dune Code for Services W.L.L", "dc_cr_no": "260752", "phone_no": "+974 5599 1172",
		"email": "sales@dunecode.qa", "website": "https://dunecode.qa"}
	uri = lambda p: "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode() if p else None
	money = lambda v, currency=None: f"QAR {v:,.2f}"
	frappe = NS(
		utils=NS(get_url=lambda: "BASEURL", fmt_money=money,
			formatdate=lambda d: datetime.date.fromisoformat(d).strftime("%d-%m-%Y") if d else "",
			flt=lambda v, p=2: round(float(v or 0), p)),
		db=NS(get_value=lambda dt, n, f=None, as_dict=0: co if dt == "Company" else "Muhammed Nishal"),
	)
	seal = lambda d: {"stamp": uri(stamp), "signature": uri(signature)} if d.docstatus == 1 else {}
	body = env.from_string(html).render(doc=doc, frappe=frappe, _=lambda s: s, dc_seal=seal)
	body = body.replace("BASEURL/assets/dune_code", f"file://{REPO}/public")
	page = f"<!doctype html><html><head><meta charset='utf-8'><style>body {{ margin: 0 }} {css}</style></head><body><div class='print-format'>{body}</div></body></html>"
	book = plutoprint.Book(plutoprint.PAGE_SIZE_A4, plutoprint.PageMargins(34, 34, 34, 42))
	book.load_html(page)
	book.write_to_pdf(out)


if __name__ == "__main__":
	sample = sys.argv[1:]  # optional: output folder, stamp.png, signature.png
	W = dict(THANKS="Thank you for your business.", THANKS2="Questions? WhatsApp us on +974 5599 1172.")
	made = {}
	for name, dt, kind, title, to, sign, extra in (
		("Dune Code Quotation", "Quotation", "quotation", "QUOTATION", "Prepared for", "Accepted by client",
			dict(THANKS="Thank you for considering us.", THANKS2="We look forward to building with you.")),
		("Dune Code Sales Order", "Sales Order", "order", "SALES ORDER", "Customer", "Confirmed by client", {}),
		("Dune Code Invoice", "Sales Invoice", "invoice", "INVOICE", "Billed to", "Received by client", {}),
		("Dune Code Delivery Note", "Delivery Note", "delivery", "DELIVERY NOTE", "Delivered to", "Received in good condition", {}),
	):
		made[kind] = build(name, dt, "document.html", "document.css", {"KIND": kind, "TITLE": title, "FOR": to, "SIGN": sign, **W, **extra})
	made["receipt"] = build("Dune Code Receipt", "Payment Entry", "receipt.html", "document.css", {"KIND": "receipt", **W})
	print("built", list(made))
	if sample:
		items = [
			Row(idx=1, item_name="Website Design & Development", description="<p>Company website, up to 8 pages, English and Arabic, contact form and WhatsApp button.</p>", qty=1, uom="Project", rate=1000.0, amount=1000.0),
			Row(idx=2, item_name="Business Email", description="<p>5 accounts for one year.</p>", qty=1, uom="Year", rate=0.0, amount=0.0),
			Row(idx=3, item_name="Client Training Session", description="<p>Training for 2 staff.</p>", qty=2, uom="Session", rate=100.0, amount=200.0)]
		base = dict(docstatus=1, company="DUNE CODE", customer_name="SAMPLE CLIENT", contact_display="Mr. Sample", contact_mobile="+974 0000 0000",
			address_display="Doha, Qatar", currency="QAR", owner="x", items=items, total=1200.0, discount_amount=0, taxes=[], rounding_adjustment=0,
			grand_total=1200.0, rounded_total=1200.0, in_words="QAR One Thousand Two Hundred only.", payment_schedule=[])
		docs = {
			"quotation": Row(**base, name="SAMPLE-QTN-0001", transaction_date="2026-12-28", valid_till="2027-01-27", dc_subject="New company website",
				terms="<ul><li>50% advance to start, balance on launch.</li><li>Work outside this scope is quoted separately.</li></ul>"),
			"order": Row(**base, name="SAMPLE-SO-0001", transaction_date="2026-12-28", delivery_date="2027-01-20", po_no="PO-778"),
			"invoice": Row(**base, name="SAMPLE-INV-0001", posting_date="2026-12-28", due_date="2027-01-11", outstanding_amount=600.0),
			"delivery": Row(**base, name="SAMPLE-DN-0001", posting_date="2026-12-28"),
			"receipt": Row(docstatus=1, company="DUNE CODE", name="SAMPLE-REC-0001", payment_type="Receive", posting_date="2026-12-28", paid_amount=600.0, mode_of_payment="Bank Transfer",
				party_name="SAMPLE CLIENT", in_words="QAR Six Hundred only.", reference_no="TRF-001", reference_date="2026-12-28",
				references=[Row(reference_doctype="Sales Invoice", reference_name="SAMPLE-INV-0001", total_amount=1200.0, allocated_amount=600.0)]),
		}
		for k, d in docs.items():
			preview(*made[k], f"{sample[0]}/{k}.pdf", d, *sample[1:3])
