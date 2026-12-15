frappe.ui.form.on("Cheque Register", {
	setup(frm) {
		frm.set_query("party_type", () => ({ filters: { name: ["in", ["Customer", "Supplier", "Employee"]] } }));
		frm.set_query("bank_account", () => ({ filters: { is_company_account: 1 } }));
		frm.set_query("sales_invoice", () => ({ filters: { docstatus: 1, customer: frm.doc.party || undefined } }));
		frm.set_query("purchase_invoice", () => ({ filters: { docstatus: 1, supplier: frm.doc.party || undefined } }));
	},
	cheque_type(frm) {
		frm.set_value("party_type", frm.doc.cheque_type === "Issued" ? "Supplier" : "Customer");
		frm.set_value("status", frm.doc.cheque_type === "Issued" ? "Issued" : "Pending");
	},
	party(frm) {
		const map = { Customer: "customer_name", Supplier: "supplier_name", Employee: "employee_name" };
		const field = map[frm.doc.party_type];
		if (!frm.doc.party || !field) return;
		frappe.db.get_value(frm.doc.party_type, frm.doc.party, field).then((r) => {
			frm.set_value("party_name", (r.message && r.message[field]) || frm.doc.party);
		});
	},
	refresh(frm) {
		if (frm.is_new()) return;
		const next = frm.doc.cheque_type === "Received"
			? { Pending: ["Deposited"], Deposited: ["Cleared", "Bounced"], Bounced: ["Pending", "Returned"] }
			: { Issued: ["Presented"], Presented: ["Cleared", "Bounced"], Bounced: ["Issued", "Cancelled"] };
		(next[frm.doc.status] || []).forEach((s) => {
			frm.add_custom_button(__("Mark {0}", [__(s)]), () => {
				frm.set_value("status", s);
				if (["Deposited", "Presented"].includes(s) && !frm.doc.deposited_on) frm.set_value("deposited_on", frappe.datetime.get_today());
				if (s === "Cleared") frm.set_value("cleared_on", frappe.datetime.get_today());
				frm.save();
			}, __("Status"));
		});
	},
});
