// DUNE CODE desk helpers: open the Dune Code Home page instead of the default desktop.
(function () {
	const HOME = "dunecode-home";
	const DEFAULT_PATHS = ["/app", "/app/", "/desk", "/desk/", "/app/home", "/app/desktop"];

	function goHome() {
		if (DEFAULT_PATHS.includes(window.location.pathname) && frappe.set_route) {
			frappe.set_route(HOME);
		}
	}

	$(document).on("app_ready", goHome);
	$(document).ready(() => {
		if (frappe.router && frappe.router.on) frappe.router.on("change", goHome);
	});
})();
