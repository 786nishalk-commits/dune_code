frappe.views.calendar["Cheque Register"] = {
	field_map: { start: "cheque_date", end: "cheque_date", id: "name", title: "party_name" },
	style_map: { Received: "success", Issued: "danger" },
	filters: [
		{ fieldtype: "Select", fieldname: "cheque_type", options: "\nReceived\nIssued", label: __("Cheque Type") },
		{ fieldtype: "Select", fieldname: "status", options: "\nPending\nIssued\nDeposited\nPresented\nCleared\nBounced", label: __("Status") },
	],
	get_events_method: "frappe.desk.calendar.get_events",
};
