app_name = "dune_code"
app_title = "Dune Code"
app_publisher = "Dune Code"
app_description = "Dune Code ERP: CRM pipeline, projects, support, renewals, cheques and brand theme"
app_email = "dunecodeservices@gmail.com"
app_license = "mit"
app_logo_url = "/assets/dune_code/images/dunecode-logo-dark.svg"

required_apps = ["erpnext"]

# Brand theme on the desk (app) and on website pages such as the login page
app_include_css = ["/assets/dune_code/css/dune_code.css", "/assets/dune_code/css/dc_home.css"]
app_include_js = ["/assets/dune_code/js/dune_code.js"]
web_include_css = ["/assets/dune_code/css/dune_code.css", "/assets/dune_code/css/dune_code_web.css"]

website_context = {
	"favicon": "/assets/dune_code/images/dunecode-favicon.svg",
	"splash_image": "/assets/dune_code/images/dunecode-logo.svg",
}

# Tile on the apps screen, opening the Dune Code home page
add_to_apps_screen = [
	{
		"name": "dune_code",
		"logo": "/assets/dune_code/images/dunecode-favicon.svg",
		"title": "Dune Code",
		"route": "/app/dunecode-home",
	}
]

after_install = "dune_code.install.after_install"
after_migrate = "dune_code.install.after_migrate"

# Stamp and signature for print formats
jinja = {"methods": ["dune_code.print_utils.dc_seal"]}

doc_events = {
	"Company": {"on_update": "dune_code.print_utils.keep_seal_private"},
	"Project": {"validate": "dune_code.events.project_validate"},
	"Issue": {"validate": "dune_code.events.issue_validate"},
	"Opportunity": {"validate": "dune_code.events.opportunity_validate"},
}

scheduler_events = {
	"daily": [
		"dune_code.tasks.update_renewals",
		"dune_code.tasks.cheque_reminders",
	],
}
