"""Daily background jobs: renewal status and reminders, cheque due reminders."""

import frappe
from frappe.utils import date_diff, getdate, nowdate

RENEWAL_REMINDER_DAYS = (30, 15, 7, 1)
CHEQUE_REMINDER_DAYS = (3, 1, 0)


def _remind(user, doctype, name, text, date):
	if not user or user == "Guest":
		return
	if frappe.db.exists("ToDo", {"reference_type": doctype, "reference_name": name, "description": text, "status": "Open"}):
		return
	frappe.get_doc({
		"doctype": "ToDo",
		"allocated_to": user,
		"description": text,
		"reference_type": doctype,
		"reference_name": name,
		"date": date,
		"priority": "High",
	}).insert(ignore_permissions=True)


def update_renewals():
	today = getdate(nowdate())
	rows = frappe.get_all(
		"Service Renewal",
		filters={"status": ["not in", ["Renewed", "Cancelled"]]},
		fields=["name", "customer", "service", "expiry_date", "status", "owner", "assigned_to"],
	)
	for r in rows:
		if not r.expiry_date:
			continue
		days = date_diff(r.expiry_date, today)
		status = "Expired" if days < 0 else ("Due Soon" if days <= 30 else "Active")
		if status != r.status:
			frappe.db.set_value("Service Renewal", r.name, "status", status, update_modified=False)
		if days in RENEWAL_REMINDER_DAYS:
			text = f"Renewal due in {days} day(s): {r.service} for {r.customer} (expires {r.expiry_date})"
			_remind(r.assigned_to or r.owner, "Service Renewal", r.name, text, r.expiry_date)
	frappe.db.commit()


def cheque_reminders():
	today = getdate(nowdate())
	rows = frappe.get_all(
		"Cheque Register",
		filters={"status": ["in", ["Pending", "Issued"]], "docstatus": ["<", 2]},
		fields=["name", "cheque_type", "party_name", "cheque_no", "amount", "cheque_date", "owner"],
	)
	for r in rows:
		if not r.cheque_date:
			continue
		days = date_diff(r.cheque_date, today)
		if days in CHEQUE_REMINDER_DAYS:
			verb = "deposit" if r.cheque_type == "Received" else "fund account for"
			when = "today" if days == 0 else f"in {days} day(s)"
			text = f"Cheque {r.cheque_no} ({r.party_name}, {r.amount}) is due {when}: {verb} it."
			_remind(r.owner, "Cheque Register", r.name, text, r.cheque_date)
	frappe.db.commit()
