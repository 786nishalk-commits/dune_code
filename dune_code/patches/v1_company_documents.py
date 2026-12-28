"""One time: company details, private signature and the Dune Code designs as default."""

import frappe

from dune_code.install import (
	DEFAULT_PRINT_FORMATS,
	add_custom_fields,
	fill_company_details,
	get_company,
	use_print_format,
)
from dune_code.print_utils import make_private

OLD_SIGNATURE = "/files/dune-code-signature.png"


def execute():
	add_custom_fields()
	fill_company_details()

	company = get_company()
	if company and not frappe.db.get_value("Company", company, "dc_signature"):
		if frappe.db.exists("File", {"file_url": OLD_SIGNATURE}):
			try:
				url = make_private(OLD_SIGNATURE)
				frappe.db.set_value("Company", company, "dc_signature", url, update_modified=False)
			except Exception:
				frappe.log_error(title="Dune Code: signature")

	for doctype, fmt in DEFAULT_PRINT_FORMATS.items():
		use_print_format(doctype, fmt)
