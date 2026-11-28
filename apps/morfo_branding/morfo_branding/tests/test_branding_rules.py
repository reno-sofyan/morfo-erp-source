# SPDX-License-Identifier: AGPL-3.0-or-later
"""Branding rules from AGENTS.md, checked without a running Frappe site."""

import importlib.util
import pathlib
import unittest

APP_DIR = pathlib.Path(__file__).resolve().parents[1]
FORBIDDEN_VISIBLE_NAMES = ("Frappe", "ERPNext", "Frappe CRM")
RETIRED_NAMES = ("Morfo Tech",)


def load_module(name: str):
	spec = importlib.util.spec_from_file_location(name, APP_DIR / f"{name}.py")
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


class TestBrandIdentity(unittest.TestCase):
	def setUp(self):
		self.brand = load_module("brand")

	def test_product_and_entities(self):
		self.assertEqual(self.brand.PRODUCT_NAME, "Morfo ERP")
		self.assertEqual(self.brand.DEVELOPER, "Morfo Biner")
		self.assertEqual(self.brand.PARENT_COMPANY, "Morfo Corp")

	def test_attribution_text(self):
		self.assertEqual(
			self.brand.ATTRIBUTION,
			"Morfo ERP, dikembangkan oleh Morfo Biner, bagian dari Morfo Corp",
		)

	def test_copyright_notice(self):
		# Morfo Biner is a division, so Morfo Corp holds the copyright.
		self.assertEqual(self.brand.copyright_notice(2026), "© 2026 Morfo Corp")


class TestBrandAssets(unittest.TestCase):
	def setUp(self):
		self.brand = load_module("brand")

	def asset_path(self, url: str) -> pathlib.Path:
		prefix = "/assets/morfo_branding/"
		self.assertTrue(url.startswith(prefix), url)
		return APP_DIR / "public" / url[len(prefix) :]

	def test_every_asset_url_points_to_a_file(self):
		for url in (self.brand.LOGO_URL, self.brand.SYMBOL_URL, self.brand.FAVICON_URL):
			self.assertTrue(self.asset_path(url).is_file(), f"missing asset for {url}")

	def test_product_logo_is_labelled_with_product_name(self):
		svg = self.asset_path(self.brand.LOGO_URL).read_text(encoding="utf-8")
		self.assertIn(f'aria-label="{self.brand.PRODUCT_NAME}"', svg)
		self.assertIn(f"<title>{self.brand.PRODUCT_NAME}</title>", svg)

	def test_product_logos_use_erp_brand_assets(self):
		root = APP_DIR.parents[2]
		logo = self.asset_path(self.brand.LOGO_URL).read_text(encoding="utf-8")
		original = (root / "brand/morfo-biner-v3/02-Logo-Produk/SVG/morfo-biner-erp-color.svg").read_text(encoding="utf-8")
		self.assertEqual(logo, original.replace("Morfo Biner ERP", self.brand.PRODUCT_NAME))
		self.assertEqual(self.asset_path(self.brand.EMAIL_LOGO_URL).read_bytes(),
			(root / "brand/morfo-biner-v3/02-Logo-Produk/PNG/morfo-biner-erp-color-1600px.png").read_bytes())

	def test_app_tiles_have_distinct_functional_names(self):
		titles = [tile["title"] for tile in self.brand.APP_TILES.values()]
		self.assertEqual(titles, ["Platform", "Morfo ERP", "Pelanggan"])
		self.assertEqual(len(titles), len(set(titles)))


class TestHooksMetadata(unittest.TestCase):
	def setUp(self):
		self.hooks = load_module("hooks")

	def test_app_identity(self):
		self.assertEqual(self.hooks.app_name, "morfo_branding")
		self.assertEqual(self.hooks.app_publisher, "Morfo Biner")

	def test_branding_runs_on_install_and_migrate(self):
		self.assertEqual(self.hooks.after_install, "morfo_branding.setup.apply_branding")
		self.assertEqual(self.hooks.after_migrate, "morfo_branding.setup.apply_branding")

	def test_website_pages_use_morfo_favicon_and_splash(self):
		brand = load_module("brand")
		self.assertEqual(self.hooks.website_context["favicon"], brand.FAVICON_URL)
		self.assertEqual(self.hooks.website_context["splash_image"], brand.LOGO_URL)

	def test_desk_loads_link_rewriter(self):
		self.assertIn("/assets/morfo_branding/js/morfo_links.js", self.hooks.app_include_js)

	def test_visible_metadata_has_no_upstream_brand(self):
		for field in ("app_title", "app_description", "app_publisher"):
			value = getattr(self.hooks, field)
			for name in FORBIDDEN_VISIBLE_NAMES:
				self.assertNotIn(name, value, f"{field} must not mention {name!r}")


class TestNoRetiredNames(unittest.TestCase):
	def test_app_tree_never_mentions_retired_names(self):
		this_file = pathlib.Path(__file__).resolve()
		for path in APP_DIR.parent.rglob("*"):
			if not path.is_file() or path == this_file or "__pycache__" in path.parts:
				continue
			text = path.read_text(encoding="utf-8", errors="ignore")
			for name in RETIRED_NAMES:
				self.assertNotIn(name, text, f"{path} mentions retired name {name!r}")


if __name__ == "__main__":
	unittest.main()
