# SPDX-License-Identifier: AGPL-3.0-or-later
"""Open Source Notices: component data read at runtime, license texts, and input safety."""

import importlib
import pathlib
import subprocess
import sys
import tempfile
import types
import unittest

APP_ROOT = pathlib.Path(__file__).resolve().parents[2]
LICENSES = APP_ROOT / "morfo_branding" / "legal" / "licenses"


class OpenSourceCase(unittest.TestCase):
	def setUp(self):
		self.saved = dict(sys.modules)
		frappe = types.ModuleType("frappe")
		self.apps = {}
		frappe.get_installed_apps = lambda: list(self.apps)
		frappe.get_app_path = lambda app, *parts: str(pathlib.Path(self.apps[app], *parts))
		frappe.get_attr = lambda path: self.versions[path]
		self.versions = {}
		sys.modules["frappe"] = frappe
		sys.path.insert(0, str(APP_ROOT))
		for name in list(sys.modules):
			if name.startswith("morfo_branding"):
				del sys.modules[name]
		self.os = importlib.import_module("morfo_branding.open_source")
		self.brand = importlib.import_module("morfo_branding.brand")

	def tearDown(self):
		sys.path.remove(str(APP_ROOT))
		sys.modules.clear()
		sys.modules.update(self.saved)

	def make_app(self, name, license_file, text, version="1.2.3", git=True):
		repo = pathlib.Path(tempfile.mkdtemp())
		package = repo / name
		package.mkdir()
		(repo / license_file).write_text(text)
		if git:
			for cmd in (
				["git", "init", "-q"],
				["git", "remote", "add", "upstream", f"https://user:s3cret@github.com/example/{name}.git"],
				["git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "--allow-empty", "-m", "x"],
			):
				subprocess.run(cmd, cwd=repo, check=True)
		self.apps[name] = package
		self.versions[f"{name}.__version__"] = version
		return repo


class TestLicenseDetection(OpenSourceCase):
	def test_detects_the_bundled_texts(self):
		for spdx in ("MIT", "AGPL-3.0-only", "GPL-3.0-only", "LGPL-3.0-only", "Apache-2.0", "MPL-2.0"):
			self.assertEqual(self.os.detect_license((LICENSES / f"{spdx}.txt").read_text()), spdx)

	def test_unknown_text(self):
		self.assertEqual(self.os.detect_license("All rights reserved."), "")

	def test_copyright_line(self):
		text = "MIT License\n\nCopyright (c) 2016-2026 Frappe Technologies Pvt. Ltd. <developers@frappe.io>\n\nPermission"
		self.assertEqual(self.os.copyright_line(text), "Copyright (c) 2016-2026 Frappe Technologies Pvt. Ltd. <developers@frappe.io>")
		self.assertEqual(self.os.copyright_line("MIT License\nCopyright (c) <year> <copyright holders>"), "")

	def test_license_links_only_for_texts_we_have(self):
		self.assertEqual(self.os.license_links("MIT"), ["MIT"])
		self.assertEqual(self.os.license_links("MIT License"), ["MIT"])
		self.assertEqual(self.os.license_links("MIT OR Apache-2.0"), ["MIT", "Apache-2.0"])
		self.assertEqual(self.os.license_links("(MPL-2.0 AND MIT)"), ["MPL-2.0", "MIT"])
		self.assertEqual(self.os.license_links("BSD License"), [], "ambiguous: no specific BSD variant")
		self.assertEqual(self.os.license_links(""), [])


class TestLicenseText(OpenSourceCase):
	def test_bundled_text(self):
		title, text = self.os.license_text("MIT")
		self.assertEqual(title, "MIT")
		self.assertIn("Permission is hereby granted", text)

	def test_an_installed_apps_own_license_file(self):
		self.make_app("crm", "LICENSE", "GNU AFFERO GENERAL PUBLIC LICENSE\nVersion 3\n")
		title, text = self.os.license_text("app-crm")
		self.assertIn("crm", title)
		self.assertIn("AFFERO", text)

	def test_path_traversal_and_junk_are_rejected(self):
		self.make_app("crm", "LICENSE", "x")
		for bad in ("../hooks", "..%2Fhooks", "MIT/../../hooks", "app-../../etc/passwd", "app-notinstalled", "", "a" * 100, "MIT.txt"):
			self.assertIsNone(self.os.license_text(bad), bad)


class TestComponents(OpenSourceCase):
	def test_component_read_at_runtime(self):
		repo = self.make_app("crm", "LICENSE", "GNU AFFERO GENERAL PUBLIC LICENSE\nVersion 3, 19 November 2007\n\nCopyright (C) 2007 Free Software Foundation, Inc.\n", version="16.5.0")
		(component,) = self.os.components()
		head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
		self.assertEqual(component["app"], "crm")
		self.assertEqual(component["version"], "16.5.0")
		self.assertEqual(component["commit"], head)
		self.assertEqual(component["license"], "AGPL-3.0-only")
		self.assertEqual(component["license_page"], "/open-source/licenses/app-crm")

	def test_remote_url_credentials_are_never_shown(self):
		self.make_app("crm", "LICENSE", "x")
		(component,) = self.os.components()
		self.assertEqual(component["repo"], "https://github.com/example/crm")
		self.assertNotIn("s3cret", str(component))

	def test_missing_git_and_license_do_not_break_the_page(self):
		self.make_app("bare", "README", "no license here", git=False)
		(component,) = self.os.components()
		self.assertEqual(component["commit"], "")
		self.assertEqual(component["license"], "")
		self.assertEqual(component["license_page"], "")

	def test_sanitize_url(self):
		s = self.os.sanitize_url
		self.assertEqual(s("https://tok:x@github.com/a/b.git"), "https://github.com/a/b")
		self.assertEqual(s("git@github.com:frappe/crm.git"), "https://github.com/frappe/crm")
		self.assertEqual(s("/home/frappe/morfo-apps/morfo_branding"), "")
		self.assertEqual(s("file:///etc"), "")


class TestPageContext(OpenSourceCase):
	def test_identity_offer_and_non_affiliation(self):
		self.make_app("frappe", "LICENSE", (LICENSES / "MIT.txt").read_text())
		ctx = self.os.page_context()
		b = self.brand
		self.assertIn(b.PRODUCT_NAME, ctx["identity"])
		self.assertIn("Morfo Biner", ctx["identity"])
		self.assertIn("Morfo Corp", ctx["identity"])
		self.assertNotIn("dioperasikan oleh Morfo Biner", ctx["identity"], "Morfo Biner is a division (AGENTS.md)")
		self.assertIn("Frappe Technologies", ctx["non_affiliation"])
		self.assertEqual(ctx["source_repo_url"], b.SOURCE_REPO_URL)
		self.assertEqual(ctx["source_offer_email"], b.SOURCE_OFFER_EMAIL)
		self.assertEqual([c["app"] for c in ctx["components"]], ["frappe"])
		self.assertIn("MIT", ctx["license_ids"])

	def test_third_party_list_is_bundled(self):
		rows = self.os.third_party()
		self.assertTrue(rows, "run scripts/license_audit.sh to generate legal/third_party.csv")
		self.assertEqual(set(rows[0]), {"ecosystem", "package", "version", "license", "url", "links"})
		self.assertTrue({r["ecosystem"] for r in rows} <= {"python", "js"})


if __name__ == "__main__":
	unittest.main()


class TestNoticeTemplates(unittest.TestCase):
	def test_dynamic_text_is_escaped(self):
		from jinja2 import DictLoader, Environment
		pages = APP_ROOT / "morfo_branding" / "www" / "open-source"
		env = Environment(loader=DictLoader({"templates/web.html": "{% block page_content %}{% endblock %}",
			"index": (pages / "index.html").read_text(), "license": (pages / "license.html").read_text()}), autoescape=False)
		malicious = "<script>alert(1)</script>"
		license_html = env.get_template("license").render(title=malicious, license_text=malicious)
		self.assertNotIn(malicious, license_html)
		self.assertIn("&lt;script&gt;", license_html)
		index_html = env.get_template("index").render(statement=malicious, identity=malicious, non_affiliation=malicious,
			components=[dict(app=malicious, version=malicious, commit=malicious, license=malicious, license_page="", copyright=malicious, repo="")],
			python_packages=[], js_packages=[], license_ids=[], source_repo_url="https://example.invalid", source_offer_email="a@example.invalid")
		self.assertNotIn(malicious, index_html)
		self.assertIn("&lt;script&gt;", index_html)


class TestOwnAppLicensing(OpenSourceCase):
	def test_own_app_uses_declared_or_later_and_morfo_corp_copyright(self):
		text = (LICENSES / "AGPL-3.0-only.txt").read_text()
		self.make_app("morfo_core", "LICENSE", text, git=False)
		self.os.frappe.get_hooks = lambda name, app_name=None: ["AGPL-3.0-or-later"] if name == "app_license" else ["Morfo Biner"]
		component = self.os.components()[0]
		self.assertEqual(component["license"], "AGPL-3.0-or-later")
		self.assertEqual(component["copyright"], self.brand.copyright_notice(self.os.datetime.date.today().year))

	def test_never_override_third_party_license_from_hook(self):
		text = (LICENSES / "AGPL-3.0-only.txt").read_text()
		self.os.frappe.get_hooks = lambda *args, **kwargs: ["AGPL-3.0-or-later"]
		self.assertEqual(self.os._display_license("crm", text), "AGPL-3.0-only")
