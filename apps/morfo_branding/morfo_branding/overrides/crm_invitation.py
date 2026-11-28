# SPDX-License-Identifier: AGPL-3.0-or-later
import frappe
from crm.fcrm.doctype.crm_invitation.crm_invitation import CRMInvitation
from frappe import _

from morfo_branding import brand


class MorfoCRMInvitation(CRMInvitation):
	"""Frappe CRM's invitation, with the product name in the subject.

	Mirrors CRMInvitation.invite_via_email (crm v16.5.0), which hard-codes "Frappe CRM".
	Re-check this method when upgrading CRM.
	"""

	def invite_via_email(self):
		invite_link = frappe.utils.get_url(f"/api/method/crm.api.accept_invitation?key={self.key}")
		if frappe.local.dev_server:
			print(f"Invite link for {self.email}: {invite_link}")

		frappe.sendmail(
			recipients=self.email,
			subject=_("You have been invited to join {0}").format(brand.PRODUCT_NAME),
			template="crm_invitation",
			args={"title": brand.PRODUCT_NAME, "invite_link": invite_link},
			now=True,
		)
		self.db_set("email_sent_at", frappe.utils.now())
