import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import nowdate


class ClientTrainingSession(Document):
	def validate(self):
		if self.from_time and self.to_time and str(self.to_time) <= str(self.from_time):
			frappe.throw(_("End time must be after start time"))
		if self.client_signoff and not self.signoff_date:
			self.signoff_date = nowdate()
