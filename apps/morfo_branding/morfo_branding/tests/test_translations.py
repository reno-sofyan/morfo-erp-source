# SPDX-License-Identifier: AGPL-3.0-or-later
"""Translation records that replace upstream brand names in the UI (no frappe needed)."""

import importlib
import pathlib
import sys
import types
import unittest

APP_ROOT = pathlib.Path(__file__).resolve().parents[2]


def import_fresh():
	sys.modules.setdefault("frappe", types.ModuleType("frappe"))
	if str(APP_ROOT) not in sys.path:
		sys.path.insert(0, str(APP_ROOT))
	return importlib.import_module("morfo_branding.translations")


class TestRebrandText(unittest.TestCase):
	def setUp(self):
		self.t = import_fresh()

	def test_longest_name_wins(self):
		self.assertEqual(self.t.rebrand_text("Connect ERPNext to Frappe CRM"), "Connect Morfo ERP to Morfo ERP")
		self.assertEqual(self.t.rebrand_text("Upgrade your Frappe Cloud plan"), "Upgrade your Morfo ERP plan")

	def test_standalone_frappe(self):
		self.assertEqual(self.t.rebrand_text("Login with Frappe"), "Login with Morfo ERP")

	def test_lowercase_identifiers_and_urls_are_left_alone(self):
		text = "See https://frappe.io/erpnext or frappe.call()"
		self.assertEqual(self.t.rebrand_text(text), text)

	def test_word_boundaries(self):
		self.assertEqual(self.t.rebrand_text("Frappeish ERPNextX"), "Frappeish ERPNextX")

	def test_idempotent(self):
		once = self.t.rebrand_text("Open Frappe CRM from ERPNext")
		self.assertEqual(self.t.rebrand_text(once), once)


class TestBuildTranslations(unittest.TestCase):
	def setUp(self):
		self.t = import_fresh()
		self.entries = [
			("Open Frappe CRM", "Buka Frappe CRM", ""),
			("Frappe", "Frape", ""),  # upstream Indonesian has a typo; fall back to the rebranded source
			("ERPNext Settings", "Pengaturan ERPNext", "DocType"),
			("Save", "Simpan", ""),  # no brand: not touched
			("Sent via {0}", "Dikirim lewat ERPNext", ""),  # brand only in the translation
		]

	def by_source(self, rows):
		return {(r["source_text"], r["context"]): r["translated_text"] for r in rows}

	def test_indonesian(self):
		rows = self.by_source(self.t.build_translations(self.entries, "id"))
		self.assertEqual(rows[("Open Frappe CRM", "")], "Buka Morfo ERP")
		self.assertEqual(rows[("Frappe", "")], "Morfo ERP")
		self.assertEqual(rows[("ERPNext Settings", "DocType")], "Pengaturan Morfo ERP")
		self.assertEqual(rows[("Sent via {0}", "")], "Dikirim lewat Morfo ERP")
		self.assertNotIn(("Save", ""), rows)

	def test_english_uses_the_source_text(self):
		rows = self.by_source(self.t.build_translations(self.entries, "en"))
		self.assertEqual(rows[("Open Frappe CRM", "")], "Open Morfo ERP")
		self.assertEqual(rows[("ERPNext Settings", "DocType")], "Morfo ERP Settings")
		self.assertNotIn(("Save", ""), rows)
		self.assertNotIn(("Sent via {0}", ""), rows, "English source has no brand")

	def test_untranslated_entry_falls_back_to_source(self):
		rows = self.by_source(self.t.build_translations([("Frappe CRM", "", "")], "id"))
		self.assertEqual(rows[("Frappe CRM", "")], "Morfo ERP")


class FakeDB:
	def __init__(self, rows):
		self.rows = rows

	def set_value(self, doctype, name, field, value):
		for row in self.rows:
			if row["name"] == name:
				row[field] = value


class TestSyncTranslations(unittest.TestCase):
	def setUp(self):
		self.t = import_fresh()
		self.rows = [
			{"name": "existing", "language": "id", "source_text": "Open Frappe CRM", "context": None, "translated_text": "old"}
		]
		frappe = types.SimpleNamespace()
		frappe.db = FakeDB(self.rows)
		frappe.get_all = lambda doctype, filters, fields: [
			r for r in self.rows if r["language"] == filters["language"]
		]

		def get_doc(values):
			doc = types.SimpleNamespace(**values)
			doc.insert = lambda ignore_permissions=False: self.rows.append({"name": f"new{len(self.rows)}", **values})
			return doc

		frappe.get_doc = get_doc
		self.t.frappe = frappe
		self.entries = {("crm", "id"): [("Open Frappe CRM", "Buka Frappe CRM", ""), ("Frappe CRM", "", "")]}

	def read(self, app, lang):
		return self.entries.get((app, lang), [])

	def test_updates_existing_and_inserts_new(self):
		self.t.sync_translations(["crm"], ["id"], read=self.read)
		texts = {r["source_text"]: r["translated_text"] for r in self.rows}
		self.assertEqual(texts["Open Frappe CRM"], "Buka Morfo ERP")
		self.assertEqual(texts["Frappe CRM"], "Morfo ERP")
		self.assertEqual(len(self.rows), 2)

	def test_second_run_changes_nothing(self):
		self.t.sync_translations(["crm"], ["id"], read=self.read)
		snapshot = [dict(r) for r in self.rows]
		self.t.sync_translations(["crm"], ["id"], read=self.read)
		self.assertEqual(self.rows, snapshot)


if __name__ == "__main__":
	unittest.main()
