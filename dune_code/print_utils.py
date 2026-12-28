"""Company stamp and signature for printed documents.

Both pictures are private files on the Company record. They are placed inside the
document itself, so no public link to them ever exists.
"""

import base64
import mimetypes

import frappe
from frappe.utils import cint

SEAL_FIELDS = ("dc_stamp", "dc_signature")


def dc_seal(doc):
	"""Stamp and signature as embedded pictures. Empty for drafts and cancelled documents."""
	seal = {"stamp": None, "signature": None}
	if cint(doc.get("docstatus")) != 1 or not doc.get("company"):
		return seal
	try:
		co = frappe.db.get_value("Company", doc.get("company"), ["dc_stamp", "dc_signature", "dc_use_seal"], as_dict=True)
		if co and cint(co.dc_use_seal):
			seal["stamp"] = _picture(co.dc_stamp)
			seal["signature"] = _picture(co.dc_signature)
	except Exception:
		# a missing picture must never stop a document from printing
		frappe.log_error(title="Dune Code: company stamp")
	return seal


def _picture(url):
	if not url:
		return None
	kind = mimetypes.guess_type(url)[0]
	if kind not in ("image/png", "image/jpeg", "image/webp"):
		return None
	name = frappe.db.get_value("File", {"file_url": url}, "name")
	if not name:
		return None
	data = frappe.get_doc("File", name).get_content()
	if isinstance(data, str):
		data = data.encode("latin-1")
	return f"data:{kind};base64,{base64.b64encode(data).decode()}"


def keep_seal_private(doc, method=None):
	"""If someone uploads the stamp or signature as a public file, make it private."""
	for field in SEAL_FIELDS:
		url = doc.get(field)
		if url and url.startswith("/files/"):
			new_url = make_private(url)
			if new_url:
				doc.db_set(field, new_url, update_modified=False)


def make_private(url):
	name = frappe.db.get_value("File", {"file_url": url}, "name")
	if not name:
		return None
	f = frappe.get_doc("File", name)
	f.is_private = 1
	f.save(ignore_permissions=True)
	return f.file_url
