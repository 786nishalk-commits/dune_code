frappe.listview_settings["Cheque Register"] = {
	add_fields: ["status", "cheque_type", "cheque_date"],
	get_indicator(doc) {
		const colors = { Pending: "orange", Issued: "orange", Deposited: "blue", Presented: "blue",
			Cleared: "green", Bounced: "red", Returned: "gray", Cancelled: "gray" };
		const overdue = ["Pending", "Issued"].includes(doc.status) && doc.cheque_date < frappe.datetime.get_today();
		return [__(overdue ? "Overdue" : doc.status), overdue ? "red" : colors[doc.status] || "gray", "status,=," + doc.status];
	},
};
