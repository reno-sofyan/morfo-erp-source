# SPDX-License-Identifier: AGPL-3.0-or-later
import frappe
from morfo_branding.open_source import license_text

no_cache = 1

def get_context(context):
	result = license_text(frappe.form_dict.get("license_id"))
	if result is None:
		frappe.throw("Lisensi tidak ditemukan", frappe.DoesNotExistError)
	context.title, context.license_text = result
