import frappe
from frappe.query_builder.functions import Count, Sum
from frappe.utils import add_days, flt, get_first_day, nowdate


def _can(doctype):
	try:
		return frappe.has_permission(doctype, "read")
	except Exception:
		return False


def _count(doctype, filters):
	if not _can(doctype):
		return None
	try:
		return frappe.db.count(doctype, filters)
	except Exception:
		return None


@frappe.whitelist()
def get_home_stats():
	"""Small, fast numbers for the Dune Code home page. Each figure is one cheap query."""
	today = nowdate()
	week = add_days(today, 7)
	month = add_days(today, 30)
	month_start = get_first_day(today)

	stages = {}
	if _can("Opportunity"):
		opp = frappe.qb.DocType("Opportunity")
		rows = (
			frappe.qb.from_(opp)
			.select(opp.dc_stage, Count(opp.name))
			.where(opp.status == "Open")
			.groupby(opp.dc_stage)
		).run()
		stages = {(stage or "New"): n for stage, n in rows}

	receivable = billed = None
	if _can("Sales Invoice"):
		si = frappe.qb.DocType("Sales Invoice")
		receivable = flt(
			(frappe.qb.from_(si).select(Sum(si.outstanding_amount)).where((si.docstatus == 1) & (si.outstanding_amount > 0))).run()[0][0]
		)
		billed = flt(
			(frappe.qb.from_(si).select(Sum(si.base_grand_total)).where((si.docstatus == 1) & (si.posting_date >= month_start))).run()[0][0]
		)

	return {
		"new_leads": _count("Lead", {"status": ["in", ["Lead", "Open", "Replied"]]}),
		"open_deals": _count("Opportunity", {"status": "Open"}),
		"stages": stages,
		"active_projects": _count("Project", {"status": "Open"}),
		"open_tickets": _count("Issue", {"status": ["in", ["Open", "Replied"]]}),
		"cheques_due": _count("Cheque Register", {"status": ["in", ["Pending", "Issued"]], "cheque_date": ["<=", week]}),
		"renewals_due": _count(
			"Service Renewal", {"status": ["in", ["Active", "Due Soon", "Expired"]], "expiry_date": ["<=", month]}
		),
		"receivable": receivable,
		"billed_this_month": billed,
		"currency": frappe.defaults.get_global_default("currency") or "QAR",
	}
