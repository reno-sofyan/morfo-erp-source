# SPDX-License-Identifier: AGPL-3.0-or-later
"""Email branding: template overrides, the morfo_brand() jinja method and the CRM invitation subject."""

import importlib
import pathlib
import re
import sys
import types
import unittest

APP_DIR = pathlib.Path(__file__).resolve().parents[1]
APP_ROOT = APP_DIR.parent
EMAILS = APP_DIR / "templates" / "emails"
UPSTREAM = re.compile(r"frappe|erpnext", re.IGNORECASE)


def visible(template: str) -> str:
	"""Template text without Jinja comments, which never reach the recipient."""
	return re.sub(r"\{#.*?#\}", "", template, flags=re.S)


class TestEmailTemplates(unittest.TestCase):
	def test_overrides_exist_where_frappe_looks_for_them(self):
		for name in ("email_footer.html", "auth_email.html", "crm_invitation.html"):
			self.assertTrue((EMAILS / name).is_file(), name)

	def test_no_upstream_brand_in_visible_template_text(self):
		for path in EMAILS.glob("*.html"):
			self.assertIsNone(UPSTREAM.search(visible(path.read_text())), path.name)

	def test_footer_replaces_upstream_lines_with_attribution(self):
		footer = (EMAILS / "email_footer.html").read_text()
		self.assertNotIn("for line in default_mail_footer", footer)
		self.assertIn("morfo.attribution", footer)
		# The standard footer can still be switched off in System Settings.
		self.assertIn("{% if default_mail_footer %}", footer)

	def test_copied_frappe_templates_keep_their_mit_notice(self):
		for name in ("email_footer.html", "auth_email.html"):
			text = (EMAILS / name).read_text()
			self.assertIn("Frappe Technologies", text, name)
			self.assertIn("MIT", text, name)

	def test_auth_email_falls_back_to_morfo_logo(self):
		text = (EMAILS / "auth_email.html").read_text()
		self.assertIn("morfo.email_logo_url", text)
		self.assertIn("morfo.site_url", text)


class FrappeStubCase(unittest.TestCase):
	def setUp(self):
		self.saved = dict(sys.modules)
		frappe = types.ModuleType("frappe")
		frappe.utils = types.SimpleNamespace(
			get_url=lambda path="": "https://tenant.example" + path, now=lambda: "2026-11-27 10:00:00"
		)
		frappe._ = lambda text: text
		frappe.local = types.SimpleNamespace(dev_server=False)
		self.sent = []
		frappe.sendmail = lambda **kwargs: self.sent.append(kwargs)
		sys.modules["frappe"] = frappe
		sys.path.insert(0, str(APP_ROOT))
		for name in list(sys.modules):
			if name.startswith("morfo_branding"):
				del sys.modules[name]
		self.frappe = frappe

	def tearDown(self):
		sys.path.remove(str(APP_ROOT))
		sys.modules.clear()
		sys.modules.update(self.saved)


class TestJinjaMethod(FrappeStubCase):
	def test_morfo_brand_values(self):
		jinja = importlib.import_module("morfo_branding.jinja")
		brand = importlib.import_module("morfo_branding.brand")
		values = jinja.morfo_brand()
		self.assertEqual(values["name"], brand.PRODUCT_NAME)
		self.assertEqual(values["attribution"], brand.ATTRIBUTION)
		self.assertEqual(values["email_logo_url"], "https://tenant.example" + brand.EMAIL_LOGO_URL)
		self.assertTrue(values["email_logo_url"].endswith(".png"), "most email clients do not render SVG")
		self.assertTrue((APP_DIR / "public" / brand.EMAIL_LOGO_URL.removeprefix("/assets/morfo_branding/")).is_file())

	def test_registered_in_hooks(self):
		hooks = importlib.import_module("morfo_branding.hooks")
		self.assertIn("morfo_branding.jinja.morfo_brand", hooks.jinja["methods"])
		self.assertEqual(
			hooks.override_doctype_class["CRM Invitation"],
			"morfo_branding.overrides.crm_invitation.MorfoCRMInvitation",
		)


class TestCrmInvitation(FrappeStubCase):
	def setUp(self):
		super().setUp()

		class CRMInvitation:
			key = "abc123"
			email = "new.user@example.com"

			def db_set(self, field, value):
				self.saved_field = (field, value)

		module = types.ModuleType("crm.fcrm.doctype.crm_invitation.crm_invitation")
		module.CRMInvitation = CRMInvitation
		for name in ("crm", "crm.fcrm", "crm.fcrm.doctype", "crm.fcrm.doctype.crm_invitation"):
			sys.modules[name] = types.ModuleType(name)
		sys.modules["crm.fcrm.doctype.crm_invitation.crm_invitation"] = module
		self.override = importlib.import_module("morfo_branding.overrides.crm_invitation")

	def test_subject_and_args_use_product_name(self):
		self.override.MorfoCRMInvitation().invite_via_email()
		(mail,) = self.sent
		self.assertEqual(mail["subject"], "You have been invited to join Morfo ERP")
		self.assertEqual(mail["args"]["title"], "Morfo ERP")
		self.assertEqual(mail["template"], "crm_invitation")
		self.assertIn("/api/method/crm.api.accept_invitation?key=abc123", mail["args"]["invite_link"])
		self.assertEqual(mail["recipients"], "new.user@example.com")

	def test_records_when_the_email_was_sent(self):
		invitation = self.override.MorfoCRMInvitation()
		invitation.invite_via_email()
		self.assertEqual(invitation.saved_field, ("email_sent_at", "2026-11-27 10:00:00"))


if __name__ == "__main__":
	unittest.main()
