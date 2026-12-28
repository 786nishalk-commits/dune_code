frappe.listview_settings["Saved Login"] = {
	add_fields: ["two_step", "importance", "active"],
	filters: [["active", "=", 1]],
	get_indicator(doc) {
		if (!doc.active) return [__("Not in use"), "gray", "active,=,0"];
		if (doc.two_step === "On") return [__("Two-step on"), "green", "two_step,=,On"];
		if (doc.two_step === "Not offered") return [__("No two-step"), "gray", "two_step,=,Not offered"];
		if (doc.importance === "Critical") return [__("Needs two-step"), "red", "importance,=,Critical"];
		return [__("Two-step not on"), "orange", "two_step,!=,On"];
	},
};
