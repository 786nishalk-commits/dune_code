"""Live data for the Dune Code home dashboard: one call, small fast queries, each guarded."""

import frappe
from frappe.utils import add_days, cint, date_diff, flt, getdate, nowdate


def _can(doctype):
	try:
		return bool(frappe.db.exists("DocType", doctype)) and frappe.has_permission(doctype, "read")
	except Exception:
		return False


def _safe(fn, default):
	try:
		return fn()
	except Exception:
		frappe.log_error(title="Dune Code dashboard")
		return default


def _daily(sql, start, days):
	"""Run a 'date, value' grouped query and return a list of values per day from start."""
	rows = dict((str(d), flt(v)) for d, v in frappe.db.sql(sql, {"start": start}))
	return [rows.get(str(add_days(start, i)), 0) for i in range(days)]


def _paid_daily(start, days):
	return _daily(
		"""select posting_date, sum(base_received_amount) from `tabPayment Entry`
		where docstatus=1 and payment_type='Receive' and posting_date>=%(start)s group by posting_date""",
		start, days)


def _invoiced_daily(start, days):
	return _daily(
		"""select posting_date, sum(base_grand_total) from `tabSales Invoice`
		where docstatus=1 and posting_date>=%(start)s group by posting_date""",
		start, days)


def _bucket(vals, n):
	"""Sum a long daily list into n points for a sparkline."""
	if not vals:
		return [0] * n
	size = max(1, len(vals) // n)
	out = [sum(vals[i:i + size]) for i in range(0, len(vals), size)]
	return out[-n:]


@frappe.whitelist()
def get_overview():
	today = getdate(nowdate())
	d30, d60, d90 = add_days(today, -29), add_days(today, -59), add_days(today, -89)
	user = frappe.session.user
	full_name = frappe.db.get_value("User", user, "full_name") or user
	company = frappe.defaults.get_user_default("company") or frappe.defaults.get_global_default("company")
	currency = (company and frappe.get_cached_value("Company", company, "default_currency")) or "QAR"

	out = {"user": full_name, "currency": currency, "today": str(today), "kpi": {}, "counts": {}}

	# ---------- KPIs
	if _can("Payment Entry"):
		paid90 = _safe(lambda: _paid_daily(d90, 90), [0] * 90)
		cur, prev = sum(paid90[-30:]), sum(paid90[-60:-30])
		out["kpi"]["collected"] = {"value": cur, "prev": prev, "spark": _bucket(paid90[-60:], 20)}
	else:
		paid90 = [0] * 90

	if _can("Sales Invoice"):
		inv90 = _safe(lambda: _invoiced_daily(d90, 90), [0] * 90)
		row = _safe(lambda: frappe.db.sql(
			"""select coalesce(sum(outstanding_amount),0), coalesce(sum(case when due_date<%(t)s then outstanding_amount else 0 end),0),
			count(*), count(distinct case when due_date<%(t)s then customer end)
			from `tabSales Invoice` where docstatus=1 and outstanding_amount>0""", {"t": today})[0], (0, 0, 0, 0))
		out["kpi"]["to_collect"] = {"value": flt(row[0]), "overdue": flt(row[1]), "invoices": cint(row[2]),
			"overdue_clients": cint(row[3]), "spark": _bucket(inv90[-60:], 20)}
	else:
		inv90 = [0] * 90
	out["chart"] = {"start": str(d90), "invoiced": inv90, "collected": paid90}

	if _can("Opportunity"):
		def pipe():
			total = frappe.db.sql("""select coalesce(sum(opportunity_amount),0), count(*) from `tabOpportunity` where status='Open'""")[0]
			won = frappe.db.count("Opportunity", {"status": "Converted", "modified": [">=", d90]})
			lost = frappe.db.count("Opportunity", {"status": ["in", ["Lost", "Closed"]], "modified": [">=", d90]})
			stages = frappe.db.sql("""select ifnull(dc_stage,'New'), count(*), coalesce(sum(opportunity_amount),0)
				from `tabOpportunity` where status='Open' group by dc_stage""")
			weekly = frappe.db.sql("""select yearweek(creation), count(*) from `tabOpportunity`
				where creation>=%s group by yearweek(creation) order by 1""", d90)
			return {"value": flt(total[0]), "deals": cint(total[1]),
				"win_rate": round(won * 100 / (won + lost)) if (won + lost) else None,
				"stages": {s: {"n": cint(n), "amt": flt(a)} for s, n, a in stages},
				"bars": [cint(c) for _, c in weekly][-10:]}
		out["kpi"]["pipeline"] = _safe(pipe, None)

	if _can("Subscription"):
		def mrr():
			rows = frappe.db.sql("""select s.party, sp.cost, sp.billing_interval, sp.billing_interval_count, d.qty
				from `tabSubscription` s join `tabSubscription Plan Detail` d on d.parent=s.name
				join `tabSubscription Plan` sp on sp.name=d.plan
				where s.status in ('Active','Past Due Date','Unpaid','Trialing')""")
			per = {"Day": 30, "Week": 4.345, "Month": 1, "Year": 1 / 12}
			total = sum(flt(c) * flt(q or 1) * per.get(i, 1) / max(1, cint(n) or 1) for _, c, i, n, q in rows)
			return {"value": total, "clients": len(set(r[0] for r in rows))}
		out["kpi"]["mrr"] = _safe(mrr, None)

	if _can("Issue"):
		out["kpi"]["tickets"] = _safe(lambda: {
			"open": frappe.db.count("Issue", {"status": ["in", ["Open", "Replied", "On Hold"]]}),
			"urgent": frappe.db.count("Issue", {"status": "Open", "priority": ["in", ["High", "Urgent"]]}),
		}, None)

	# ---------- Needs attention
	att = []
	if _can("Sales Invoice"):
		for r in _safe(lambda: frappe.get_all("Sales Invoice", filters={"docstatus": 1, "outstanding_amount": [">", 0], "due_date": ["<", today]},
				fields=["name", "customer_name", "outstanding_amount", "due_date"], order_by="due_date asc", limit=3), []):
			att.append({"kind": "overdue", "level": 0, "title": f"Invoice overdue {date_diff(today, r.due_date)} days", "sub": r.customer_name,
				"amount": flt(r.outstanding_amount), "action": "Collect", "route": ["Form", "Sales Invoice", r.name]})
	if _can("Cheque Register"):
		for r in _safe(lambda: frappe.get_all("Cheque Register", filters={"status": ["in", ["Pending", "Issued"]], "cheque_date": ["<=", add_days(today, 7)]},
				fields=["name", "party_name", "cheque_no", "amount", "cheque_date", "cheque_type"], order_by="cheque_date asc", limit=3), []):
			d = date_diff(r.cheque_date, today)
			when = "today" if d == 0 else (f"{-d} days ago" if d < 0 else f"in {d} days")
			att.append({"kind": "cheque", "level": 0 if d <= 0 else 1, "title": f"Cheque due {when}", "sub": f"{r.party_name} · #{r.cheque_no}",
				"amount": flt(r.amount), "action": "Deposit" if r.cheque_type == "Received" else "Fund", "route": ["Form", "Cheque Register", r.name]})
	if _can("Quotation"):
		for r in _safe(lambda: frappe.get_all("Quotation", filters={"docstatus": 1, "status": "Open", "transaction_date": ["<=", add_days(today, -7)]},
				fields=["name", "customer_name", "party_name", "grand_total", "transaction_date"], order_by="transaction_date asc", limit=2), []):
			att.append({"kind": "quote", "level": 1, "title": "Follow up quotation", "sub": f"{r.customer_name or r.party_name} · sent {date_diff(today, r.transaction_date)} days ago",
				"amount": flt(r.grand_total), "action": "Call", "route": ["Form", "Quotation", r.name]})
	if _can("Service Renewal"):
		for r in _safe(lambda: frappe.get_all("Service Renewal", filters={"status": ["in", ["Due Soon", "Expired"]]},
				fields=["name", "service", "details", "expiry_date", "client_price"], order_by="expiry_date asc", limit=2), []):
			d = date_diff(r.expiry_date, today)
			att.append({"kind": "renewal", "level": 0 if d < 0 else 1, "title": f"{r.service} {'expired' if d < 0 else 'expires in ' + str(d) + ' days'}",
				"sub": r.details, "amount": flt(r.client_price), "action": "Renew", "route": ["Form", "Service Renewal", r.name]})
	if _can("Issue"):
		for r in _safe(lambda: frappe.get_all("Issue", filters={"status": "Open", "opening_date": ["<=", add_days(today, -1)]},
				fields=["name", "subject", "customer", "opening_date", "dc_support_type"], order_by="opening_date asc", limit=2), []):
			att.append({"kind": "ticket", "level": 2, "title": f"Ticket waiting {date_diff(today, r.opening_date)} days", "sub": f"{r.customer or ''} · {r.subject}".strip(" ·"),
				"tag": r.dc_support_type, "action": "Reply", "route": ["Form", "Issue", r.name]})
	if _can("Task"):
		for r in _safe(lambda: frappe.get_all("Task", filters={"status": ["not in", ["Completed", "Cancelled", "Template"]], "exp_end_date": ["<=", today]},
				fields=["name", "subject", "project", "exp_end_date"], order_by="exp_end_date asc", limit=2), []):
			att.append({"kind": "task", "level": 1, "title": f"Task due: {r.subject}", "sub": r.project or "", "action": "Open", "route": ["Form", "Task", r.name]})
	att.sort(key=lambda a: a["level"])
	out["attention"] = {"items": att[:5], "total": len(att)}

	# ---------- Income by service (this year)
	if _can("Sales Invoice"):
		def by_service():
			rows = frappe.db.sql("""select ii.item_group, sum(ii.base_net_amount) from `tabSales Invoice Item` ii
				join `tabSales Invoice` si on si.name=ii.parent where si.docstatus=1 and si.posting_date>=%s group by ii.item_group""",
				f"{today.year}-01-01")
			return [{"name": g or "Other", "value": flt(v)} for g, v in rows if flt(v) > 0]
		out["by_service"] = _safe(by_service, [])

	# ---------- Recent activity
	act = []
	if _can("Payment Entry"):
		for r in _safe(lambda: frappe.get_all("Payment Entry", filters={"docstatus": 1, "payment_type": "Receive"},
				fields=["name", "party_name", "base_received_amount", "modified"], order_by="modified desc", limit=3), []):
			act.append({"who": r.party_name, "what": "Payment received", "amount": flt(r.base_received_amount), "at": str(r.modified), "route": ["Form", "Payment Entry", r.name]})
	if _can("Lead"):
		for r in _safe(lambda: frappe.get_all("Lead", fields=["name", "lead_name", "company_name", "utm_source", "creation"], order_by="creation desc", limit=3), []):
			act.append({"who": r.company_name or r.lead_name, "what": f"New lead{(' from ' + r.utm_source) if r.utm_source else ''}", "tag": "Lead", "at": str(r.creation), "route": ["Form", "Lead", r.name]})
	if _can("Quotation"):
		for r in _safe(lambda: frappe.get_all("Quotation", filters={"docstatus": 1}, fields=["name", "customer_name", "grand_total", "modified"], order_by="modified desc", limit=2), []):
			act.append({"who": r.customer_name, "what": "Quotation sent", "tag": "Quote", "at": str(r.modified), "route": ["Form", "Quotation", r.name]})
	if _can("Issue"):
		for r in _safe(lambda: frappe.get_all("Issue", filters={"status": ["in", ["Resolved", "Closed"]]}, fields=["name", "customer", "subject", "modified"], order_by="modified desc", limit=2), []):
			act.append({"who": r.customer or r.subject, "what": "Support ticket solved", "tag": "Solved", "at": str(r.modified), "route": ["Form", "Issue", r.name]})
	act.sort(key=lambda a: a["at"], reverse=True)
	out["activity"] = act[:4]

	# ---------- Next 30 days
	ev, end = [], add_days(today, 30)
	if _can("Cheque Register"):
		for r in _safe(lambda: frappe.get_all("Cheque Register", filters={"status": ["in", ["Pending", "Issued"]], "cheque_date": ["between", [today, end]]},
				fields=["cheque_date", "amount", "cheque_type", "party_name"]), []):
			ev.append({"date": str(r.cheque_date), "kind": "cheque_in" if r.cheque_type == "Received" else "cheque_out", "amount": flt(r.amount), "label": r.party_name})
	if _can("Service Renewal"):
		for r in _safe(lambda: frappe.get_all("Service Renewal", filters={"status": ["not in", ["Renewed", "Cancelled"]], "expiry_date": ["between", [today, end]]},
				fields=["expiry_date", "client_price", "details"]), []):
			ev.append({"date": str(r.expiry_date), "kind": "renewal", "amount": flt(r.client_price), "label": r.details})
	if _can("Sales Invoice"):
		for r in _safe(lambda: frappe.get_all("Sales Invoice", filters={"docstatus": 1, "outstanding_amount": [">", 0], "due_date": ["between", [today, end]]},
				fields=["due_date", "outstanding_amount", "customer_name"]), []):
			ev.append({"date": str(r.due_date), "kind": "invoice", "amount": flt(r.outstanding_amount), "label": r.customer_name})
	ev.sort(key=lambda e: e["date"])
	out["upcoming"] = {"events": ev, "due_in": sum(e["amount"] for e in ev if e["kind"] in ("cheque_in", "invoice", "renewal"))}

	out["counts"] = get_counts()
	from dune_code.demo import has_demo
	out["demo"] = has_demo()
	out["is_admin"] = "System Manager" in frappe.get_roles()

	# ---------- System card: last backup file time if visible
	out["system"] = _safe(_backup_info, {})
	return out


def _backup_info():
	import os
	path = frappe.get_site_path("private", "backups")
	if not os.path.isdir(path):
		return {}
	files = [os.path.join(path, f) for f in os.listdir(path) if f.endswith(".sql.gz")]
	if not files:
		return {}
	from datetime import datetime
	latest = max(files, key=os.path.getmtime)
	return {"last_backup": datetime.fromtimestamp(os.path.getmtime(latest)).strftime("%Y-%m-%d %H:%M"), "count": len(files)}


@frappe.whitelist()
def get_counts():
	"""Small numbers shown beside the sidebar links on every page."""
	c = {}
	pairs = [("leads", "Lead", {"status": ["in", ["Lead", "Open", "Replied"]]}), ("pipeline", "Opportunity", {"status": "Open"}),
		("quotations", "Quotation", {"docstatus": 1, "status": "Open"}), ("projects", "Project", {"status": "Open"}),
		("tasks", "Task", {"status": ["in", ["Open", "Working", "Overdue"]]}), ("support", "Issue", {"status": "Open"}),
		("renewals", "Service Renewal", {"status": ["in", ["Due Soon", "Expired"]]}), ("cheques", "Cheque Register", {"status": ["in", ["Pending", "Issued"]]}),
		("invoices", "Sales Invoice", {"docstatus": 1, "outstanding_amount": [">", 0]})]
	for key, dt, f in pairs:
		if _can(dt):
			c[key] = _safe(lambda dt=dt, f=f: frappe.db.count(dt, f), None)
	c["system"] = _safe(_backup_info, {})
	return c
