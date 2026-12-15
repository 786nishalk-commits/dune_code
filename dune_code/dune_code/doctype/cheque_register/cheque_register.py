import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, nowdate

TITLE_FIELDS = {"Customer": "customer_name", "Supplier": "supplier_name", "Employee": "employee_name"}


class ChequeRegister(Document):
	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(_("Amount must be more than zero"))
		if self.party_type and self.party and not self.party_name:
			field = TITLE_FIELDS.get(self.party_type)
			self.party_name = (frappe.db.get_value(self.party_type, self.party, field) if field else None) or self.party
		if self.cheque_type == "Issued" and self.status == "Pending":
			self.status = "Issued"
		if self.status == "Cleared" and not self.cleared_on:
			self.cleared_on = nowdate()
