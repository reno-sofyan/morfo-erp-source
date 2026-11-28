# SPDX-License-Identifier: AGPL-3.0-or-later
import frappe

from morfo_branding import brand


def morfo_brand() -> dict:
	"""Brand values for Jinja templates (emails). Registered through the jinja hook."""
	return {
		"name": brand.PRODUCT_NAME,
		"attribution": brand.ATTRIBUTION,
		"site_url": frappe.utils.get_url(),
		# Absolute: email clients cannot resolve site-relative URLs.
		"email_logo_url": frappe.utils.get_url(brand.EMAIL_LOGO_URL),
	}
