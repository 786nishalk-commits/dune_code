// Dune Code shell: the Dune Code sidebar on every desk page, light brand theme, Home as the start page.
// Frappe's own dock and module sidebar are hidden (CSS: body.dc-shell). Everything opens in the same tab.
(function () {
	const HOME = "dunecode-home";
	const DEFAULT_PATHS = ["/app", "/app/", "/desk", "/desk/", "/app/home", "/app/desktop", "/desk/home", "/desk/desktop"];

	const I = {
		home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
		lead: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
		pipe: '<rect x="3" y="3" width="5" height="18" rx="1"/><rect x="10" y="3" width="5" height="12" rx="1"/><rect x="17" y="3" width="4" height="7" rx="1"/>',
		quote: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
		client: '<path d="M3 21h18M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/>',
		proj: '<path d="M3 7h18v13H3z"/><path d="M8 7V4h8v3"/>',
		task: '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>',
		support: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M4.9 4.9l4.3 4.3M14.8 14.8l4.3 4.3M19.1 4.9l-4.3 4.3M9.2 14.8l-4.3 4.3"/>',
		train: '<path d="M2 7l10-4 10 4-10 4z"/><path d="M6 9v5c3 2 9 2 12 0V9"/>',
		inv: '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2z"/><path d="M9 7h6M9 11h6M9 15h4"/>',
		pay: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
		coll: '<path d="M12 2v20M17 6H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
		cheque: '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 14h6M15 14h3M6 10h3"/>',
		renew: '<path d="M21 12a9 9 0 1 1-3-6.7"/><path d="M21 3v6h-6"/>',
		sub: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 15l2 2 4-4"/>',
		exp: '<path d="M3 3v18h18"/><path d="M7 9l4 4 3-3 6 6"/>',
		report: '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/>',
		search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
		gear: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
		lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4M12 15v2"/>',
		menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
		out: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>',
		user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
	};
	const ico = (k) => `<svg class="i" viewBox="0 0 24 24">${I[k] || ""}</svg>`;

	const NAV = [
		["Work", [
			["Overview", "home", [HOME]],
			["Leads", "lead", ["List", "Lead"], "leads"],
			["Pipeline", "pipe", ["List", "Opportunity", "Kanban", "Sales Pipeline"], "pipeline", "Opportunity"],
			["Quotations", "quote", ["List", "Quotation"], "quotations"],
			["Clients", "client", ["List", "Customer"]],
			["Projects", "proj", ["List", "Project"], "projects"],
			["Tasks", "task", ["List", "Task"], "tasks"],
			["Support", "support", ["List", "Issue"], "support", null, "r"],
			["Training", "train", ["List", "Client Training Session"]],
			["Passwords", "lock", ["List", "Saved Login"], null, null, null, "Password Keeper"],
		]],
		["Money", [
			["Invoices", "inv", ["List", "Sales Invoice"], "invoices"],
			["Payments", "pay", ["List", "Payment Entry"]],
			["Collections", "coll", ["query-report", "Accounts Receivable"]],
			["Cheques", "cheque", ["List", "Cheque Register"], "cheques"],
			["Renewals", "renew", ["List", "Service Renewal"], "renewals"],
			["Subscriptions", "sub", ["List", "Subscription"]],
			["Expenses", "exp", ["List", "Journal Entry"]],
			["Profit & Loss", "report", ["query-report", "Profit and Loss Statement"]],
		]],
	];

	const esc = (s) => frappe.utils.escape_html(s == null ? "" : String(s));

	const Shell = {
		built: false,
		build() {
			if (this.built || !frappe.session || frappe.session.user === "Guest") return;
			this.built = true;
			// Light theme only, as the brand guide asks
			document.documentElement.setAttribute("data-theme", "light");
			document.body.classList.add("dc-shell");

			const name = frappe.session.user_fullname || frappe.session.user;
			const initials = name.split(" ").map((s) => s[0]).slice(0, 2).join("").toUpperCase();
			const groups = NAV.map(([g, items]) => `<div class="dc-grp">${__(g)}</div>` + items.filter((n) => !n[6] || frappe.user.has_role(n[6])).map((n) =>
				`<a class="dc-nl" data-route='${JSON.stringify(n[2])}' data-dt="${esc(n[4] || n[2][1] || n[2][0])}">${ico(n[1])}<span>${__(n[0])}</span>${n[3] ? `<em class="${n[5] || ""}" data-count="${n[3]}"></em>` : ""}</a>`).join("")).join("");

			this.$el = $(`<aside class="dc-gside">
				<div class="dc-gpanel">
					<a class="dc-gbrand" data-route='["${HOME}"]'><img src="/assets/dune_code/images/dunecode-favicon.svg" alt="" width="30" height="30"><b>dune<span>code</span></b><span class="dc-tag">ERP</span></a>
					<a class="dc-gsearch" data-act="search">${ico("search")}<span>${__("Search")}</span><kbd>Ctrl K</kbd></a>
					<nav class="dc-gnav">${groups}</nav>
					<div class="dc-gsys"><i></i><span>${__("All systems normal")}</span><small class="dc-gbk"></small></div>
					<div class="dc-gme" tabindex="0">
						<div class="dc-av">${esc(initials)}</div>
						<div class="who"><b>${esc(name)}</b><span>${frappe.user.has_role("System Manager") ? __("Owner") : __("Team")}</span></div>
						<div class="dc-gmenu">
							<a data-route='${JSON.stringify(["Form", "User", frappe.session.user])}'>${ico("user")}${__("My account")}</a>
							<a data-route='["Form","System Settings"]'>${ico("gear")}${__("Settings")}</a>
							<a data-act="logout">${ico("out")}${__("Log out")}</a>
						</div>
					</div>
				</div></aside>`);
			const $after = $("body > .dock");
			$after.length ? this.$el.insertAfter($after) : this.$el.prependTo("body");
			$(`<a class="dc-mtoggle" aria-label="${__("Menu")}">${ico("menu")}</a>`).appendTo("body").on("click", () => document.body.classList.toggle("dc-side-open"));

			this.$el.on("click", "[data-route]", function (e) {
				e.preventDefault();
				document.body.classList.remove("dc-side-open");
				$(".dc-gme").removeClass("open");
				frappe.set_route(...JSON.parse($(this).attr("data-route")));
			});
			this.$el.on("click", "[data-act=search]", (e) => { e.preventDefault(); Shell.search(); });
			this.$el.on("click", "[data-act=logout]", (e) => { e.preventDefault(); frappe.app.logout(); });
			this.$el.on("click", ".dc-gme", function (e) { if (!$(e.target).closest(".dc-gmenu").length) $(this).toggleClass("open"); });
			$(document).on("click", (e) => { if (!$(e.target).closest(".dc-gme").length) $(".dc-gme").removeClass("open"); });

			this.mark();
			this.refresh();
			setInterval(() => !document.hidden && this.refresh(), 120000);
		},
		search() {
			try {
				if (frappe.search.open_awesomebar_from_global_search_shortcut) return frappe.search.open_awesomebar_from_global_search_shortcut();
			} catch (e) { /* fall through */ }
			try { frappe.searchdialog.search.open_global_search_dialog(""); } catch (e) { /* nothing */ }
		},
		// highlight the link for the page you are on
		mark() {
			if (!this.$el) return;
			const r = frappe.get_route() || [];
			const dt = ["List", "Form", "Report", "Tree", "Calendar", "Gantt", "Dashboard"].includes(r[0]) ? r[1] : r[0] === "query-report" ? r[1] : r[0];
			let hit = null;
			this.$el.find(".dc-nl").each(function () {
				const n = $(this), route = JSON.parse(n.attr("data-route"));
				if ((route[0] === "query-report" && r[0] === "query-report" && route[1] === r[1]) || (route.length === 1 && route[0] === r[0]) || (route[0] === "List" && n.attr("data-dt") === dt)) hit = hit || n;
			});
			this.$el.find(".dc-nl.on").removeClass("on");
			hit && hit.addClass("on");
			document.body.classList.toggle("dc-full", r[0] === HOME);
		},
		refresh() {
			frappe.xcall("dune_code.dashboard.get_counts").then((c) => this.setCounts(c)).catch(() => {});
		},
		setCounts(c) {
			if (!this.$el || !c) return;
			Object.entries(c).forEach(([k, v]) => {
				if (k === "system") {
					return this.$el.find(".dc-gbk").text(v && v.last_backup ? __("Backup {0}", [moment(v.last_backup).fromNow()]) : __("No backup yet"));
				}
				const $e = this.$el.find(`[data-count=${k}]`);
				const old = parseInt($e.text()) || 0;
				$e.text(v ? v : "");
				if (v && v !== old && old) { $e.addClass("bump"); setTimeout(() => $e.removeClass("bump"), 700); }
			});
		},
	};
	window.dcShell = Shell;

	function onRoute() {
		if (DEFAULT_PATHS.includes(window.location.pathname) && frappe.set_route) {
			frappe.set_route(HOME);
			return;
		}
		Shell.build();
		Shell.mark();
	}

	$(document).on("app_ready", onRoute);
	$(document).ready(() => {
		if (frappe.router && frappe.router.on) frappe.router.on("change", onRoute);
	});
	$(document).on("page-change", onRoute);
})();
