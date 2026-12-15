frappe.views.calendar["Service Renewal"] = {
	field_map: { start: "expiry_date", end: "expiry_date", id: "name", title: "details" },
	get_events_method: "frappe.desk.calendar.get_events",
};
