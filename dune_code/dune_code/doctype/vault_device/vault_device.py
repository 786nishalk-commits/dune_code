import frappe
from frappe import _
from frappe.model.document import Document


class VaultDevice(Document):
	def validate(self):
		# only device.py may add one, after a real fingerprint or face check
		if not self.flags.checked:
			frappe.throw(_("Add a device from a saved login: More > Add fingerprint or face."))
