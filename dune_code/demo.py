"""Sample data for trying the system. Everything created is recorded, so one click removes it all again.

Load:   Home > "Load sample data"     (or: bench --site frontend execute dune_code.demo.load)
Remove: Home > "Remove sample data"   (or: bench --site frontend execute dune_code.demo.remove)
"""

import json

import frappe
from frappe.utils import add_days, getdate, nowdate

KEY = "dc_demo_docs"


def _company():
	return frappe.defaults.get_global_default("company") or frappe.db.get_value("Company", {}, "name")


def _tracked():
	return json.loads(frappe.db.get_default(KEY) or "[]")


def _save(tracked):
	frappe.db.set_default(KEY, json.dumps(tracked))


def has_demo():
	return bool(_tracked())


class Maker:
	def __init__(self):
		self.tracked = _tracked()
		self.errors = []
		self.made = 0

	def add(self, doc, submit=False):
		"""Insert (and optionally submit) a document; record it; never stop the whole load on one failure."""
		try:
			if isinstance(doc, dict):
				doc = frappe.get_doc(doc)
			doc.flags.ignore_permissions = True
			doc.insert(ignore_permissions=True)
			if submit:
				doc.submit()
			self.tracked.append([doc.doctype, doc.name])
			_save(self.tracked)
			frappe.db.commit()
			self.made += 1
			return doc
		except Exception as e:
			frappe.db.rollback()
			title = doc.get("doctype") if isinstance(doc, dict) else doc.doctype
			self.errors.append(f"{title}: {str(e)[:160]}")
			frappe.log_error(title="Dune Code sample data")
			return None


@frappe.whitelist()
def load():
	frappe.only_for("System Manager")
	if has_demo():
		return {"ok": False, "message": "Sample data is already loaded. Remove it first."}

	company = _company()
	if not company:
		return {"ok": False, "message": "Create your company first."}
	today = getdate(nowdate())
	d = lambda n: add_days(today, n)  # noqa: E731
	m = Maker()
	territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"
	cgroup = lambda g: g if frappe.db.exists("Customer Group", g) else "All Customer Groups"  # noqa: E731
	item = lambda code: code if frappe.db.exists("Item", code) else None  # noqa: E731

	# ---- Clients
	clients = [
		("Al Noor Trading", "Website Clients"), ("Pearl Clinic", "Multi-Service Clients"),
		("Gulf Star Contracting", "ERP Clients"), ("Doha Motors", "ERP Clients"),
		("Lusail Bakery", "Social Media Clients"), ("Corniche Real Estate", "Website Clients"),
	]
	cust = {}
	for name, grp in clients:
		c = m.add({"doctype": "Customer", "customer_name": f"{name} (Sample)", "customer_type": "Company",
			"customer_group": cgroup(grp), "territory": territory})
		if c:
			cust[name] = c.name
	sup = m.add({"doctype": "Supplier", "supplier_name": "Al Waha Properties (Sample)",
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name") or "All Supplier Groups"})

	# ---- Leads
	leads = [
		("Khalid", "Qatar Fresh Foods", "WhatsApp", "Web Development", "Open"),
		("Aisha", "Bloom Florist", "Instagram", "Digital Growth", "Lead"),
		("Rahul", "Metro Logistics", "Phone Call", "Business Systems", "Replied"),
		("Sara", "Smile Dental Centre", "Website Form", "Web Development", "Lead"),
		("Omar", "Desert Rose Hotel", "LinkedIn", "AI & Automation", "Open"),
		("Fatima", "Little Stars Nursery", "Referral", "Digital Growth", "Lead"),
	]
	lead_names = []
	for i, (first, org, src, line, status) in enumerate(leads):
		doc = {"doctype": "Lead", "first_name": first, "last_name": "(Sample)", "company_name": org,
			"email_id": f"sample{i + 1}@example.com", "mobile_no": f"+974 5500 00{i + 1:02d}", "status": status,
			"dc_service_interest": line}
		if frappe.db.exists("UTM Source", src):
			doc["utm_source"] = src
		l_ = m.add(doc)
		if l_:
			lead_names.append(l_.name)

	# ---- Pipeline
	opps = [
		("Lead", 0, "New", 12000, "Web Development"), ("Lead", 1, "Contacted", 8500, "Digital Growth"),
		("Lead", 2, "Requirements", 45000, "Business Systems"), ("Customer", "Pearl Clinic", "Proposal Sent", 28000, "Web Development"),
		("Customer", "Gulf Star Contracting", "Negotiation", 36000, "Business Systems"),
		("Lead", 4, "Proposal Sent", 19000, "AI & Automation"), ("Lead", 3, "New", 9500, "Web Development"),
	]
	for frm, who, stage, amt, line in opps:
		party = (lead_names[who] if isinstance(who, int) and who < len(lead_names) else None) if frm == "Lead" else cust.get(who)
		if not party:
			continue
		m.add({"doctype": "Opportunity", "opportunity_from": frm, "party_name": party, "company": company,
			"opportunity_amount": amt, "dc_stage": stage, "dc_service_interest": line, "status": "Open",
			"transaction_date": d(-20)})
	# a few closed deals for the win rate
	for frm_amt, st in ((15000, "Converted"), (22000, "Converted"), (7000, "Lost")):
		o = m.add({"doctype": "Opportunity", "opportunity_from": "Customer", "party_name": cust.get("Doha Motors") or next(iter(cust.values()), None),
			"company": company, "opportunity_amount": frm_amt, "dc_stage": "Negotiation", "transaction_date": d(-50)})
		if o:
			frappe.db.set_value("Opportunity", o.name, "status", st, update_modified=True)
			frappe.db.commit()

	# ---- Quotations waiting for an answer
	for name, it, rate, days_ago in (("Pearl Clinic", "Website Design & Development", 14500, 9),
			("Corniche Real Estate", "SEO Package", 2500, 12), ("Al Noor Trading", "Dashboard & Reports", 6800, 3)):
		if cust.get(name) and item(it):
			m.add({"doctype": "Quotation", "quotation_to": "Customer", "party_name": cust[name], "company": company,
				"transaction_date": d(-days_ago), "valid_till": d(30 - days_ago), "dc_subject": it,
				"items": [{"item_code": it, "qty": 1, "rate": rate}]}, submit=True)

	# ---- Invoices over the last 90 days, most of them paid
	inv_plan = [
		("Gulf Star Contracting", "ERP Implementation", 24000, -85, "paid"), ("Al Noor Trading", "Website Design & Development", 9800, -80, "paid"),
		("Lusail Bakery", "Social Media Management", 3200, -75, "paid"), ("Doha Motors", "ERP Customization", 6500, -66, "paid"),
		("Pearl Clinic", "Website Design & Development", 12000, -58, "paid"), ("Lusail Bakery", "Social Media Management", 3200, -45, "paid"),
		("Corniche Real Estate", "Landing Page", 4500, -40, "part"), ("Gulf Star Contracting", "AMC - Support Plan", 18000, -33, "paid"),
		("Doha Motors", "Support - Hourly", 2400, -27, "paid"), ("Al Noor Trading", "Website Maintenance", 9800, -27, "open"),
		("Lusail Bakery", "Social Media Management", 3200, -15, "paid"), ("Pearl Clinic", "WhatsApp Assistant", 11000, -10, "open"),
		("Corniche Real Estate", "SEO Package", 2500, -6, "paid"), ("Gulf Star Contracting", "ERP Customization", 22000, -3, "open"),
	]
	invoices = []
	for name, it, rate, day, pay in inv_plan:
		if not (cust.get(name) and item(it)):
			continue
		si = m.add({"doctype": "Sales Invoice", "customer": cust[name], "company": company, "set_posting_time": 1,
			"posting_date": d(day), "due_date": d(day + 15), "items": [{"item_code": it, "qty": 1, "rate": rate}]}, submit=True)
		if si:
			invoices.append((si, pay, day))

	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
	for si, pay, day in invoices:
		if pay == "open":
			continue
		try:
			pe = get_payment_entry("Sales Invoice", si.name)
			pdate = d(min(day + 9, 0))
			pe.posting_date = pdate
			pe.reference_no = f"SAMPLE-{si.name}"
			pe.reference_date = pdate
			if pay == "part":
				half = round(si.grand_total / 2)
				pe.paid_amount = pe.received_amount = half
				pe.references[0].allocated_amount = half
		except Exception as e:
			m.errors.append(f"Payment for {si.name}: {str(e)[:160]}")
			continue
		m.add(pe, submit=True)

	# ---- Projects and tasks
	projects = {}
	for name, title, line, end in (("Gulf Star Contracting", "Gulf Star ERP Rollout", "Business Systems", 25),
			("Pearl Clinic", "Pearl Clinic Website", "Web Development", 12), ("Lusail Bakery", "Lusail Bakery Social Q1", "Digital Growth", 60)):
		if cust.get(name):
			p = m.add({"doctype": "Project", "project_name": f"{title} (Sample)", "customer": cust[name], "company": company,
				"status": "Open", "dc_service_line": line, "expected_start_date": d(-30), "expected_end_date": d(end)})
			if p:
				projects[name] = p.name
	for subj, proj, due in (("Send homepage design for approval", "Pearl Clinic", -1), ("Import opening stock", "Gulf Star Contracting", 4),
			("Plan January content calendar", "Lusail Bakery", 9)):
		if projects.get(proj):
			m.add({"doctype": "Task", "subject": subj, "project": projects[proj], "status": "Open", "exp_start_date": d(-7), "exp_end_date": d(due)})

	# ---- Support tickets
	prio = lambda p: p if frappe.db.exists("Issue Priority", p) else None  # noqa: E731
	for subj, name, status, p_, days in (("Cannot log in to ERP", "Doha Motors", "Open", "High", 2),
			("Change prices on website", "Al Noor Trading", "Open", "Medium", 1), ("Add new user for accountant", "Gulf Star Contracting", "Open", "Low", 0),
			("Email not receiving", "Pearl Clinic", "Resolved", "High", 3)):
		if cust.get(name):
			iss = m.add({"doctype": "Issue", "subject": subj, "customer": cust[name], "status": status, "priority": prio(p_),
				"raised_by": "client@example.com"})
			if iss:
				frappe.db.set_value("Issue", iss.name, "opening_date", d(-days), update_modified=False)
				frappe.db.commit()

	# ---- Cheques in and out
	chq = [("Received", "Customer", "Gulf Star Contracting", "004512", 6500, 0, "Pending"),
		("Received", "Customer", "Doha Motors", "118230", 4800, 3, "Pending"),
		("Received", "Customer", "Pearl Clinic", "550961", 7000, 19, "Pending")]
	for typ, pt, name, no, amt, day, st in chq:
		if cust.get(name):
			m.add({"doctype": "Cheque Register", "cheque_type": typ, "status": st, "company": company, "party_type": pt,
				"party": cust[name], "party_name": name, "cheque_no": no, "amount": amt, "cheque_date": d(day),
				"bank_name": "QNB", "received_issued_on": d(-10)})
	if sup:
		m.add({"doctype": "Cheque Register", "cheque_type": "Issued", "status": "Issued", "company": company, "party_type": "Supplier",
			"party": sup.name, "party_name": "Al Waha Properties", "cheque_no": "000231", "amount": 4000, "cheque_date": d(11),
			"bank_name": "CBQ", "received_issued_on": d(-20), "remarks": "Office rent"})

	# ---- Renewals
	for name, svc, det, day, cost, price in (("Al Noor Trading", "Domain", "alnoor.qa", 6, 60, 120),
			("Pearl Clinic", "Hosting", "pearlclinic.qa hosting", 20, 450, 900), ("Corniche Real Estate", "SSL Certificate", "corniche.qa SSL", 45, 90, 250)):
		if cust.get(name):
			m.add({"doctype": "Service Renewal", "customer": cust[name], "service": svc, "details": det, "start_date": d(day - 365),
				"expiry_date": d(day), "billing_cycle": "Yearly", "our_cost": cost, "client_price": price})

	# ---- Training
	if cust.get("Gulf Star Contracting"):
		m.add({"doctype": "Client Training Session", "customer": cust["Gulf Star Contracting"], "project": projects.get("Gulf Star Contracting"),
			"topic": "Sales and invoicing basics", "status": "Planned", "training_date": d(5), "mode": "Onsite (Client)"})

	# ---- Monthly subscriptions (for the recurring revenue card)
	try:
		for it, cost, names in (("Social Media Management", 3200, ["Lusail Bakery"]), ("AMC - Support Plan", 1500, ["Gulf Star Contracting", "Doha Motors"])):
			if not item(it):
				continue
			plan = m.add({"doctype": "Subscription Plan", "plan_name": f"{it} Monthly (Sample)", "item": it,
				"price_determination": "Fixed Rate", "cost": cost, "billing_interval": "Month", "billing_interval_count": 1})
			if not plan:
				continue
			for n in names:
				if cust.get(n):
					m.add({"doctype": "Subscription", "party_type": "Customer", "party": cust[n], "company": company,
						"start_date": today, "plans": [{"plan": plan.name, "qty": 1}]})
	except Exception as e:
		m.errors.append(f"Subscriptions: {str(e)[:160]}")

	return {"ok": True, "made": m.made, "errors": m.errors[:8],
		"message": f"Added {m.made} sample records." + (f" {len(m.errors)} could not be added." if m.errors else "")}


@frappe.whitelist()
def remove():
	frappe.only_for("System Manager")
	tracked = _tracked()
	left, removed = [], 0
	for dt, name in reversed(tracked):
		try:
			if not frappe.db.exists(dt, name):
				continue
			doc = frappe.get_doc(dt, name)
			if doc.docstatus == 1:
				doc.flags.ignore_permissions = True
				doc.flags.ignore_links = True
				doc.cancel()
			frappe.delete_doc(dt, name, force=1, ignore_permissions=True, delete_permanently=True)
			frappe.db.commit()
			removed += 1
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Dune Code sample data removal")
			left.append([dt, name])
	_save(list(reversed(left)))
	if not left:
		frappe.db.set_default(KEY, "")
	frappe.db.commit()
	return {"ok": not left, "removed": removed, "left": len(left),
		"message": f"Removed {removed} sample records." + (f" {len(left)} could not be removed, try again." if left else "")}
