# SPDX-License-Identifier: AGPL-3.0-or-later
"""Data for the Open Source Notices page (/open-source), read at runtime.

Components are the installed Frappe apps: version, git commit, license (detected from the app's own LICENSE
file), copyright and repository are read when the page is rendered, so the source offer always matches the
running code. Third-party packages come from legal/third_party.csv, written by scripts/license_audit.sh.
License texts are verbatim copies in legal/licenses/ (see SOURCE.txt) or the apps' own LICENSE files.
"""

from __future__ import annotations

import csv
import datetime
import pathlib
import re
import subprocess
from urllib.parse import urlsplit

import frappe

from morfo_branding import brand

LEGAL_DIR = pathlib.Path(__file__).resolve().parent / "legal"
LICENSES_DIR = LEGAL_DIR / "licenses"
APP_LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "license.txt", "license.md")
# Strict: the id comes from the URL (/open-source/licenses/<id>). No slashes, no leading dot, bounded length.
LICENSE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]{0,63}$")
APP_NAME = re.compile(r"^[a-z0-9_]{1,64}$")

ALIASES = {
	"MIT License": "MIT",
	"ISC License (ISCL)": "ISC",
	"Apache 2.0": "Apache-2.0",
	"Apache License 2.0": "Apache-2.0",
	"Apache License, Version 2.0": "Apache-2.0",
	"Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0",
	"Python Software Foundation License": "PSF-2.0",
	"The Unlicense (Unlicense)": "Unlicense",
	"GPL-3.0": "GPL-3.0-only",
	"GPL-3.0-or-later": "GPL-3.0-only",
	"GNU General Public License v3 (GPLv3)": "GPL-3.0-only",
	"GNU General Public License v3 or later (GPLv3+)": "GPL-3.0-only",
	"GPL-2.0": "GPL-2.0-only",
	"GPL-2.0-or-later": "GPL-2.0-only",
	"GNU General Public License v2 or later (GPLv2+)": "GPL-2.0-only",
	"AGPL-3.0": "AGPL-3.0-only",
	"AGPL-3.0-or-later": "AGPL-3.0-only",
	"GNU Affero General Public License v3": "AGPL-3.0-only",
	"LGPL-3.0": "LGPL-3.0-only",
	"LGPL-3.0-or-later": "LGPL-3.0-only",
	"GNU Lesser General Public License v3 (LGPLv3)": "LGPL-3.0-only",
	"GNU Lesser General Public License v3 or later (LGPLv3+)": "LGPL-3.0-only",
	"LGPL-2.1": "LGPL-2.1-only",
	"LGPL-2.1-or-later": "LGPL-2.1-only",
}


def available_license_ids() -> list[str]:
	return sorted(p.stem for p in LICENSES_DIR.glob("*.txt") if p.stem != "SOURCE")


def detect_license(text: str) -> str:
	# Only the top: license texts name other licenses further down (MPL-2.0 lists the AGPL among its
	# "Secondary Licenses"; GPL texts mention the LGPL at the end).
	head = " ".join(text[:600].split()).upper()
	if "GNU AFFERO GENERAL PUBLIC LICENSE" in head and "VERSION 3" in head:
		return "AGPL-3.0-only"
	if "GNU LESSER GENERAL PUBLIC LICENSE" in head:
		return "LGPL-3.0-only" if "VERSION 3" in head else "LGPL-2.1-only" if "VERSION 2.1" in head else ""
	if "GNU GENERAL PUBLIC LICENSE" in head:
		return "GPL-3.0-only" if "VERSION 3" in head else "GPL-2.0-only" if "VERSION 2" in head else ""
	if "MOZILLA PUBLIC LICENSE" in head and "VERSION 2.0" in head:
		return "MPL-2.0"
	if "APACHE LICENSE" in head and "VERSION 2.0" in head:
		return "Apache-2.0"
	if "PERMISSION IS HEREBY GRANTED, FREE OF CHARGE" in head:
		return "MIT"
	return ""


def copyright_line(text: str) -> str:
	"""The holder's copyright line; ignores template placeholders and the FSF's notice on the GPL texts."""
	for line in text.splitlines():
		line = line.strip()
		if re.search(r"copyright|©", line, re.IGNORECASE) and "<" not in line.replace("<developers", ""):
			if "Free Software Foundation" in line or "<year>" in line:
				continue
			return line
	return ""


def license_links(license_text: str) -> list[str]:
	available = set(available_license_ids())
	links = []
	for token in re.split(r"\s+OR\s+|\s+AND\s+|;|[()]", license_text or ""):
		token = token.strip().rstrip("*").strip()
		spdx = ALIASES.get(token, token)
		if spdx in available and spdx not in links:
			links.append(spdx)
	return links


def sanitize_url(url: str) -> str:
	"""Public https URL of a git remote, without credentials or .git; "" for anything else (local paths...)."""
	url = (url or "").strip()
	ssh = re.match(r"^git@([^:/]+):(.+)$", url)
	if ssh:
		url = f"https://{ssh.group(1)}/{ssh.group(2)}"
	parts = urlsplit(url)
	if parts.scheme not in ("http", "https") or not parts.hostname:
		return ""
	path = parts.path[:-4] if parts.path.endswith(".git") else parts.path
	return f"https://{parts.hostname}{path}"


def _git(root: pathlib.Path, *args: str) -> str:
	try:
		result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=5)
	except (OSError, subprocess.TimeoutExpired):
		return ""
	return result.stdout.strip() if result.returncode == 0 else ""


def _app_root(app: str) -> pathlib.Path:
	return pathlib.Path(frappe.get_app_path(app, "..")).resolve()


def _app_license_file(app: str) -> pathlib.Path | None:
	root = _app_root(app)
	for name in APP_LICENSE_FILES:
		if (root / name).is_file():
			return root / name
	return None


def _publisher(app: str) -> str:
	try:
		return (frappe.get_hooks("app_publisher", app_name=app) or [""])[0]
	except Exception:
		return ""


def _display_license(app: str, text: str) -> str:
	license_id = detect_license(text)
	if app in ("morfo_branding", "morfo_core") and license_id == "AGPL-3.0-only":
		try:
			declared = (frappe.get_hooks("app_license", app_name=app) or [""])[0]
			if declared == "AGPL-3.0-or-later":
				return declared
		except Exception:
			pass
	return license_id


def components() -> list[dict]:
	rows = []
	for app in frappe.get_installed_apps():
		root = _app_root(app)
		license_file = _app_license_file(app)
		text = license_file.read_text(encoding="utf-8", errors="replace") if license_file else ""
		try:
			version = str(frappe.get_attr(f"{app}.__version__"))
		except Exception:
			version = ""
		remote = _git(root, "remote", "get-url", "upstream") or _git(root, "remote", "get-url", "origin")
		publisher = _publisher(app)
		rows.append(
			{
				"app": app,
				"version": version,
				"commit": _git(root, "rev-parse", "HEAD"),
				"license": _display_license(app, text),
				"license_page": f"/open-source/licenses/app-{app}" if license_file else "",
				"copyright": (brand.copyright_notice(datetime.date.today().year) if app in ("morfo_branding", "morfo_core")
					else copyright_line(text) or (f"© {publisher}" if publisher else "")),
				"repo": sanitize_url(remote),
			}
		)
	return rows


def license_text(license_id: str) -> tuple[str, str] | None:
	"""(title, text) for /open-source/licenses/<license_id>, or None (404). Never reads outside its folders."""
	if not isinstance(license_id, str) or not LICENSE_ID.match(license_id):
		return None
	if license_id.startswith("app-"):
		app = license_id[4:]
		if not APP_NAME.match(app) or app not in frappe.get_installed_apps():
			return None
		path = _app_license_file(app)
		return (f"Lisensi {app}", path.read_text(encoding="utf-8", errors="replace")) if path else None
	path = (LICENSES_DIR / f"{license_id}.txt").resolve()
	if path.parent != LICENSES_DIR.resolve() or not path.is_file() or path.stem == "SOURCE":
		return None
	return (license_id, path.read_text(encoding="utf-8"))


def third_party() -> list[dict]:
	path = LEGAL_DIR / "third_party.csv"
	if not path.exists():
		return []
	with path.open(encoding="utf-8") as f:
		return [{**row, "links": license_links(row["license"])} for row in csv.DictReader(f)]


def page_context() -> dict:
	packages = third_party()
	return {
		"product_name": brand.PRODUCT_NAME,
		"statement": f"{brand.PRODUCT_NAME} dibangun menggunakan perangkat lunak open source.",
		"identity": brand.IDENTITY_STATEMENT,
		"non_affiliation": brand.NON_AFFILIATION,
		"components": components(),
		"python_packages": [p for p in packages if p["ecosystem"] == "python"],
		"js_packages": [p for p in packages if p["ecosystem"] == "js"],
		"license_ids": available_license_ids(),
		"source_repo_url": brand.SOURCE_REPO_URL,
		"source_offer_email": brand.SOURCE_OFFER_EMAIL,
	}
