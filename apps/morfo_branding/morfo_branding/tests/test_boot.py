# SPDX-License-Identifier: AGPL-3.0-or-later
"""extend_bootinfo rebrands the app tiles without touching identifiers."""

import importlib
import pathlib
import sys
import types
import unittest

APP_ROOT = pathlib.Path(__file__).resolve().parents[2]


class TestExtendBootinfo(unittest.TestCase):
	def setUp(self):
		sys.modules.setdefault("frappe", types.ModuleType("frappe"))
		sys.path.insert(0, str(APP_ROOT))
		self.boot = importlib.import_module("morfo_branding.boot")
		self.brand = importlib.import_module("morfo_branding.brand")

	def tearDown(self):
		sys.path.remove(str(APP_ROOT))

	def make_bootinfo(self):
		return {
			"app_data": [
				{"app_name": "erpnext", "app_title": "ERPNext", "app_logo_url": "/assets/erpnext/images/erpnext-logo.svg"},
				{"app_name": "crm", "app_title": "CRM", "app_logo_url": "/assets/crm/images/logo.svg"},
				{"app_name": "other", "app_title": "Other", "app_logo_url": "/x.svg"},
				{"app_name": "frappe", "app_title": "Frappe Framework", "app_logo_url": "/assets/frappe/images/frappe-framework-logo.svg"},
			],
			"desktop_icons": [
				{"name": "ERPNext", "label": "ERPNext", "app": "erpnext", "icon_type": "App", "logo_url": "/a.svg"},
				{"name": "Selling", "label": "Selling", "app": "erpnext", "icon_type": "Link", "logo_url": None},
			],
		}

	def test_app_data_titles_and_logos(self):
		info = self.make_bootinfo()
		self.boot.extend_bootinfo(info)
		erp, crm, other, framework = info["app_data"]
		self.assertEqual(erp["app_title"], "Morfo ERP")
		self.assertEqual(crm["app_title"], "Pelanggan")
		self.assertEqual(erp["app_logo_url"], self.brand.APP_TILES["erpnext"]["logo"])
		self.assertEqual(other["app_title"], "Other", "apps without a tile entry are untouched")
		# Frappe's own modules (Build, Automation, ...) show the framework's logo in the sidebar.
		self.assertEqual(framework["app_title"], "Platform")
		self.assertEqual(framework["app_logo_url"], self.brand.SYMBOL_URL)

	def test_app_names_stay_unchanged(self):
		info = self.make_bootinfo()
		self.boot.extend_bootinfo(info)
		self.assertEqual([a["app_name"] for a in info["app_data"]], ["erpnext", "crm", "other", "frappe"])

	def test_desktop_icon_logo_changes_but_label_is_kept(self):
		# The desk uses label as a key for folders and saved layouts.
		info = self.make_bootinfo()
		self.boot.extend_bootinfo(info)
		app_icon, link_icon = info["desktop_icons"]
		self.assertEqual(app_icon["logo_url"], self.brand.APP_TILES["erpnext"]["logo"])
		self.assertEqual(app_icon["label"], "ERPNext")
		self.assertIsNone(link_icon["logo_url"], "only App icons are rebranded")

	def test_tiles_are_exposed_for_the_client_patch(self):
		# apps_data is filled after extend_bootinfo runs, so the browser patches it from this.
		info = self.make_bootinfo()
		self.boot.extend_bootinfo(info)
		self.assertEqual(info["morfo_app_tiles"], self.brand.APP_TILES)

	def test_link_rewrite_config_is_exposed(self):
		info = self.make_bootinfo()
		self.boot.extend_bootinfo(info)
		self.assertEqual(
			info["morfo_links"],
			{
				"help_url": self.brand.HELP_URL,
				"upstream_domains": self.brand.UPSTREAM_DOMAINS,
				"source_url": self.brand.OPEN_SOURCE_NOTICES_URL,
				"upstream_repos": self.brand.UPSTREAM_REPOS,
			},
		)

	def test_about_dialog_content(self):
		info = self.make_bootinfo()
		self.boot.extend_bootinfo(info)
		about = info["morfo_about"]
		self.assertEqual(about["name"], self.brand.PRODUCT_NAME)
		self.assertEqual(about["attribution"], self.brand.ATTRIBUTION)
		self.assertEqual(about["statement"], self.brand.OPEN_SOURCE_STATEMENT)
		self.assertEqual(about["notices_url"], self.brand.OPEN_SOURCE_NOTICES_URL)
		self.assertEqual(about["logo"], self.brand.LOGO_URL)

	def test_missing_keys_are_tolerated(self):
		info = {}
		self.boot.extend_bootinfo(info)
		self.assertIn("morfo_app_tiles", info)


if __name__ == "__main__":
	unittest.main()
