// Dune Code Home: one screen to reach everything, without leaving the tab.
// Every tile uses frappe.set_route, so pages open inside the app with no full reload.

const DC_ICONS = {
	lead: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
	pipeline: '<rect x="3" y="3" width="5" height="18" rx="1"/><rect x="10" y="3" width="5" height="12" rx="1"/><rect x="17" y="3" width="4" height="7" rx="1"/>',
	quote: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
	client: '<path d="M3 21h18M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/>',
	project: '<path d="M3 7h18v13H3z"/><path d="M8 7V4h8v3"/>',
	task: '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>',
	training: '<path d="M2 7l10-4 10 4-10 4z"/><path d="M6 9v5c3 2 9 2 12 0V9"/>',
	support: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M4.9 4.9l4.3 4.3M14.8 14.8l4.3 4.3M19.1 4.9l-4.3 4.3M9.2 14.8l-4.3 4.3"/>',
	sub: '<path d="M21 12a9 9 0 1 1-3-6.7"/><path d="M21 3v6h-6"/>',
	renew: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
	invoice: '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2z"/><path d="M9 7h6M9 11h6M9 15h4"/>',
	payment: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
	cheque: '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 14h6M15 14h3M6 10h3"/>',
	calendar: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 10h18M8 14h2M14 14h2M8 18h2"/>',
	expense: '<path d="M12 2v20M17 6H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
	report: '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/>',
	ledger: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>',
	settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
};

const DC_SECTIONS = [
	{
		title: __("Sales & CRM"),
		tiles: [
			{ label: __("Leads"), sub: __("All enquiries"), icon: "lead", route: ["List", "Lead"] },
			{ label: __("Pipeline"), sub: __("Drag deals by stage"), icon: "pipeline", route: ["List", "Opportunity", "Kanban", "Sales Pipeline"] },
			{ label: __("Quotations"), sub: __("Proposals sent"), icon: "quote", route: ["List", "Quotation"] },
			{ label: __("Clients"), sub: __("Customer profiles"), icon: "client", route: ["List", "Customer"] },
		],
	},
	{
		title: __("Delivery"),
		tiles: [
			{ label: __("Projects"), sub: __("Websites, ERP, social"), icon: "project", route: ["List", "Project"] },
			{ label: __("Tasks"), sub: __("Team to-dos"), icon: "task", route: ["List", "Task"] },
			{ label: __("Training"), sub: __("Client sessions"), icon: "training", route: ["List", "Client Training Session"] },
			{ label: __("Support Tickets"), sub: __("Free, AMC, billable"), icon: "support", route: ["List", "Issue"] },
		],
	},
	{
		title: __("Recurring"),
		tiles: [
			{ label: __("Subscriptions"), sub: __("Monthly / yearly billing"), icon: "sub", route: ["List", "Subscription"] },
			{ label: __("Renewals"), sub: __("Domains, hosting, SSL"), icon: "renew", route: ["List", "Service Renewal"] },
			{ label: __("Renewal Calendar"), sub: __("Expiry dates"), icon: "calendar", route: ["List", "Service Renewal", "Calendar", "default"] },
		],
	},
	{
		title: __("Money"),
		tiles: [
			{ label: __("Invoices"), sub: __("Sales invoices"), icon: "invoice", route: ["List", "Sales Invoice"] },
			{ label: __("Payments"), sub: __("Received & paid"), icon: "payment", route: ["List", "Payment Entry"] },
			{ label: __("Cheques"), sub: __("In & out register"), icon: "cheque", route: ["List", "Cheque Register"] },
			{ label: __("Cheque Calendar"), sub: __("Due dates"), icon: "calendar", route: ["List", "Cheque Register", "Calendar", "default"] },
			{ label: __("Expenses"), sub: __("Bills & costs"), icon: "expense", route: ["List", "Purchase Invoice"] },
			{ label: __("Journal Entries"), sub: __("Other expenses"), icon: "ledger", route: ["List", "Journal Entry"] },
		],
	},
	{
		title: __("Reports"),
		tiles: [
			{ label: __("Profit & Loss"), sub: __("Income vs expenses"), icon: "report", route: ["query-report", "Profit and Loss Statement"] },
			{ label: __("Money Due"), sub: __("Accounts receivable"), icon: "report", route: ["query-report", "Accounts Receivable"] },
			{ label: __("Project Profit"), sub: __("Per project"), icon: "report", route: ["query-report", "Project Summary"] },
			{ label: __("Sales Funnel"), sub: __("Lead to deal"), icon: "report", route: ["sales-funnel"] },
			{ label: __("Setup"), sub: __("Services, users"), icon: "settings", route: ["List", "Item"] },
		],
	},
];

frappe.pages["dunecode-home"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Dune Code"), single_column: true });
	page.set_primary_action(__("New Lead"), () => frappe.new_doc("Lead"), "add");
	page.add_menu_item(__("New Project"), () => frappe.new_doc("Project"));
	page.add_menu_item(__("New Cheque"), () => frappe.new_doc("Cheque Register"));
	page.add_menu_item(__("New Support Ticket"), () => frappe.new_doc("Issue"));
	wrapper.dc_home = new DuneHome(page);
};

frappe.pages["dunecode-home"].on_page_show = function (wrapper) {
	if (wrapper.dc_home) wrapper.dc_home.load_stats();
};

class DuneHome {
	constructor(page) {
		this.page = page;
		this.$body = $('<div class="dc-home"></div>').appendTo(page.main);
		this.render();
	}

	render() {
		const name = (frappe.boot.user && frappe.boot.user.first_name) || frappe.session.user_fullname || "";
		const hour = new Date().getHours();
		const greet = hour < 12 ? __("Good morning") : hour < 17 ? __("Good afternoon") : __("Good evening");
		const icon = (k) => `<svg viewBox="0 0 24 24">${DC_ICONS[k] || ""}</svg>`;

		const sections = DC_SECTIONS.map(
			(s) => `
			<div class="dc-section-title">${s.title}</div>
			<div class="dc-tiles">
				${s.tiles
					.map(
						(t, i) => `<a class="dc-tile" data-route='${JSON.stringify(t.route)}'>
						<div class="dc-ico">${icon(t.icon)}</div>
						<div class="dc-tile-label">${t.label}</div>
						<div class="dc-tile-sub">${t.sub}</div></a>`
					)
					.join("")}
			</div>`
		).join("");

		this.$body.html(`
			<div class="dc-hero">
				<div class="dc-wordmark">dune<span>code</span></div>
				<div class="dc-tagline">Beyond Code.</div>
				<div class="dc-greet">${greet}${name ? ", " + frappe.utils.escape_html(name) : ""}</div>
			</div>
			<div class="dc-kpis"></div>
			<div class="dc-section-title">${__("Pipeline")}</div>
			<div class="dc-pipeline"></div>
			${sections}
		`);

		this.$body.on("click", "[data-route]", (e) => {
			e.preventDefault();
			const route = JSON.parse(e.currentTarget.getAttribute("data-route"));
			frappe.set_route(...route);
		});
		this.$body.on("click", "[data-stage]", (e) => {
			const stage = e.currentTarget.getAttribute("data-stage");
			frappe.set_route("List", "Opportunity", { status: "Open", dc_stage: stage });
		});
		this.load_stats();
	}

	load_stats() {
		frappe
			.xcall("dune_code.api.get_home_stats")
			.then((d) => this.render_stats(d))
			.catch(() => this.render_stats({}));
	}

	render_stats(d) {
		const cur = d.currency || "QAR";
		const money = (v) => (v == null ? "-" : format_currency(v, cur, 0));
		const num = (v) => (v == null ? "-" : v);
		const kpis = [
			{ label: __("New Leads"), value: num(d.new_leads), route: ["List", "Lead", { status: "Open" }] },
			{ label: __("Open Deals"), value: num(d.open_deals), route: ["List", "Opportunity", "Kanban", "Sales Pipeline"] },
			{ label: __("Active Projects"), value: num(d.active_projects), route: ["List", "Project", { status: "Open" }] },
			{ label: __("Open Tickets"), value: num(d.open_tickets), route: ["List", "Issue", { status: "Open" }], alert: d.open_tickets > 0 },
			{ label: __("Cheques Due (7 days)"), value: num(d.cheques_due), route: ["List", "Cheque Register", "Calendar", "default"], alert: d.cheques_due > 0 },
			{ label: __("Renewals Due (30 days)"), value: num(d.renewals_due), route: ["List", "Service Renewal", { status: ["in", ["Due Soon", "Expired"]] }], alert: d.renewals_due > 0 },
			{ label: __("Money Due"), value: money(d.receivable), route: ["query-report", "Accounts Receivable"] },
			{ label: __("Billed This Month"), value: money(d.billed_this_month), route: ["List", "Sales Invoice"] },
		];
		this.$body.find(".dc-kpis").html(
			kpis
				.map(
					(k) => `<div class="dc-kpi${k.alert ? " alert" : ""}" data-route='${JSON.stringify(k.route)}'>
					<div class="dc-kpi-label">${k.label}</div>
					<div class="dc-kpi-value">${k.value}</div>
					<div class="dc-kpi-bar"></div></div>`
				)
				.join("")
		);

		const stages = ["New", "Contacted", "Requirements", "Proposal Sent", "Negotiation"];
		const counts = d.stages || {};
		this.$body.find(".dc-pipeline").html(
			stages
				.map(
					(s) => `<div class="dc-stage" data-stage="${s}">
					<div class="n">${counts[s] || 0}</div><div class="l">${__(s)}</div></div>`
				)
				.join("")
		);
	}
}
