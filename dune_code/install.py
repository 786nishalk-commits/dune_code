"""Sets up Dune Code master data. Safe to run many times: it only adds what is missing."""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

SERVICE_LINES = ["Web Development", "Business Systems", "AI & Automation", "Digital Growth", "Support & Training"]
SERVICE_LINE_OPTIONS = "\n" + "\n".join(SERVICE_LINES)

UOMS = ["Hour", "Month", "Year", "Project", "Session"]

CUSTOMER_GROUPS = [
	"Website Clients",
	"ERP Clients",
	"Social Media Clients",
	"AI & Automation Clients",
	"Multi-Service Clients",
]

ITEM_GROUPS = ["Web Development", "Business Systems", "AI & Automation", "Digital Growth", "Support & Training", "Hosting & Domains"]

# ERPNext 15+ stores lead sources as "UTM Source" ("Walk In" already exists there)
LEAD_SOURCES = [
	"Phone Call", "WhatsApp", "Instagram", "Facebook", "LinkedIn", "TikTok", "X (Twitter)",
	"Email", "Website Form", "Referral", "Google Ads",
]

SALES_STAGES = ["New", "Contacted", "Requirements", "Proposal Sent", "Negotiation"]

# (item_code, item_group, uom, description)
SERVICES = [
	("Website Design & Development", "Web Development", "Project", "New website: design, development, content setup and launch."),
	("E-commerce Store Setup", "Web Development", "Project", "Online store setup with products, payments and shipping."),
	("Website Maintenance", "Web Development", "Month", "Monthly updates, backups, security and small changes."),
	("Landing Page", "Web Development", "Project", "Single campaign or product landing page."),
	("ERP Implementation", "Business Systems", "Project", "ERP setup: requirements, configuration, data import, training and go-live."),
	("ERP Customization", "Business Systems", "Hour", "Custom features, reports, print formats and workflows."),
	("CRM Setup", "Business Systems", "Project", "CRM pipeline, lead capture and follow-up setup."),
	("Dashboard & Reports", "Business Systems", "Project", "Business dashboards and custom reports."),
	("WhatsApp Assistant", "AI & Automation", "Project", "WhatsApp chatbot / AI assistant setup."),
	("Workflow Automation", "AI & Automation", "Project", "Automating business processes and integrations."),
	("Social Media Management", "Digital Growth", "Month", "Monthly content, posting and community management."),
	("Paid Ads Management", "Digital Growth", "Month", "Meta / Google ads campaign management (ad spend billed separately)."),
	("SEO Package", "Digital Growth", "Month", "Monthly search engine optimisation."),
	("Content & Design Package", "Digital Growth", "Month", "Posts, reels and graphic design package."),
	("Client Training Session", "Support & Training", "Session", "Training session for client staff."),
	("Support - Hourly", "Support & Training", "Hour", "Paid support billed per hour."),
	("AMC - Support Plan", "Support & Training", "Month", "Annual maintenance / support contract (billed monthly or yearly)."),
	("Web Hosting", "Hosting & Domains", "Year", "Website hosting."),
	("Domain Registration", "Hosting & Domains", "Year", "Domain name registration / renewal."),
	("SSL Certificate", "Hosting & Domains", "Year", "SSL certificate."),
	("Business Email", "Hosting & Domains", "Year", "Business email accounts."),
]

EXPENSE_ACCOUNTS = [
	"Hosting & Servers",
	"Software Subscriptions",
	"Advertising & Marketing",
	"Freelancers & Contractors",
	"Domain & SSL Costs",
	"Communication & Internet",
	"Office Rent",
	"Bank Charges & Fees",
]

# Filled in on the Company record only where it is still empty
COMPANY_DETAILS = {
	"dc_legal_name": "Dune Code for Services W.L.L",
	"dc_cr_no": "260752",
	"phone_no": "+974 5599 1172",
	"email": "sales@dunecode.qa",
	"website": "https://dunecode.qa",
}

CUSTOM_FIELDS = {
	"Company": [
		dict(fieldname="dc_print_section", label="Dune Code Documents", fieldtype="Section Break",
			insert_after="registration_details"),
		dict(fieldname="dc_legal_name", label="Legal Name on Documents", fieldtype="Data", insert_after="dc_print_section"),
		dict(fieldname="dc_cr_no", label="CR Number", fieldtype="Data", insert_after="dc_legal_name"),
		dict(fieldname="dc_bank_details", label="Bank Details for Invoices", fieldtype="Small Text",
			description="Shown on invoices only. Leave empty to hide.", insert_after="dc_cr_no"),
		dict(fieldname="dc_print_col", fieldtype="Column Break", insert_after="dc_bank_details"),
		dict(fieldname="dc_use_seal", label="Print Stamp and Signature", fieldtype="Check", default="1",
			description="Added to submitted documents only, never to drafts.", insert_after="dc_print_col"),
		dict(fieldname="dc_stamp", label="Company Stamp", fieldtype="Attach Image", insert_after="dc_use_seal"),
		dict(fieldname="dc_signature", label="Authorised Signature", fieldtype="Attach Image", insert_after="dc_stamp"),
	],
	"Lead": [
		dict(fieldname="dc_service_interest", label="Service Interest", fieldtype="Select",
			options=SERVICE_LINE_OPTIONS, insert_after="status", in_list_view=1, in_standard_filter=1),
	],
	"Opportunity": [
		dict(fieldname="dc_stage", label="Pipeline Stage", fieldtype="Select",
			options="\n".join(SALES_STAGES), default="New", insert_after="sales_stage",
			in_list_view=1, in_standard_filter=1),
		dict(fieldname="dc_service_interest", label="Service Interest", fieldtype="Select",
			options=SERVICE_LINE_OPTIONS, insert_after="dc_stage", in_standard_filter=1),
	],
	"Quotation": [
		dict(fieldname="dc_subject", label="Subject", fieldtype="Data",
			description="One line shown at the top of the printed quotation, e.g. New website and 3-month social media package",
			insert_after="customer_name"),
	],
	"Project": [
		dict(fieldname="dc_section", label="Dune Code", fieldtype="Section Break", insert_after="expected_end_date"),
		dict(fieldname="dc_service_line", label="Service Line", fieldtype="Select",
			options=SERVICE_LINE_OPTIONS, insert_after="dc_section", in_standard_filter=1),
		dict(fieldname="dc_go_live_date", label="Go-Live / Handover Date", fieldtype="Date", insert_after="dc_service_line"),
		dict(fieldname="dc_col", fieldtype="Column Break", insert_after="dc_go_live_date"),
		dict(fieldname="dc_free_support_days", label="Free Support (days)", fieldtype="Int",
			default="30", insert_after="dc_col"),
		dict(fieldname="dc_free_support_until", label="Free Support Until", fieldtype="Date",
			read_only=1, insert_after="dc_free_support_days"),
	],
	"Issue": [
		dict(fieldname="dc_support_type", label="Support Type", fieldtype="Select",
			options="\nFree Support\nAMC\nBillable",
			description="Filled automatically when empty: AMC if the client has an active subscription, "
			"Free Support if the project is inside its free support period, otherwise Billable.",
			insert_after="priority", in_list_view=1, in_standard_filter=1),
		dict(fieldname="dc_hours_spent", label="Hours Spent", fieldtype="Float", insert_after="dc_support_type"),
		dict(fieldname="dc_billed", label="Billed", fieldtype="Check", insert_after="dc_hours_spent"),
	],
}


def after_install():
	setup(branding=True)


def after_migrate():
	# Branding is only applied on first install, so later changes made in the UI are kept.
	setup(branding=False)


def setup(branding=False):
	steps = [
		create_uoms, create_groups, create_lead_sources, create_sales_stages, create_services,
		add_custom_fields, fill_company_details, create_accounts_and_cost_centers, create_pipeline_board, set_default_print_formats,
	]
	if branding:
		steps.append(apply_branding)
	for step in steps:
		try:
			step()
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"Dune Code setup: {step.__name__}")


def ensure(doctype, name, values):
	if frappe.db.exists(doctype, name):
		return
	frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True)


def create_uoms():
	for u in UOMS:
		ensure("UOM", u, {"uom_name": u})


def create_groups():
	for g in CUSTOMER_GROUPS:
		ensure("Customer Group", g, {"customer_group_name": g, "parent_customer_group": "All Customer Groups"})
	ensure("Item Group", "Services", {"item_group_name": "Services", "parent_item_group": "All Item Groups", "is_group": 1})
	for g in ITEM_GROUPS:
		ensure("Item Group", g, {"item_group_name": g, "parent_item_group": "Services"})


def create_lead_sources():
	if frappe.db.exists("DocType", "UTM Source"):
		for s in LEAD_SOURCES:
			ensure("UTM Source", s, {"name": s})
		# Show the Source fields openly on Lead and Opportunity instead of in a folded section
		from frappe.custom.doctype.property_setter.property_setter import make_property_setter
		for dt in ("Lead", "Opportunity"):
			meta = frappe.get_meta(dt)
			if meta.get_field("utm_analytics_section"):
				make_property_setter(dt, "utm_analytics_section", "collapsible", 0, "Check", validate_fields_for_doctype=False)
				make_property_setter(dt, "utm_analytics_section", "label", "Lead Source", "Data", validate_fields_for_doctype=False)
	elif frappe.db.exists("DocType", "Lead Source"):
		for s in LEAD_SOURCES + ["Walk-in"]:
			ensure("Lead Source", s, {"source_name": s})


def create_sales_stages():
	for s in SALES_STAGES:
		ensure("Sales Stage", s, {"stage_name": s})


def create_services():
	for code, group, uom, desc in SERVICES:
		ensure("Item", code, {
			"item_code": code, "item_name": code, "item_group": group, "stock_uom": uom,
			"is_stock_item": 0, "include_item_in_manufacturing": 0, "is_sales_item": 1,
			"is_purchase_item": 0, "description": desc,
		})


def add_custom_fields():
	create_custom_fields(CUSTOM_FIELDS, update=True)


def get_company():
	return frappe.defaults.get_global_default("company") or frappe.db.get_value("Company", {}, "name")


def fill_company_details():
	company = get_company()
	if not company:
		return
	now = frappe.db.get_value("Company", company, list(COMPANY_DETAILS), as_dict=True) or {}
	missing = {k: v for k, v in COMPANY_DETAILS.items() if not now.get(k)}
	if missing:
		frappe.db.set_value("Company", company, missing)
		frappe.clear_document_cache("Company", company)


def create_accounts_and_cost_centers():
	company = get_company()
	if not company:
		return
	abbr = frappe.get_cached_value("Company", company, "abbr")

	parent = frappe.db.get_value("Account", {"company": company, "account_name": "Indirect Expenses", "is_group": 1})
	if parent:
		for acc in EXPENSE_ACCOUNTS:
			ensure("Account", f"{acc} - {abbr}", {
				"account_name": acc, "parent_account": parent, "company": company, "account_type": "Expense Account",
			})

	root_cc = frappe.db.get_value("Cost Center", {"company": company, "is_group": 1}, "name", order_by="lft asc")
	if root_cc:
		for line in SERVICE_LINES:
			ensure("Cost Center", f"{line} - {abbr}", {
				"cost_center_name": line, "parent_cost_center": root_cc, "company": company, "is_group": 0,
			})


def create_pipeline_board():
	if frappe.db.exists("Kanban Board", "Sales Pipeline"):
		return
	columns = [{"column_name": s, "status": "Active"} for s in SALES_STAGES]
	frappe.get_doc({
		"doctype": "Kanban Board",
		"kanban_board_name": "Sales Pipeline",
		"reference_doctype": "Opportunity",
		"field_name": "dc_stage",
		"private": 0,
		"columns": columns,
	}).insert(ignore_permissions=True)


def apply_branding():
	logo = "/assets/dune_code/images/dunecode-logo-dark.svg"
	splash = "/assets/dune_code/images/dunecode-logo.svg"
	favicon = "/assets/dune_code/images/dunecode-favicon.svg"
	ws = frappe.get_single("Website Settings")
	ws.app_name = "Dune Code"
	ws.app_logo = splash  # navy tile version, readable on the white login card
	ws.favicon = favicon
	ws.splash_image = splash
	ws.flags.ignore_mandatory = True
	ws.save(ignore_permissions=True)

	if frappe.db.exists("DocType", "Navbar Settings"):
		frappe.db.set_single_value("Navbar Settings", "app_logo", logo)


DEFAULT_PRINT_FORMATS = {
	"Quotation": "Dune Code Quotation",
	"Sales Order": "Dune Code Sales Order",
	"Sales Invoice": "Dune Code Invoice",
	"Delivery Note": "Dune Code Delivery Note",
	"Payment Entry": "Dune Code Receipt",
}


def set_default_print_formats():
	"""Use the Dune Code print formats by default, unless someone already chose another default."""
	for doctype, fmt in DEFAULT_PRINT_FORMATS.items():
		current = frappe.db.get_value(
			"Property Setter", {"doc_type": doctype, "property": "default_print_format"}, "value"
		)
		if not current or current == f"{doctype} Classic":
			use_print_format(doctype, fmt)


def use_print_format(doctype, fmt):
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	if frappe.db.exists("Print Format", fmt):
		make_property_setter(doctype, None, "default_print_format", fmt, "Data", for_doctype=True,
			validate_fields_for_doctype=False)
