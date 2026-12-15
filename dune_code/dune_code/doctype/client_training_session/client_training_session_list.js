frappe.listview_settings["Client Training Session"] = {
	add_fields: ["status"],
	get_indicator(doc) {
		const colors = { Planned: "orange", Completed: "green", Cancelled: "gray" };
		return [__(doc.status), colors[doc.status] || "gray", "status,=," + doc.status];
	},
};
