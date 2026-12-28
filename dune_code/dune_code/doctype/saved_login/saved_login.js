frappe.ui.form.on("Saved Login", {
	refresh(frm) {
		if (frm.doc.url) frm.add_custom_button(__("Open site"), () => window.open(frm.doc.url, "_blank", "noopener"));
		frm.add_custom_button(__("Suggest password"), () => suggest(frm));
		if (frm.is_new()) return;
		if (frm.doc.username) frm.add_custom_button(__("Copy username"), () => frappe.utils.copy_to_clipboard(frm.doc.username));
		frm.add_custom_button(__("Show password"), () => ask(frm)).addClass("btn-primary");
		can_scan().then((ok) => ok && frm.add_custom_button(__("Add fingerprint or face"), () => add_device(), __("More")));
		frm.add_custom_button(__("My devices"), () => frappe.set_route("List", "Vault Device"), __("More"));
		frm.add_custom_button(__("Who looked at it"), () => frappe.set_route("List", "Saved Login View", { saved_login: frm.doc.name }), __("More"));
		frm.add_custom_button(__("Lock now"), () => frappe.xcall(P + "lock").then(() => frappe.show_alert(__("Locked"))), __("More"));
		if (frm.doc.active && frm.doc.importance === "Critical" && frm.doc.two_step !== "On")
			frm.set_intro(__("This is a critical account. Turn on two-step login on the site, then set it to On here."), "orange");
	},
	onload_post_render(frm) {
		const f = frm.get_field("password");
		if (f && !f.$dc)
			f.$dc = $(`<button type="button" class="btn btn-xs btn-default">${__("Suggest password")}</button>`)
				.appendTo(f.$wrapper.find(".form-group"))
				.on("click", () => suggest(frm));
	},
});

const P = "dune_code.dune_code.doctype.saved_login.saved_login.";

/* ---------- password maker ---------- */

const pick = (list) => {
	// the browser's secure generator, without favouring any character
	const max = 256 - (256 % list.length);
	for (;;) {
		const b = crypto.getRandomValues(new Uint8Array(1))[0];
		if (b < max) return list[b % list.length];
	}
};

function make({ kind, length, symbols }) {
	const low = "abcdefghijkmnpqrstuvwxyz", up = "ABCDEFGHJKLMNPQRSTUVWXYZ", num = "23456789", sym = "!@#%*-_+";
	if (kind === "easy") {
		// made-up words, 12 random syllables: easy to read out, still very hard to guess
		const word = () => Array.from({ length: 3 }, () => pick("bdfghjkmnprstvwz") + pick("aeiou")).join("");
		const w = [word(), word(), word(), word()];
		w[0] = w[0][0].toUpperCase() + w[0].slice(1);
		return w.join("-") + "-" + pick(num) + pick(num);
	}
	const sets = symbols ? [low, up, num, sym] : [low, up, num];
	for (;;) {
		const out = Array.from({ length }, () => pick(sets.join(""))).join("");
		if (sets.every((s) => [...out].some((c) => s.includes(c)))) return out;
	}
}

function suggest(frm) {
	let now = "";
	const $b = box();
	const again = () => {
		const v = d.get_values(true) || {};
		now = make({ kind: v.kind === __("Easy to read and type") ? "easy" : "random", length: Math.min(64, Math.max(12, cint(v.length) || 20)), symbols: v.symbols });
		$b.text(now);
	};
	const strongest = __("Strongest (random)");
	const d = new frappe.ui.Dialog({
		title: __("Suggest a password"),
		fields: [
			{ fieldname: "h", fieldtype: "HTML" },
			{ fieldname: "kind", fieldtype: "Select", label: __("Type"), options: [strongest, __("Easy to read and type")], default: strongest, onchange: again },
			{ fieldname: "length", fieldtype: "Int", label: __("Length"), default: 20, description: __("12 to 64"), depends_on: `eval:doc.kind=="${strongest}"`, onchange: again },
			{ fieldname: "symbols", fieldtype: "Check", label: __("Use symbols such as ! @ #"), default: 1, depends_on: `eval:doc.kind=="${strongest}"`, onchange: again },
		],
		primary_action_label: __("Use this password"),
		primary_action() {
			frappe.utils.copy_to_clipboard(now);
			frm.set_value("password", now);
			d.hide();
			frappe.show_alert({ message: __("Copied. Set it on the site first, then press Save here."), indicator: "blue" }, 10);
		},
		secondary_action_label: __("Try another"),
		secondary_action: again,
	});
	d.fields_dict.h.$wrapper.append($b, "<br>");
	d.on_hide = () => $b.text("");
	d.show();
	again();
}

/* ---------- fingerprint and face ---------- */

const b64 = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const raw = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));

async function can_scan() {
	try {
		return !!window.PublicKeyCredential && (await PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable());
	} catch (e) {
		return false;
	}
}

function ready(options) {
	const o = { ...options.publicKey, challenge: raw(options.publicKey.challenge) };
	if (o.user) o.user = { ...o.user, id: raw(o.user.id) };
	for (const k of ["excludeCredentials", "allowCredentials"]) if (o[k]) o[k] = o[k].map((c) => ({ ...c, id: raw(c.id) }));
	return { publicKey: o };
}

function answer(c, keys) {
	const response = {};
	for (const k of keys) if (c.response[k]) response[k] = b64(c.response[k]);
	return JSON.stringify({ id: c.id, rawId: b64(c.rawId), type: c.type, response, clientExtensionResults: {} });
}

const scan = async (options) =>
	answer(await navigator.credentials.get(ready(options)), ["clientDataJSON", "authenticatorData", "signature", "userHandle"]);

function device_name() {
	const u = navigator.userAgent;
	const os = /iPhone/.test(u) ? "iPhone" : /iPad/.test(u) ? "iPad" : /Android/.test(u) ? "Android phone" : /Mac/.test(u) ? "Mac" : /Windows/.test(u) ? "Windows computer" : "Computer";
	return os + " (" + (/Edg/.test(u) ? "Edge" : /Chrome|CriOS/.test(u) ? "Chrome" : /Firefox|FxiOS/.test(u) ? "Firefox" : /Safari/.test(u) ? "Safari" : "browser") + ")";
}

function add_device(pwd) {
	return frappe.xcall(P + "add_device", { my_password: pwd }).then((r) => {
		if (r.locked) return ask_password(r.wrong, __("Continue"), add_device);
		const d = new frappe.ui.Dialog({
			title: __("Add this device"),
			fields: [{ fieldname: "label", fieldtype: "Data", label: __("Name"), default: device_name(), reqd: 1, description: __("Your finger or face stays on this device. The ERP never receives it.") }],
			primary_action_label: __("Scan now"),
			async primary_action({ label }) {
				d.hide();
				try {
					const c = await navigator.credentials.create(ready(r.options));
					const name = await frappe.xcall(P + "save_device", { response: answer(c, ["clientDataJSON", "attestationObject"]), label });
					frappe.show_alert({ message: __("{0} can now open your passwords", [frappe.utils.escape_html(name)]), indicator: "green" }, 7);
				} catch (e) {
					if (!(e instanceof DOMException)) return;
					frappe.msgprint(e.name === "InvalidStateError" ? __("This device is already added.") : __("The scan was cancelled. Nothing was added."));
				}
			},
		});
		d.show();
	});
}

/* ---------- showing a password ---------- */

function ask_password(wrong, button, go, retry_scan) {
	const d = new frappe.ui.Dialog({
		title: __("Confirm it is you"),
		fields: [{ fieldname: "p", fieldtype: "Password", label: __("Your ERP password"), reqd: 1, description: wrong ? __("That was not right. Try again.") : __("Asked once every 10 minutes") }],
		primary_action_label: button,
		primary_action({ p }) {
			d.hide();
			go(p);
		},
	});
	if (retry_scan) {
		d.set_secondary_action_label(__("Use fingerprint or face"));
		d.set_secondary_action(() => {
			d.hide();
			retry_scan();
		});
	}
	d.show();
}

async function ask(frm) {
	const call = (args) => frappe.xcall(P + "reveal", { name: frm.doc.name, ...args });
	const by_password = (p) => call({ my_password: p }).then((r) => (r.locked ? type_it(r.wrong) : show(frm, r.password, true)));
	let has_device = false;
	const type_it = (wrong) => ask_password(wrong, __("Show password"), by_password, has_device ? () => ask(frm) : null);

	const r = await call();
	if (!r.locked) return show(frm, r.password);
	if (r.finger && (await can_scan())) {
		has_device = true;
		let finger;
		try {
			finger = await scan(r.finger);
		} catch (e) {
			return type_it(); // cancelled, or this device was not added yet
		}
		const s = await call({ finger });
		if (!s.locked) return show(frm, s.password);
	}
	type_it();
}

const box = () => $(`<div style="font:600 18px/1.5 monospace;background:#F3F7FB;border-radius:8px;padding:14px;word-break:break-all;user-select:all"></div>`);

async function show(frm, secret, typed) {
	if (!secret) return frappe.msgprint(__("No password is saved here. It is kept in: {0}", [__(frm.doc.where_kept || "Other")]));
	const offer = typed && (await can_scan());
	const d = new frappe.ui.Dialog({
		title: frappe.utils.escape_html(frm.doc.title || __("Password")),
		fields: [{ fieldname: "h", fieldtype: "HTML" }],
		primary_action_label: __("Copy password"),
		primary_action() {
			frappe.utils.copy_to_clipboard(secret);
		},
	});
	const $b = box().text(secret);
	d.fields_dict.h.$wrapper.append($b, $(`<p class="text-muted" style="margin-top:10px"></p>`).text(__("Closes by itself in 30 seconds.")));
	if (offer) {
		d.set_secondary_action_label(__("Use fingerprint or face next time"));
		d.set_secondary_action(() => {
			d.hide();
			add_device();
		});
	}
	d.show();
	const t = setTimeout(() => d.hide(), 30000);
	d.on_hide = () => {
		clearTimeout(t);
		$b.text("");
	};
}
