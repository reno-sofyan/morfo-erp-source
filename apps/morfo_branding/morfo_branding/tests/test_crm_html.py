# SPDX-License-Identifier: AGPL-3.0-or-later
"""rebrand_crm_html() post-processes the page Frappe CRM renders at /crm.

The CRM page is a Vite build with hashed asset names, so it is rebranded after rendering
instead of copied. See crm_page.py.
"""

import importlib.util
import json
import pathlib
import sys
import unittest

APP_DIR = pathlib.Path(__file__).resolve().parents[1]
# crm_html imports the morfo_branding package (but not frappe).
if str(APP_DIR.parent) not in sys.path:
	sys.path.insert(0, str(APP_DIR.parent))


def load(name):
	spec = importlib.util.spec_from_file_location(name, APP_DIR / f"{name}.py")
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


SAMPLE = """<!doctype html>
<html class="h-full" lang="en">
  <head>
    <title>Frappe CRM</title>
    <meta name="apple-mobile-web-app-title" content="Frappe CRM" />
    <link
      rel="icon"
      type="image/png"
      sizes="196x196"
      href="/assets/crm/manifest/apple-icon-180.png"
    />
    <link
      rel="apple-touch-icon"
      href="/assets/crm/manifest/apple-icon-180.png"
    />
    <link
      rel="apple-touch-startup-image"
      href="/assets/crm/manifest/apple-splash-2048-2732.jpg"
      media="(device-width: 1024px)"
    />
    <script type="module" crossorigin src="/assets/crm/frontend/assets/index-CWz6k2IP.js"></script>
  <link rel="manifest" href="/assets/crm/frontend/manifest.webmanifest"><script id="vite-plugin-pwa:register-sw" src="/assets/crm/frontend/registerSW.js"></script></head>
  <body class="sm:overscroll-y-none no-scrollbar">
    <div id="app" class="h-full"></div>
  </body>
</html>"""


class TestRebrandCrmHtml(unittest.TestCase):
	def setUp(self):
		self.brand = load("brand")
		self.crm_html = load("crm_html")
		self.html = self.crm_html.rebrand_crm_html(SAMPLE)

	def test_title_and_app_title(self):
		self.assertIn("<title>Morfo ERP</title>", self.html)
		self.assertIn('content="Morfo ERP"', self.html)
		self.assertNotIn("Frappe CRM", self.html)

	def test_icons_point_to_morfo_assets(self):
		self.assertIn(f'<link rel="icon" href="{self.brand.FAVICON_URL}"', self.html)
		self.assertIn(f'<link rel="apple-touch-icon" href="{self.brand.APPLE_TOUCH_ICON_URL}"', self.html)
		self.assertNotIn("/assets/crm/manifest/", self.html)

	def test_upstream_splash_screens_are_removed(self):
		self.assertNotIn("apple-touch-startup-image", self.html)

	def test_manifest_is_replaced(self):
		self.assertIn(f'<link rel="manifest" href="{self.crm_html.MANIFEST_URL}">', self.html)

	def test_app_bundle_is_kept_whatever_its_hash(self):
		self.assertIn("/assets/crm/frontend/assets/index-CWz6k2IP.js", self.html)

	def test_text_patch_script_is_injected_once_before_body_end(self):
		tag = self.crm_html.script_tag()
		self.assertEqual(self.html.count(tag), 1)
		self.assertLess(self.html.index(tag), self.html.index("</body>"))
		self.assertIn('data-product-name="Morfo ERP"', tag)

	def test_link_rewriter_is_injected_with_config(self):
		tag = self.crm_html.links_script_tag()
		self.assertEqual(self.html.count(tag), 1)
		self.assertIn(f'data-help-url="{self.brand.HELP_URL}"', tag)
		self.assertIn("data-upstream-domains=", tag)
		self.assertIn("frappe.io", tag)
		self.assertIn(f'data-source-url="{self.brand.OPEN_SOURCE_NOTICES_URL}"', tag)
		self.assertIn("data-upstream-repos=", tag)

	def test_is_idempotent(self):
		self.assertEqual(self.crm_html.rebrand_crm_html(self.html), self.html)


class TestCrmManifest(unittest.TestCase):
	def test_manifest_is_branded_and_icons_exist(self):
		brand = load("brand")
		manifest = json.loads((APP_DIR / "public" / "crm.webmanifest").read_text())
		self.assertEqual(manifest["name"], brand.PRODUCT_NAME)
		self.assertEqual(manifest["short_name"], brand.PRODUCT_NAME)
		self.assertEqual(manifest["start_url"], "/crm")
		for icon in manifest["icons"]:
			path = APP_DIR / "public" / icon["src"].removeprefix("/assets/morfo_branding/")
			self.assertTrue(path.is_file(), icon["src"])
		self.assertNotIn("Frappe", json.dumps(manifest))


if __name__ == "__main__":
	unittest.main()
