import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, now_datetime, nowdate
from frappe.utils.password import check_password, get_decrypted_password

ROLE = "Password Keeper"
UNLOCK_SECONDS = 600  # after typing your ERP password, passwords can be shown for 10 minutes
MAX_WRONG = 5


class SavedLogin(Document):
	def validate(self):
		if self.url:
			self.url = self.url.strip()
			if "://" not in self.url:
				self.url = "https://" + self.url
			if not self.url.lower().startswith(("https://", "http://")):
				frappe.throw(_("The login page must be a normal web address."))
		if self.belongs_to != "Client":
			self.customer = None
		if self.password and not self.is_dummy_password(self.password):
			self.last_changed = nowdate()
			self.warn_about(self.password)

	def warn_about(self, new):
		if len(new) < 12:
			frappe.msgprint(_("This password is short. 12 characters or more is safer."), indicator="orange", alert=True)
		same = []
		for row in frappe.get_all("Saved Login", filters={"name": ["!=", self.name or ""]}, fields=["name", "title"]):
			if get_decrypted_password("Saved Login", row.name, raise_exception=False) == new:
				same.append(row.title)
		if same:
			frappe.msgprint(
				_("The same password is already used for: {0}. If one site leaks it, the others are open too.").format(
					frappe.utils.escape_html(", ".join(same))
				),
				title=_("Password used twice"),
				indicator="red",
			)

	def get_password(self, fieldname="password", raise_exception=True):
		# closes the general "get_password" door, so every view goes through reveal() and is recorded
		frappe.throw(_("Use the Show password button."), frappe.PermissionError)


def _key(kind):
	return f"dc_vault_{kind}:{frappe.session.user}:{frappe.session.sid}"


@frappe.whitelist(methods=["POST"])
def reveal(name: str, my_password: str | None = None):
	"""Give back one saved password after the user confirms their own ERP password."""
	user = frappe.session.user
	doc = frappe.get_doc("Saved Login", name)
	doc.check_permission("read")

	if not frappe.cache.get_value(_key("open")):
		wrong_key = f"dc_vault_wrong:{user}"
		if cint(frappe.cache.get_value(wrong_key)) >= MAX_WRONG:
			frappe.throw(_("Too many wrong tries. Wait 15 minutes."))
		if not my_password:
			return {"locked": 1}
		try:
			check_password(user, my_password)
		except frappe.AuthenticationError:
			frappe.cache.set_value(wrong_key, cint(frappe.cache.get_value(wrong_key)) + 1, expires_in_sec=900)
			frappe.local.response.pop("http_status_code", None)
			frappe.clear_last_message()
			return {"locked": 1, "wrong": 1}
		frappe.cache.delete_value(wrong_key)
		frappe.cache.set_value(_key("open"), 1, expires_in_sec=UNLOCK_SECONDS)

	secret = get_decrypted_password("Saved Login", doc.name, raise_exception=False)
	frappe.get_doc(
		{
			"doctype": "Saved Login View",
			"saved_login": doc.name,
			"title": doc.title,
			"user": user,
			"seen_on": now_datetime(),
			"ip": frappe.local.request_ip,
		}
	).insert(ignore_permissions=True)
	return {"password": secret or ""}


@frappe.whitelist(methods=["POST"])
def lock():
	frappe.cache.delete_value(_key("open"))
