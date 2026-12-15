import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils import add_months, add_years, date_diff, getdate, nowdate

DEFAULT_ITEMS = {
	"Domain": "Domain Registration",
	"Hosting": "Web Hosting",
	"ERP Hosting": "Web Hosting",
	"SSL Certificate": "SSL Certificate",
	"Business Email": "Business Email",
}


class ServiceRenewal(Document):
	def validate(self):
		if not self.details:
			self.details = self.service
		if not self.item and frappe.db.exists("Item", DEFAULT_ITEMS.get(self.service, "")):
			self.item = DEFAULT_ITEMS[self.service]
		if self.status not in ("Renewed", "Cancelled") and self.expiry_date:
			days = date_diff(self.expiry_date, getdate(nowdate()))
			self.status = "Expired" if days < 0 else ("Due Soon" if days <= 30 else "Active")


@frappe.whitelist()
def renew(name):
	"""Move the expiry date forward by one cycle."""
	doc = frappe.get_doc("Service Renewal", name)
	doc.check_permission("write")
	base = doc.expiry_date or nowdate()
	doc.start_date = base
	if doc.billing_cycle == "Monthly":
		doc.expiry_date = add_months(base, 1)
	elif doc.billing_cycle == "Two Years":
		doc.expiry_date = add_years(base, 2)
	else:
		doc.expiry_date = add_years(base, 1)
	doc.status = "Active"
	doc.save()
	return doc.expiry_date


@frappe.whitelist()
def make_invoice(source_name, target_doc=None):
	def post_process(source, target):
		if not source.item:
			frappe.throw(_("Please set the Invoice Item first"))
		target.append("items", {
			"item_code": source.item,
			"qty": 1,
			"rate": source.client_price or 0,
			"description": f"{source.service}: {source.details or ''} (renewal, current expiry {source.expiry_date})",
			"project": source.project,
		})
		target.run_method("set_missing_values")

	return get_mapped_doc(
		"Service Renewal", source_name,
		{"Service Renewal": {"doctype": "Sales Invoice", "field_map": {"customer": "customer", "project": "project"}, "field_no_map": ["status"]}},
		target_doc, post_process,
	)
