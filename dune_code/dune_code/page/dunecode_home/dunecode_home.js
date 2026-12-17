// Dune Code Home (light). Live data, animated: numbers count up, charts draw in, buttons respond.
// Everything opens with frappe.set_route, so the user never leaves the tab.

const DCI = {
	home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
	lead: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
	pipe: '<rect x="3" y="3" width="5" height="18" rx="1"/><rect x="10" y="3" width="5" height="12" rx="1"/><rect x="17" y="3" width="4" height="7" rx="1"/>',
	proj: '<path d="M3 7h18v13H3z"/><path d="M8 7V4h8v3"/>',
	client: '<path d="M3 21h18M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/>',
	support: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M4.9 4.9l4.3 4.3M14.8 14.8l4.3 4.3M19.1 4.9l-4.3 4.3M9.2 14.8l-4.3 4.3"/>',
	renew: '<path d="M21 12a9 9 0 1 1-3-6.7"/><path d="M21 3v6h-6"/>',
	cheque: '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 14h6M15 14h3M6 10h3"/>',
	coll: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
	report: '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/>',
	search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
	bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/>',
	plus: '<path d="M12 5v14M5 12h14"/>',
	alert: '<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
	file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
	task: '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>',
	cal: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
	refresh: '<path d="M21 12a9 9 0 1 1-2.6-6.4L21 8"/><path d="M21 3v5h-5"/>',
};
const ico = (k) => `<svg class="i" viewBox="0 0 24 24">${DCI[k] || ""}</svg>`;
const esc = (s) => frappe.utils.escape_html(s == null ? "" : String(s));
const REDUCED = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

frappe.pages["dunecode-home"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({ parent: wrapper, title: __("Home"), single_column: true });
	wrapper.dc = new DCHome(wrapper);
	$(wrapper).on("hide", () => {
		document.body.classList.remove("dc-full");
		wrapper.dc.stop();
	});
};
frappe.pages["dunecode-home"].on_page_show = function (wrapper) {
	document.body.classList.add("dc-full");
	wrapper.dc && wrapper.dc.load();
};

class DCHome {
	constructor(wrapper) {
		this.$w = $(wrapper).find(".layout-main-section");
		this.prev = {}; // last shown numbers, so refreshes animate from old to new
		this.first = true;
		this.$w.html(this.shell());
		this.bind();
	}

	// ---------- helpers
	money(v, short) {
		v = flt(v);
		if (short && Math.abs(v) >= 1e6) return (v / 1e6).toFixed(1) + "M";
		if (short && Math.abs(v) >= 1e4) return (v / 1e3).toFixed(1) + "k";
		return v.toLocaleString("en-US", { maximumFractionDigits: 0 });
	}
	// a number that will count up: data-to holds the target, data-fmt how to print it
	num(key, v, fmt = "int", prefix = "") {
		const from = this.prev[key] != null ? this.prev[key] : 0;
		this.prev[key] = flt(v);
		return `<span class="dc-num" data-from="${from}" data-to="${flt(v)}" data-fmt="${fmt}" data-pre="${esc(prefix)}">${prefix}${this.fmt(REDUCED ? v : from, fmt)}</span>`;
	}
	fmt(v, f) {
		if (f === "money") return this.money(v);
		if (f === "short") return this.money(v, true);
		if (f === "pct") return Math.round(v) + "%";
		return Math.round(v).toLocaleString("en-US");
	}
	route(r) { if (r) frappe.set_route(...r); }

	// ---------- static frame (shows instantly, before data arrives)
	shell() {
		return `<div class="dc-app">
		<main class="dc-main">
			<div class="dc-top dc-in" style="--d:1">
				<div class="dc-crumb"><b class="dc-hi"></b></div>
				<a class="dc-search dc-press" data-act="search" style="margin-left:auto">${ico("search")}${__("Search clients, invoices, tickets…")}<kbd>Ctrl K</kbd></a>
				<span class="dc-live"><i></i><span class="dc-live-t">${__("Live")}</span></span>
				<a class="dc-demo dc-press" data-act="demo" style="display:none"></a>
				<a class="dc-ib dc-press" data-act="refresh" title="${__("Refresh")}">${ico("refresh")}</a>
				<a class="dc-ib dc-press" data-route='["List","Notification Log"]' title="${__("Notifications")}">${ico("bell")}</a>
				<a class="dc-btn dc-press" data-route='["Form","Lead","new"]'>${ico("plus")}${__("New lead")}</a>
			</div>
			<div class="dc-body"><div class="dc-kpis">${'<div class="dc-card dc-k dc-skel"><div class="l">&nbsp;</div><div class="row"><div class="v">—</div></div></div>'.repeat(5)}</div></div>
		</main></div>`;
	}

	bind() {
		const me = this;
		this.$w.on("click", "[data-route]", function (e) {
			const r = $(this).attr("data-route");
			if (r) { e.preventDefault(); me.route(JSON.parse(r)); }
		});
		this.$w.on("click", "[data-act=search]", () => frappe.searchdialog ? frappe.searchdialog.search.init_search("", "global_search") : $("#navbar-search").focus());
		this.$w.on("click", "[data-act=demo]", (e) => { e.preventDefault(); this.demo(); });
		this.$w.on("click", "[data-act=refresh]", (e) => { $(e.currentTarget).addClass("spin"); this.load(true); });
		// soft ripple on any pressable thing
		this.$w.on("pointerdown", ".dc-press, .dc-k, .dc-li", function (e) {
			if (REDUCED) return;
			const r = this.getBoundingClientRect(), s = document.createElement("span");
			s.className = "dc-ripple";
			s.style.left = e.clientX - r.left + "px"; s.style.top = e.clientY - r.top + "px";
			this.appendChild(s); setTimeout(() => s.remove(), 600);
		});
	}

	stop() { clearInterval(this.timer); }

	demo() {
		const run = (method, msg) => frappe.xcall(method, {}, "POST", { freeze: true, freeze_message: msg }).then((r) => {
			if (r.errors && r.errors.length) {
				frappe.msgprint({ title: __("Sample data"), indicator: "orange", message: `${esc(r.message)}<br><br><small>${r.errors.map(esc).join("<br>")}</small>` });
			} else {
				frappe.show_alert({ message: r.message, indicator: r.ok ? "green" : "orange" }, 5);
			}
			this.prev = {};
			this.first = true; // replay the opening animation with the new numbers
			this.load();
			window.dcShell && window.dcShell.refresh();
		});
		if (this.d && this.d.demo) {
			frappe.confirm(__("Remove all sample records (clients, deals, invoices, payments, cheques, tickets)? Your own records are not touched."),
				() => run("dune_code.demo.remove", __("Removing sample data…")));
		} else {
			run("dune_code.demo.load", __("Adding sample data… this takes about a minute"));
		}
	}

	load(manual) {
		this.stop();
		frappe.xcall("dune_code.dashboard.get_overview").then((d) => {
			this.render(d);
			this.$w.find("[data-act=refresh]").removeClass("spin");
			if (manual) frappe.show_alert({ message: __("Updated"), indicator: "green" }, 2);
		});
		// live: refresh every 60s while the page is open; numbers glide to new values
		this.timer = setInterval(() => !document.hidden && frappe.xcall("dune_code.dashboard.get_overview").then((d) => this.render(d)), 60000);
	}

	// ---------- render with data
	render(d) {
		this.d = d;
		const cur = d.currency || "QAR";
		const k = d.kpi || {};
		this.$w.find(".dc-crumb b").text(__("Overview"));
		this.$w.find(".dc-live-t").text(__("Live") + " · " + moment(d.today).format("MMM D"));

		window.dcShell && window.dcShell.setCounts(Object.assign({}, d.counts, { system: d.system }));
		const hr = moment().hour();
		this.$w.find(".dc-hi").text(`${hr < 12 ? __("Good morning") : hr < 17 ? __("Good afternoon") : __("Good evening")}, ${(d.user || "").split(" ")[0]}`);
		const $demo = this.$w.find("[data-act=demo]");
		if (d.is_admin) {
			$demo.show().toggleClass("on", !!d.demo)
				.html(d.demo ? `<i class="dot"></i><span>${__("Sample data on")}</span> · ${__("Remove")}` : `<span>${__("Load sample data")}</span>`);
		}
		const empty = d.is_admin && !d.demo && !(k.collected && k.collected.value) && !(k.to_collect && k.to_collect.value) && !(k.pipeline && k.pipeline.deals);
		const html = `${empty ? `<div class="dc-card dc-welcome dc-in" style="--d:1"><div><b>${__("Your system is ready but still empty")}</b>
			<span>${__("Load sample clients, deals, invoices and cheques to see how everything looks. You can remove them with one click.")}</span></div>
			<a class="dc-btn dc-press" data-act="demo">${__("Load sample data")}</a></div>` : ""}
		<div class="dc-kpis">${this.kpis(k, cur)}</div>
		<div class="dc-g1">
			<div class="dc-card dc-in" style="--d:7">${this.mainChart(d.chart, cur)}</div>
			<div class="dc-card dc-in" style="--d:8">${this.attention(d.attention, cur)}</div>
		</div>
		<div class="dc-g3">
			<div class="dc-card dc-in" style="--d:9">${this.pipeline(k.pipeline, cur)}</div>
			<div class="dc-card dc-in" style="--d:10">${this.donut(d.by_service, cur)}</div>
			<div class="dc-card dc-in" style="--d:11">${this.activity(d.activity, cur)}</div>
		</div>
		<div class="dc-card dc-tl dc-in" style="--d:12">${this.timeline(d.upcoming, d.today, cur)}</div>`;

		const $b = this.$w.find(".dc-body");
		$b.toggleClass("dc-first", this.first).html(html);
		this.first = false;
		this.animate($b[0]);
		this.chartHover($b.find(".dc-chart")[0]);
	}

	kpis(k, cur) {
		const chg = (a, b) => {
			if (!b) return a ? `<span class="dc-chg dc-up">${__("new")}</span>` : `<span class="dc-chg dc-nt">—</span>`;
			const p = ((a - b) / b) * 100;
			return `<span class="dc-chg ${p >= 0 ? "dc-up" : "dc-dn"}">${p >= 0 ? "↑" : "↓"} ${Math.abs(p).toFixed(0)}%</span>`;
		};
		const out = [];
		const c = k.collected, t = k.to_collect, p = k.pipeline, m = k.mrr, tk = k.tickets;
		out.push(this.kpi(__("Collected · 30 days"), c ? this.num("k1", c.value, "money") : "—", cur,
			c ? this.spark(c.spark, "var(--cy)", "k1") : "", c ? `${chg(c.value, c.prev)} ${__("vs last 30 days")}` : "", ["query-report", "General Ledger"], 2));
		out.push(this.kpi(__("To collect"), t ? this.num("k2", t.value, "money") : "—", cur,
			t ? this.spark(t.spark, "var(--bl)", "k2") : "",
			t ? (t.overdue ? `<span class="dc-chg dc-dn">${this.money(t.overdue)} ${__("overdue")}</span> ${__("{0} clients", [t.overdue_clients])}` : `<span class="dc-chg dc-up">${__("nothing overdue")}</span>`) : "",
			["query-report", "Accounts Receivable"], 3));
		out.push(this.kpi(__("Open pipeline"), p ? this.num("k3", p.value, "money") : "—", cur,
			p ? this.bars(p.bars) : "", p ? `${__("{0} deals", [p.deals])}${p.win_rate != null ? ` · ${__("win rate")} ${p.win_rate}%` : ""}` : "",
			["List", "Opportunity", "Kanban", "Sales Pipeline"], 4));
		out.push(this.kpi(__("Monthly recurring"), m ? this.num("k4", m.value, "money") : "—", cur,
			"", m ? __("{0} subscription clients", [m.clients]) : __("Add subscriptions to track"), ["List", "Subscription"], 5));
		const urgent = tk ? tk.urgent : 0, open = tk ? tk.open : 0;
		out.push(this.kpi(__("Open tickets"), tk ? this.num("k5", open) : "—", "",
			tk ? this.ring(open ? urgent / open : 0) : "", tk ? (urgent ? `<span class="dc-chg dc-dn">${urgent} ${__("urgent")}</span>` : `<span class="dc-chg dc-up">${__("none urgent")}</span>`) : "",
			["List", "Issue"], 6));
		return out.join("");
	}
	kpi(label, val, cur, vis, sub, route, d) {
		return `<div class="dc-card dc-k dc-in" style="--d:${d}" data-route='${JSON.stringify(route)}'>
			<div class="l">${label}</div>
			<div class="row"><div class="v">${val}${cur ? ` <small>${cur}</small>` : ""}</div>${vis}</div>
			<div class="s">${sub}</div></div>`;
	}

	// ---------- small visuals
	spark(vals, color, id) {
		vals = vals && vals.length ? vals : [0, 0];
		const w = 58, h = 28, mx = Math.max(...vals, 1);
		const pts = vals.map((v, i) => [(i / (vals.length - 1)) * w, h - 3 - (v / mx) * (h - 6)]);
		const line = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
		return `<svg class="dc-spark" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
			<defs><linearGradient id="g${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity=".28"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>
			<path class="dc-area" d="${line}L${w} ${h}L0 ${h}Z" fill="url(#g${id})"/>
			<path class="dc-draw" pathLength="1" d="${line}" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round"/></svg>`;
	}
	bars(vals) {
		vals = vals && vals.length ? vals : [0];
		const mx = Math.max(...vals, 1);
		return `<div class="dc-mbars">${vals.map((v, i) => `<i style="height:${Math.max(8, (v / mx) * 100)}%;--i:${i}"></i>`).join("")}</div>`;
	}
	ring(f) {
		const C = 2 * Math.PI * 12;
		return `<svg class="dc-ring" width="32" height="32" viewBox="0 0 32 32"><circle cx="16" cy="16" r="12" fill="none" stroke="var(--track)" stroke-width="4"/>
			<circle class="dc-arc" cx="16" cy="16" r="12" fill="none" stroke="var(--red)" stroke-width="4" stroke-linecap="round"
			stroke-dasharray="${C}" style="--off:${C * (1 - f)};--full:${C}" transform="rotate(-90 16 16)"/></svg>`;
	}

	mainChart(ch, cur) {
		if (!ch) return `<div class="dc-ch"><h3>${__("Invoiced vs collected")}</h3></div><div class="dc-empty">${__("No invoice data yet")}</div>`;
		const W = 760, H = 270, P = { l: 44, r: 10, t: 10, b: 24 };
		const inv = ch.invoiced, col = ch.collected, n = inv.length;
		// 7-day rolling sums so the lines are readable, not spiky
		const roll = (a) => a.map((_, i) => a.slice(Math.max(0, i - 6), i + 1).reduce((s, v) => s + v, 0));
		const A = roll(inv), B = roll(col);
		const mx = Math.max(...A, ...B, 1) * 1.15;
		const x = (i) => P.l + (i / (n - 1)) * (W - P.l - P.r), y = (v) => P.t + (1 - v / mx) * (H - P.t - P.b);
		const path = (a) => a.map((v, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1)).join("");
		const grid = [0, 0.25, 0.5, 0.75, 1].map((f) => {
			const v = mx * f, yy = y(v);
			return `<line x1="${P.l}" x2="${W - P.r}" y1="${yy}" y2="${yy}" stroke="var(--grid)"/><text x="${P.l - 8}" y="${yy + 3}" text-anchor="end" font-size="10" fill="var(--mu)">${this.money(v, true)}</text>`;
		}).join("");
		const start = moment(ch.start);
		const xl = [0, 30, 60, 89].map((i) => `<text x="${x(i)}" y="${H - 6}" text-anchor="${i ? (i === 89 ? "end" : "middle") : "start"}" font-size="10" fill="var(--mu)">${start.clone().add(i, "days").format("MMM D")}</text>`).join("");
		this._chart = { A, B, x, y, start, n, W, H, P, cur };
		const tA = A[n - 1], tB = B[n - 1];
		return `<div class="dc-ch"><h3>${__("Invoiced vs collected")}</h3><span class="dc-pl dc-nt">${__("90 days · 7-day totals")}</span>
			<div class="lg"><span><i style="background:var(--bl)"></i>${__("Invoiced")}</span><span><i style="background:var(--cy)"></i>${__("Collected")}</span></div></div>
			<div class="dc-chart"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
				<defs><linearGradient id="dcgA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#41DDCF" stop-opacity=".25"/><stop offset="1" stop-color="#41DDCF" stop-opacity="0"/></linearGradient></defs>
				${grid}${xl}
				<path class="dc-area" d="${path(B)}L${x(n - 1)} ${y(0)}L${x(0)} ${y(0)}Z" fill="url(#dcgA)"/>
				<path class="dc-draw slow" pathLength="1" d="${path(A)}" fill="none" stroke="var(--bl)" stroke-width="2" stroke-linejoin="round"/>
				<path class="dc-draw slow" pathLength="1" d="${path(B)}" fill="none" stroke="var(--cy)" stroke-width="2.2" stroke-linejoin="round" style="animation-delay:.25s"/>
				<line class="dc-hl" y1="${P.t}" y2="${H - P.b}" stroke="var(--tx)" stroke-opacity=".25" stroke-dasharray="3 3" style="display:none"/>
				<circle class="dc-d1 dc-pop" cx="${x(n - 1)}" cy="${y(tA)}" r="4" fill="#fff" stroke="var(--bl)" stroke-width="2"/>
				<circle class="dc-d2 dc-pop" cx="${x(n - 1)}" cy="${y(tB)}" r="4" fill="#fff" stroke="var(--cy)" stroke-width="2"/>
			</svg><div class="dc-tip"></div></div>`;
	}
	chartHover(el) {
		if (!el || !this._chart) return;
		const c = this._chart, svg = el.querySelector("svg"), tip = el.querySelector(".dc-tip");
		const hl = el.querySelector(".dc-hl"), d1 = el.querySelector(".dc-d1"), d2 = el.querySelector(".dc-d2");
		el.addEventListener("mousemove", (e) => {
			const r = svg.getBoundingClientRect(), sx = ((e.clientX - r.left) / r.width) * c.W;
			const i = Math.max(0, Math.min(c.n - 1, Math.round(((sx - c.P.l) / (c.W - c.P.l - c.P.r)) * (c.n - 1))));
			const X = c.x(i);
			hl.setAttribute("x1", X); hl.setAttribute("x2", X); hl.style.display = "";
			d1.setAttribute("cx", X); d1.setAttribute("cy", c.y(c.A[i])); d2.setAttribute("cx", X); d2.setAttribute("cy", c.y(c.B[i]));
			tip.innerHTML = `<b>${__("Week to")} ${c.start.clone().add(i, "days").format("MMM D")}</b><br><i style="background:var(--bl)"></i>${__("Invoiced")} ${this.money(c.A[i])} ${c.cur}<br><i style="background:var(--cy)"></i>${__("Collected")} ${this.money(c.B[i])} ${c.cur}`;
			const px = (X / c.W) * r.width;
			tip.style.display = "block";
			tip.style.left = Math.min(px + 12, r.width - tip.offsetWidth - 4) + "px";
			tip.style.top = Math.max(0, ((c.y(Math.max(c.A[i], c.B[i])) / c.H) * r.height) - 50) + "px";
		});
		el.addEventListener("mouseleave", () => {
			tip.style.display = "none"; hl.style.display = "none";
			d1.setAttribute("cx", c.x(c.n - 1)); d1.setAttribute("cy", c.y(c.A[c.n - 1]));
			d2.setAttribute("cx", c.x(c.n - 1)); d2.setAttribute("cy", c.y(c.B[c.n - 1]));
		});
	}

	attention(a, cur) {
		const look = { overdue: ["alert", "#E5484D"], cheque: ["cheque", "#F5A524"], quote: ["file", "#536DFE"], renewal: ["renew", "#0E8A7F"], ticket: ["support", "#8A5CF6"], task: ["task", "#66758A"] };
		const items = (a && a.items) || [];
		const rows = items.map((it, i) => {
			const [ic, col] = look[it.kind] || ["alert", "#66758A"];
			return `<div class="dc-li dc-slide" style="--i:${i}" data-route='${JSON.stringify(it.route)}'>
				<div class="ic" style="background:${col}1A;color:${col}">${ico(ic)}</div>
				<div style="min-width:0"><b>${esc(it.title)}</b><span>${esc(it.sub)}</span></div>
				<div class="r">${it.amount ? `<b>${this.money(it.amount)} <small>${cur}</small></b>` : it.tag ? `<span class="dc-pl dc-nt">${esc(it.tag)}</span>` : ""}<em>${__(it.action)} ›</em></div></div>`;
		}).join("");
		return `<div class="dc-ch"><h3>${__("Needs attention")}</h3>${a && a.total ? `<span class="dc-pl dc-dn">${a.total}</span>` : ""}</div>
			${rows || `<div class="dc-empty">✓ ${__("All clear. Nothing urgent today.")}</div>`}`;
	}

	pipeline(p, cur) {
		const st = ["New", "Contacted", "Requirements", "Proposal Sent", "Negotiation"];
		const cols = ["#A2B6C8", "#8FA2FF", "#536DFE", "#41DDCF", "#0E8A7F"];
		const s = (p && p.stages) || {};
		const mx = Math.max(...st.map((x) => (s[x] || {}).amt || 0), 1);
		const rows = st.map((x, i) => {
			const v = s[x] || { n: 0, amt: 0 };
			return `<div class="dc-st" data-route='${JSON.stringify(["List", "Opportunity", { dc_stage: x, status: "Open" }])}'>
				<div class="t"><span>${__(x)} <span>· ${v.n}</span></span><b>${this.money(v.amt, true)}</b></div>
				<div class="dc-prog"><i style="--w:${(v.amt / mx) * 100}%;background:${cols[i]};--i:${i}"></i></div></div>`;
		}).join("");
		return `<div class="dc-ch"><h3>${__("Pipeline by stage")}</h3><a class="more" data-route='["List","Opportunity","Kanban","Sales Pipeline"]'>${__("Open board")} ›</a></div>${rows}`;
	}

	donut(list, cur) {
		list = (list || []).sort((a, b) => b.value - a.value).slice(0, 5);
		const cols = ["#536DFE", "#41DDCF", "#0D1422", "#8FA2FF", "#A2B6C8"];
		const tot = list.reduce((s, x) => s + x.value, 0);
		if (!tot) return `<div class="dc-ch"><h3>${__("Income by service")}</h3></div><div class="dc-empty">${__("Income will show after your first invoice this year")}</div>`;
		const R = 38, C = 2 * Math.PI * R;
		let acc = 0;
		const arcs = list.map((x, i) => {
			const f = x.value / tot, seg = Math.max(0, f * C - 2);
			const a = `<circle class="dc-seg" cx="50" cy="50" r="${R}" fill="none" stroke="${cols[i]}" stroke-width="12"
				stroke-dasharray="${seg} ${C}" stroke-dashoffset="${-acc * C}" style="--i:${i};--len:${seg}" transform="rotate(-90 50 50)"/>`;
			acc += f; return a;
		}).join("");
		return `<div class="dc-ch"><h3>${__("Income by service")}</h3><span class="more">${moment().year()}</span></div>
			<div class="dc-dn-w"><svg width="118" height="118" viewBox="0 0 100 100" style="flex:none">${arcs}
				<text x="50" y="48" text-anchor="middle" font-size="12" font-weight="700" font-family="Space Grotesk, Inter, sans-serif" fill="var(--tx)">${this.money(tot, true)}</text>
				<text x="50" y="60" text-anchor="middle" font-size="7" fill="var(--mu)">${cur}</text></svg>
			<div class="dc-leg">${list.map((x, i) => `<div><span><i style="background:${cols[i]}"></i>${esc(x.name)}</span><b>${Math.round((x.value / tot) * 100)}%</b></div>`).join("")}</div></div>`;
	}

	activity(list, cur) {
		const rows = (list || []).map((a, i) => {
			const ini = (a.who || "?").split(" ").map((s) => s[0]).slice(0, 2).join("").toUpperCase();
			return `<div class="dc-li dc-slide" style="--i:${i}" data-route='${JSON.stringify(a.route)}'>
				<div class="dc-av" style="width:28px;height:28px;font-size:10px">${esc(ini)}</div>
				<div style="min-width:0"><b>${esc(a.who)}</b><span>${esc(a.what)} · ${moment(a.at).fromNow()}</span></div>
				<div class="r">${a.amount ? `<span class="dc-chg dc-up">+${this.money(a.amount)}</span>` : a.tag ? `<span class="dc-pl dc-nt">${esc(a.tag)}</span>` : ""}</div></div>`;
		}).join("");
		return `<div class="dc-ch"><h3>${__("Recent activity")}</h3></div>${rows || `<div class="dc-empty">${__("Activity will appear here as you work")}</div>`}`;
	}

	timeline(u, today, cur) {
		const ev = (u && u.events) || [];
		const col = { cheque_in: "#0C8F63", cheque_out: "#E5484D", renewal: "#F5A524", invoice: "#536DFE" };
		const t0 = moment(today);
		const marks = ev.map((e, i) => {
			const dd = moment(e.date).diff(t0, "days"), left = (dd / 30) * 100;
			return `<span class="mk dc-pop" style="left:${left}%;background:${col[e.kind]};--i:${i}" title="${esc(moment(e.date).format("MMM D"))} · ${esc(e.label)} · ${this.money(e.amount)} ${cur}"></span>`;
		}).join("");
		const labs = [0, 7, 14, 21, 30].map((dd) => `<span class="lab" style="left:${(dd / 30) * 100}%">${dd ? t0.clone().add(dd, "days").format("MMM D") : __("Today")}</span>`).join("");
		return `<span class="dc-tlbtn">${ico("cal")}${__("Next 30 days")}</span>
			<div class="dc-tlz"><div class="ticks">${"<i></i>".repeat(30)}</div><span class="now"></span>${marks}${labs}</div>
			<div class="dc-tlr"><b>${this.num("tl", (u && u.due_in) || 0, "money")} ${cur}</b><span>${__("{0} payments and renewals due", [ev.length])}</span></div>`;
	}

	// ---------- motion: one orchestrated entrance, then counters
	animate(root) {
		// let the browser paint the start state, then flip to the end state so CSS transitions run
		requestAnimationFrame(() => requestAnimationFrame(() => root.classList.add("dc-go")));
		const els = root.parentNode.parentNode.querySelectorAll(".dc-num");
		els.forEach((el) => {
			const from = flt(el.dataset.from), to = flt(el.dataset.to), f = el.dataset.fmt, pre = el.dataset.pre || "";
			if (REDUCED || from === to) { el.textContent = pre + this.fmt(to, f); return; }
			const card = el.closest("[style*='--d']");
			const delay = this.first === false && from ? 0 : (card ? parseInt(getComputedStyle(card).getPropertyValue("--d")) || 0 : 0) * 50 + 150;
			// every counter finishes by 2.4s after open (refreshes: 1s), well inside the 3s budget
			const dur = this.first === false && from ? 1000 : Math.min(1600, 2400 - delay), t0 = performance.now() + delay;
			const ease = (t) => 1 - Math.pow(1 - t, 5);
			const step = (now) => {
				const t = Math.min(1, Math.max(0, (now - t0) / dur));
				el.textContent = pre + this.fmt(from + (to - from) * ease(t), f);
				if (t < 1) requestAnimationFrame(step);
				else if (from !== to && from !== 0) { el.classList.add("dc-flash"); setTimeout(() => el.classList.remove("dc-flash"), 900); }
			};
			requestAnimationFrame(step);
		});
	}
}
