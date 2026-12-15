frappe.ui.form.on("Service Renewal", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Renewal Invoice"), () => {
			frappe.model.open_mapped_doc({
				method: "dune_code.dune_code.doctype.service_renewal.service_renewal.make_invoice",
				frm,
			});
		}, __("Create"));
		if (!["Cancelled"].includes(frm.doc.status)) {
			frm.add_custom_button(__("Renewed: extend one cycle"), () => {
				frappe.call({
					method: "dune_code.dune_code.doctype.service_renewal.service_renewal.renew",
					args: { name: frm.doc.name },
					freeze: true,
				}).then((r) => {
					frappe.show_alert({ message: __("New expiry: {0}", [frappe.datetime.str_to_user(r.message)]), indicator: "green" });
					frm.reload_doc();
				});
			});
		}
	},
});
