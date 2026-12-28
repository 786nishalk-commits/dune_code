frappe.ui.form.on("Saved Login", {
	refresh(frm) {
		if (frm.doc.url) frm.add_custom_button(__("Open site"), () => window.open(frm.doc.url, "_blank", "noopener"));
		if (frm.is_new()) return;
		if (frm.doc.username) frm.add_custom_button(__("Copy username"), () => frappe.utils.copy_to_clipboard(frm.doc.username));
		frm.add_custom_button(__("Show password"), () => ask(frm)).addClass("btn-primary");
		frm.add_custom_button(__("Lock now"), () => frappe.xcall(P + "lock").then(() => frappe.show_alert(__("Locked"))), __("More"));
		frm.add_custom_button(__("Who looked at it"), () => frappe.set_route("List", "Saved Login View", { saved_login: frm.doc.name }), __("More"));
		if (frm.doc.active && frm.doc.importance === "Critical" && frm.doc.two_step !== "On")
			frm.set_intro(__("This is a critical account. Turn on two-step login on the site, then set it to On here."), "orange");
	},
	onload_post_render(frm) {
		const f = frm.get_field("password");
		if (f && !f.$dc) {
			f.$dc = $(`<a class="small" href="#">${__("Make a strong password")}</a>`).appendTo(f.$wrapper.find(".form-group")).on("click", (e) => {
				e.preventDefault();
				const p = strong();
				frm.set_value("password", p);
				show(frm, p, __("New password. Set it on the site too, then save here."));
			});
		}
	},
});

const P = "dune_code.dune_code.doctype.saved_login.saved_login.";

function strong(n = 20) {
	// no look-alike letters; numbers come from the browser's secure generator
	const c = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789!@#%*-_+";
	let out = "";
	while (out.length < n) {
		const b = crypto.getRandomValues(new Uint8Array(1))[0];
		if (b < 256 - (256 % c.length)) out += c[b % c.length];
	}
	return out;
}

function ask(frm, wrong) {
	const call = (pwd) => frappe.xcall(P + "reveal", { name: frm.doc.name, my_password: pwd });
	const got = (r) => {
		if (!r.locked) return show(frm, r.password);
		const d = new frappe.ui.Dialog({
			title: __("Confirm it is you"),
			fields: [{ fieldname: "p", fieldtype: "Password", label: __("Your ERP password"), reqd: 1, description: r.wrong ? __("That was not right. Try again.") : __("Asked once every 10 minutes") }],
			primary_action_label: __("Show password"),
			primary_action({ p }) {
				d.hide();
				call(p).then(got);
			},
		});
		d.show();
	};
	call().then(got);
}

function show(frm, secret, note) {
	if (!secret) return frappe.msgprint(__("No password is saved here. It is kept in: {0}", [__(frm.doc.where_kept || "Other")]));
	const d = new frappe.ui.Dialog({
		title: frappe.utils.escape_html(frm.doc.title || __("Password")),
		fields: [{ fieldname: "h", fieldtype: "HTML" }],
		primary_action_label: __("Copy password"),
		primary_action() {
			frappe.utils.copy_to_clipboard(secret);
		},
	});
	const $b = $(`<div style="font:600 18px/1.5 monospace;background:#F3F7FB;border-radius:8px;padding:14px;word-break:break-all;user-select:all"></div>`).text(secret);
	d.fields_dict.h.$wrapper.append($b, $(`<p class="text-muted" style="margin-top:10px"></p>`).text(note || __("Closes by itself in 30 seconds.")));
	d.show();
	const t = note ? null : setTimeout(() => d.hide(), 30000);
	d.on_hide = () => {
		clearTimeout(t);
		$b.text("");
	};
}
