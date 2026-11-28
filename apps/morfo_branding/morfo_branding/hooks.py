# SPDX-License-Identifier: AGPL-3.0-or-later
app_name = "morfo_branding"
app_title = "Morfo ERP Branding"
app_publisher = "Morfo Biner"
app_description = "Identitas visual dan teks Morfo ERP"
app_email = ""
app_license = "AGPL-3.0-or-later"

# Keep in sync with brand.py (hooks.py is loaded by Frappe without importing the app package).
_ASSETS = "/assets/morfo_branding/images"
app_logo_url = f"{_ASSETS}/morfo-erp-symbol.svg"

# Website and login pages. morfo_branding must be installed after frappe/erpnext/crm,
# because for these keys the last installed app wins.
website_context = {
	"favicon": f"{_ASSETS}/favicon.svg",
	"splash_image": f"{_ASSETS}/morfo-erp-logo.svg",
}

after_install = "morfo_branding.setup.apply_branding"
after_migrate = "morfo_branding.setup.apply_branding"

extend_bootinfo = "morfo_branding.boot.extend_bootinfo"
app_include_js = [
	"/assets/morfo_branding/js/morfo_branding.js",
	"/assets/morfo_branding/js/morfo_links.js",
]

# Rebrands Frappe CRM's /crm page after it renders (see crm_page.py).
page_renderer = ["morfo_branding.crm_page.MorfoCRMPage"]

# morfo_brand() in email templates (templates/emails/* override Frappe's: the template loader
# searches the last installed app first).
jinja = {"methods": ["morfo_branding.jinja.morfo_brand"]}

# CRM writes the invitation subject in Python, so the class is extended (CRM's code is not edited).
override_doctype_class = {
	"CRM Invitation": "morfo_branding.overrides.crm_invitation.MorfoCRMInvitation",
}

website_route_rules = [{"from_route": "/open-source/licenses/<license_id>", "to_route": "open-source/license"}]
