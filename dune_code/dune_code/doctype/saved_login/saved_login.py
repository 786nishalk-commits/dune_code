import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, now_datetime, nowdate
from frappe.utils.password import check_password, get_decrypted_password

from dune_code.dune_code.doctype.vault_device import device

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


def _open(how):
	frappe.cache.set_value(_key("open"), how, expires_in_sec=UNLOCK_SECONDS)


def _password_ok(pwd):
	"""Check the user's own ERP password, with a limit on wrong tries."""
	user = frappe.session.user
	wrong_key = f"dc_vault_wrong:{user}"
	if cint(frappe.cache.get_value(wrong_key)) >= MAX_WRONG:
		frappe.throw(_("Too many wrong tries. Wait 15 minutes."))
	try:
		check_password(user, pwd)
	except frappe.AuthenticationError:
		frappe.cache.set_value(wrong_key, cint(frappe.cache.get_value(wrong_key)) + 1, expires_in_sec=900)
		frappe.local.response.pop("http_status_code", None)
		frappe.clear_last_message()
		return False
	frappe.cache.delete_value(wrong_key)
	return True


@frappe.whitelist(methods=["POST"])
def reveal(name: str, my_password: str | None = None, finger: str | None = None):
	"""Give back one saved password after a fingerprint, face or ERP password check."""
	doc = frappe.get_doc("Saved Login", name)
	doc.check_permission("read")

	if not frappe.cache.get_value(_key("open")):
		if finger:
			if not device.unlock_finish(finger):
				return {"locked": 1, "wrong": 1}
			_open("device")
		elif my_password:
			if not _password_ok(my_password):
				return {"locked": 1, "wrong": 1}
			_open("password")
		else:
			return {"locked": 1, "finger": device.unlock_begin()}

	secret = get_decrypted_password("Saved Login", doc.name, raise_exception=False)
	frappe.get_doc(
		{
			"doctype": "Saved Login View",
			"saved_login": doc.name,
			"title": doc.title,
			"user": frappe.session.user,
			"seen_on": now_datetime(),
			"ip": frappe.local.request_ip,
		}
	).insert(ignore_permissions=True)
	return {"password": secret or ""}


@frappe.whitelist(methods=["POST"])
def add_device(my_password: str | None = None):
	"""Start adding this phone or computer. Always needs the ERP password, not another device."""
	frappe.only_for(ROLE)
	if frappe.cache.get_value(_key("open")) != "password":
		if not my_password:
			return {"locked": 1}
		if not _password_ok(my_password):
			return {"locked": 1, "wrong": 1}
		_open("password")
	return {"options": device.add_begin()}


@frappe.whitelist(methods=["POST"])
def save_device(response: str, label: str | None = None):
	frappe.only_for(ROLE)
	return device.add_finish(response, label)


@frappe.whitelist(methods=["POST"])
def lock():
	frappe.cache.delete_value(_key("open"))
