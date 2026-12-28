"""Fingerprint / face unlock for saved passwords (WebAuthn).

The fingerprint or face never leaves the phone or computer. The ERP only keeps a public key.
"""

import base64

import frappe
from frappe import _
from frappe.utils import cint, now_datetime

STATE_SECONDS = 180


def _host():
	return (frappe.local.request.host or "").split(":")[0].lower()


def _server():
	from dune_code.vendor.fido2.server import Fido2Server, reject_cross_origin

	return Fido2Server(
		{"id": _host(), "name": "Dune Code ERP"}, verify_top_origin=reject_cross_origin, timeout=60000
	)


def _load(row):
	from dune_code.vendor.fido2.webauthn import AttestedCredentialData

	return AttestedCredentialData(base64.b64decode(row.credential))


def _rows():
	return frappe.get_all(
		"Vault Device",
		filters={"user": frappe.session.user, "site": _host()},
		fields=["name", "credential", "sign_count"],
	)


def _state_key(kind):
	return f"dc_vault_{kind}:{frappe.session.user}:{frappe.session.sid}"


def _take_state(kind):
	state = frappe.cache.get_value(_state_key(kind))
	frappe.cache.delete_value(_state_key(kind))  # each request can be answered once only
	if not state:
		frappe.throw(_("That took too long. Please try again."))
	return state


def add_begin():
	server = _server()
	user = frappe.session.user
	options, state = server.register_begin(
		{
			"id": user.encode()[:64],
			"name": user,
			"displayName": frappe.utils.get_fullname(user),
		},
		credentials=[_load(r) for r in _rows()],
		user_verification="required",
		resident_key_requirement="preferred",
		authenticator_attachment="platform",
	)
	frappe.cache.set_value(_state_key("add"), state, expires_in_sec=STATE_SECONDS)
	return dict(options)


def add_finish(response, label):
	try:
		data = _server().register_complete(_take_state("add"), frappe.parse_json(response))
	except (ValueError, KeyError, TypeError):
		frappe.throw(_("This device could not be added. Please try again."))
	doc = frappe.new_doc("Vault Device")
	doc.update(
		{
			"label": (label or _("My device")).strip()[:100],
			"user": frappe.session.user,
			"site": _host(),
			"credential": base64.b64encode(bytes(data.credential_data)).decode(),
			"sign_count": data.counter,
		}
	)
	doc.flags.checked = True
	doc.insert(ignore_permissions=True)
	return doc.label


def unlock_begin():
	"""Options for the browser, or None when this user has no device at this address."""
	rows = _rows()
	if not rows:
		return None
	options, state = _server().authenticate_begin([_load(r) for r in rows], user_verification="required")
	frappe.cache.set_value(_state_key("unlock"), state, expires_in_sec=STATE_SECONDS)
	return dict(options)


def unlock_finish(response):
	"""True only when a registered device of this user confirmed a finger, face or device PIN."""
	from cryptography.exceptions import InvalidSignature

	from dune_code.vendor.fido2.webauthn import AuthenticationResponse

	state = _take_state("unlock")
	rows = _rows()
	try:
		answer = AuthenticationResponse.from_dict(frappe.parse_json(response))
		used = _server().authenticate_complete(state, [_load(r) for r in rows], answer)
		count = answer.response.authenticator_data.counter
	except (ValueError, KeyError, TypeError, InvalidSignature):
		return False
	row = next(r for r in rows if _load(r).credential_id == used.credential_id)
	if (count or row.sign_count) and count <= cint(row.sign_count):
		return False  # a copied key would show an old counter
	frappe.db.set_value(
		"Vault Device", row.name, {"sign_count": count, "last_used": now_datetime()}, update_modified=False
	)
	return True
