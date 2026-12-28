import frappe
from frappe import _
from frappe.model.document import Document


class SavedLoginView(Document):
	def validate(self):
		if not self.is_new():
			frappe.throw(_("This record cannot be changed."))

	def on_trash(self):
		if not frappe.flags.in_uninstall:
			frappe.throw(_("This record cannot be deleted."))
