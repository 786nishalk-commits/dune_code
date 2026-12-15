frappe.listview_settings["Service Renewal"] = {
	add_fields: ["status", "expiry_date"],
	get_indicator(doc) {
		const colors = { Active: "green", "Due Soon": "orange", Expired: "red", Renewed: "blue", Cancelled: "gray" };
		return [__(doc.status), colors[doc.status] || "gray", "status,=," + doc.status];
	},
};
