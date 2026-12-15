frappe.views.calendar["Client Training Session"] = {
	field_map: { start: "training_date", end: "training_date", id: "name", title: "topic" },
	get_events_method: "frappe.desk.calendar.get_events",
};
