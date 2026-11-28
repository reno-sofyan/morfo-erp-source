# SPDX-License-Identifier: AGPL-3.0-or-later
from frappe.website.page_renderers.template_page import TemplatePage

from morfo_branding.crm_html import rebrand_crm_html


class MorfoCRMPage(TemplatePage):
	"""Renders Frappe CRM's own /crm page (its template and crm.py context), then rebrands the HTML.

	Registered through the page_renderer hook, which Frappe tries before its built-in TemplatePage.
	CRM's website_route_rules map every /crm/... route to the "crm" path.
	"""

	def can_render(self):
		return self.path == "crm" and super().can_render()

	def render(self):
		html = rebrand_crm_html(self.get_html())
		html = self.add_csrf_token(html)
		return self.build_response(html)
