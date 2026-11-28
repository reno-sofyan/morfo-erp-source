# SPDX-License-Identifier: AGPL-3.0-or-later
"""Replace upstream brand names in the UI through Translation records.

Runs on every migrate (from setup.apply_branding) and reads the .po files of the installed apps, so strings
that a new upstream release adds are rebranded too. Translation records override the apps' own translations
(frappe.translate.get_all_translations), for English as well.
"""

import re

import frappe

from morfo_branding import brand

LANGUAGES = ("id", "en")

_PATTERNS = [(re.compile(rf"\b{re.escape(old)}\b"), new) for old, new in brand.UPSTREAM_NAMES]


def rebrand_text(text: str) -> str:
	for pattern, new in _PATTERNS:
		text = pattern.sub(new, text)
	return text


def has_upstream_name(text: str) -> bool:
	return any(pattern.search(text or "") for pattern, _ in _PATTERNS)


def build_translations(entries, lang: str) -> list[dict]:
	"""entries: (msgid, msgstr, context) tuples from an app's catalog for `lang`."""
	rows = []
	for msgid, msgstr, context in entries:
		if lang == "en":
			if not has_upstream_name(msgid):
				continue
			translated = rebrand_text(msgid)
		else:
			if not (has_upstream_name(msgid) or has_upstream_name(msgstr)):
				continue
			base = msgstr or msgid
			translated = rebrand_text(base)
			if translated == base:
				# The translation names the brand in a form we do not recognise (upstream Indonesian
				# renders "Frappe" as "Frape"), so use the rebranded source text instead.
				translated = rebrand_text(msgid)
		rows.append({"source_text": msgid, "translated_text": translated, "context": context or ""})
	return rows


def read_po(app: str, lang: str):
	"""(msgid, msgstr, context) from an app's catalog; English source strings come from main.pot."""
	import os

	from babel.messages.pofile import read_po as babel_read_po

	path = frappe.get_app_path(app, "locale", "main.pot" if lang == "en" else f"{lang}.po")
	if not os.path.exists(path):
		return []
	with open(path, "rb") as f:
		catalog = babel_read_po(f)
	return [
		(m.id, m.string or "", m.context or "")
		for m in catalog
		if m.id and isinstance(m.id, str) and isinstance(m.string or "", str)
	]


def sync_translations(apps, languages=LANGUAGES, read=read_po):
	for lang in languages:
		existing = {
			(row["source_text"], row.get("context") or ""): row
			for row in frappe.get_all(
				"Translation",
				filters={"language": lang},
				fields=["name", "source_text", "context", "translated_text"],
			)
		}
		wanted = {}
		for app in apps:
			for row in build_translations(read(app, lang), lang):
				wanted[(row["source_text"], row["context"])] = row
		for key, row in wanted.items():
			current = existing.get(key)
			if current:
				if current["translated_text"] != row["translated_text"]:
					frappe.db.set_value("Translation", current["name"], "translated_text", row["translated_text"])
			else:
				frappe.get_doc({"doctype": "Translation", "language": lang, **row}).insert(ignore_permissions=True)
