import frappe
from frappe.utils import add_days, cint, getdate, nowdate


def project_validate(doc, method=None):
	"""Work out when the free support period ends from the go-live date."""
	if doc.get("dc_go_live_date"):
		days = cint(doc.get("dc_free_support_days"))
		doc.dc_free_support_until = add_days(doc.dc_go_live_date, days) if days > 0 else None
	else:
		doc.dc_free_support_until = None


def issue_validate(doc, method=None):
	"""Classify a support ticket as AMC, Free Support or Billable when nobody chose one."""
	if doc.get("dc_support_type"):
		return

	customer = doc.get("customer")
	if customer and frappe.db.exists(
		"Subscription",
		{"party_type": "Customer", "party": customer, "status": ["in", ["Active", "Past Due Date", "Unpaid", "Trialing"]]},
	):
		doc.dc_support_type = "AMC"
		return

	if doc.get("project"):
		until = frappe.db.get_value("Project", doc.project, "dc_free_support_until")
		if until and getdate(until) >= getdate(nowdate()):
			doc.dc_support_type = "Free Support"
			return

	doc.dc_support_type = "Billable"


def opportunity_validate(doc, method=None):
	"""Keep ERPNext's own Sales Stage in step with the Pipeline Stage used on the board."""
	stage = doc.get("dc_stage")
	if stage and frappe.db.exists("Sales Stage", stage):
		doc.sales_stage = stage
