# SPDX-License-Identifier: AGPL-3.0-or-later
import frappe

from morfo_branding import brand, translations

# The app_logo_url hook alone is not enough: with several apps installed, Frappe's
# get_app_logo() returns the first app's logo (Frappe's own), and the desktop page reads
# Navbar Settings directly. So the identity is written into the site's settings instead.
BRANDED_SETTINGS = {
	"System Settings": {"app_name": brand.PRODUCT_NAME},
	"Website Settings": {
		"app_name": brand.PRODUCT_NAME,
		"app_logo": brand.SYMBOL_URL,
		"favicon": brand.FAVICON_URL,
		"splash_image": brand.LOGO_URL,
		# Empty footer_powered falls back to the upstream "Powered by ..." template.
		"footer_powered": brand.ATTRIBUTION,
	},
	"Navbar Settings": {"app_logo": brand.SYMBOL_URL},
}

# Settings that exist only when an app is installed: {app: {doctype: {field: value}}}.
APP_BRANDED_SETTINGS = {
	# Frappe CRM's own branding fields (sidebar logo, name, favicon of the /crm UI).
	"crm": {
		"FCRM Settings": {
			"brand_name": brand.PRODUCT_NAME,
			"brand_logo": brand.SYMBOL_URL,
			"favicon": brand.FAVICON_URL,
		},
	},
}


def apply_branding():
	"""Runs after install and after every migrate, so an upgrade never brings the upstream branding back."""
	settings = dict(BRANDED_SETTINGS)
	installed = set(frappe.get_installed_apps())
	for app, app_settings in APP_BRANDED_SETTINGS.items():
		if app in installed:
			settings.update(app_settings)
	for doctype, values in settings.items():
		for fieldname, value in values.items():
			frappe.db.set_single_value(doctype, fieldname, value)
	# System Settings.on_update mirrors its fields into defaults, but set_single_value skips on_update.
	# Boot data (sysdefaults.app_name) and system emails read the default.
	frappe.db.set_default("app_name", brand.PRODUCT_NAME)
	# Upstream names in UI text (including strings a new upstream release adds).
	translations.sync_translations(frappe.get_installed_apps())
	frappe.clear_cache()
