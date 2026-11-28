# SPDX-License-Identifier: AGPL-3.0-or-later
"""apply_branding() writes Morfo identity into the site's settings.

Frappe is replaced by a stub that records writes, so this runs without a site.
"""

import importlib
import pathlib
import sys
import types
import unittest
from unittest import mock

APP_ROOT = pathlib.Path(__file__).resolve().parents[2]


class FakeDB:
	def __init__(self):
		self.singles = {}

		self.defaults = {}

	def set_single_value(self, doctype, fieldname, value):
		self.singles[(doctype, fieldname)] = value

	def set_default(self, key, value):
		self.defaults[key] = value


class TestApplyBranding(unittest.TestCase):
	def setUp(self):
		self.fake_frappe = types.ModuleType("frappe")
		self.fake_frappe.db = FakeDB()
		self.cache_cleared = False

		def clear_cache():
			self.cache_cleared = True

		self.fake_frappe.clear_cache = clear_cache
		self.installed_apps = ["frappe", "erpnext", "crm", "morfo_branding"]
		self.fake_frappe.get_installed_apps = lambda: self.installed_apps
		self.saved_modules = {k: sys.modules.get(k) for k in ("frappe", "morfo_branding", "morfo_branding.setup")}
		sys.modules["frappe"] = self.fake_frappe
		sys.path.insert(0, str(APP_ROOT))
		for name in ("morfo_branding.setup", "morfo_branding"):
			sys.modules.pop(name, None)
		self.setup = importlib.import_module("morfo_branding.setup")
		self.brand = importlib.import_module("morfo_branding.brand")
		self.synced = []
		# Restored after each test: the translations module is shared with test_translations.
		patcher = mock.patch.object(
			self.setup.translations, "sync_translations", lambda apps: self.synced.append(list(apps))
		)
		patcher.start()
		self.addCleanup(patcher.stop)

	def tearDown(self):
		sys.path.remove(str(APP_ROOT))
		for name, module in self.saved_modules.items():
			if module is None:
				sys.modules.pop(name, None)
			else:
				sys.modules[name] = module

	def test_writes_product_name_logo_and_favicon(self):
		self.setup.apply_branding()
		singles = self.fake_frappe.db.singles
		b = self.brand

		self.assertEqual(singles[("System Settings", "app_name")], b.PRODUCT_NAME)
		self.assertEqual(singles[("Website Settings", "app_name")], b.PRODUCT_NAME)
		self.assertEqual(singles[("Website Settings", "app_logo")], b.SYMBOL_URL)
		self.assertEqual(singles[("Website Settings", "favicon")], b.FAVICON_URL)
		self.assertEqual(singles[("Website Settings", "splash_image")], b.LOGO_URL)
		self.assertEqual(singles[("Navbar Settings", "app_logo")], b.SYMBOL_URL)

	def test_crm_brand_settings(self):
		self.setup.apply_branding()
		singles = self.fake_frappe.db.singles
		self.assertEqual(singles[("FCRM Settings", "brand_name")], self.brand.PRODUCT_NAME)
		self.assertEqual(singles[("FCRM Settings", "brand_logo")], self.brand.SYMBOL_URL)
		self.assertEqual(singles[("FCRM Settings", "favicon")], self.brand.FAVICON_URL)

	def test_crm_settings_skipped_when_crm_not_installed(self):
		# A tenant without CRM has no FCRM Settings doctype; writing to it would fail the migrate.
		self.installed_apps = ["frappe", "erpnext", "morfo_branding"]
		self.setup.apply_branding()
		self.assertFalse(any(d == "FCRM Settings" for d, _ in self.fake_frappe.db.singles))
		self.assertEqual(self.fake_frappe.db.singles[("System Settings", "app_name")], self.brand.PRODUCT_NAME)

	def test_translations_are_synced_for_installed_apps(self):
		self.setup.apply_branding()
		self.assertEqual(self.synced, [self.installed_apps])

	def test_app_name_default_is_synced(self):
		# System Settings.on_update copies fields into defaults; set_single_value skips on_update,
		# and boot (sysdefaults.app_name) and system emails read the default, not the field.
		self.setup.apply_branding()
		self.assertEqual(self.fake_frappe.db.defaults["app_name"], self.brand.PRODUCT_NAME)

	def test_website_footer_shows_morfo_attribution(self):
		# An empty footer_powered falls back to the upstream "Powered by ERPNext" template.
		self.setup.apply_branding()
		self.assertEqual(
			self.fake_frappe.db.singles[("Website Settings", "footer_powered")], self.brand.ATTRIBUTION
		)

	def test_clears_cache_so_new_branding_shows_immediately(self):
		self.setup.apply_branding()
		self.assertTrue(self.cache_cleared)

	def test_is_idempotent(self):
		self.setup.apply_branding()
		first = dict(self.fake_frappe.db.singles)
		self.setup.apply_branding()
		self.assertEqual(self.fake_frappe.db.singles, first)


if __name__ == "__main__":
	unittest.main()
