# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rebrand the HTML that Frappe CRM renders at /crm, without copying CRM's template.

crm/www/crm.html is a Vite build output with hashed asset names that change on every CRM release,
so a copy would break on upgrade. Instead the rendered page is post-processed. Pure function, no frappe.
"""

import html as html_lib
import json
import re

from morfo_branding import brand

MANIFEST_URL = "/assets/morfo_branding/crm.webmanifest"
TEXT_PATCH_URL = "/assets/morfo_branding/js/morfo_crm.js"
LINKS_URL = "/assets/morfo_branding/js/morfo_links.js"


def script_tag() -> str:
	name = html_lib.escape(brand.PRODUCT_NAME, quote=True)
	return f'<script src="{TEXT_PATCH_URL}" data-product-name="{name}"></script>'


def links_script_tag() -> str:
	help_url = html_lib.escape(brand.HELP_URL, quote=True)
	domains = html_lib.escape(json.dumps(brand.UPSTREAM_DOMAINS), quote=True)
	repos = html_lib.escape(json.dumps(brand.UPSTREAM_REPOS), quote=True)
	source_url = html_lib.escape(brand.OPEN_SOURCE_NOTICES_URL, quote=True)
	return (
		f'<script src="{LINKS_URL}" data-help-url="{help_url}" data-upstream-domains="{domains}" '
		f'data-source-url="{source_url}" data-upstream-repos="{repos}"></script>'
	)


def rebrand_crm_html(page: str) -> str:
	name = html_lib.escape(brand.PRODUCT_NAME)
	page = re.sub(r"<title>.*?</title>", f"<title>{name}</title>", page, count=1, flags=re.S)
	page = re.sub(
		r'(<meta\s+name="apple-mobile-web-app-title"\s+content=")[^"]*(")', rf"\g<1>{name}\g<2>", page
	)
	page = re.sub(r'<link\s+rel="icon"[^>]*>', f'<link rel="icon" href="{brand.FAVICON_URL}">', page, flags=re.S)
	page = re.sub(
		r'<link\s+rel="apple-touch-icon"[^>]*>',
		f'<link rel="apple-touch-icon" href="{brand.APPLE_TOUCH_ICON_URL}">',
		page,
		flags=re.S,
	)
	# Upstream iOS splash screens show the Frappe CRM logo; without them iOS uses a plain background.
	page = re.sub(r'\s*<link\s+rel="apple-touch-startup-image"[^>]*>', "", page, flags=re.S)
	page = re.sub(r'<link\s+rel="manifest"\s+href="[^"]*">', f'<link rel="manifest" href="{MANIFEST_URL}">', page)
	for tag in (script_tag(), links_script_tag()):
		if tag not in page:
			page = page.replace("</body>", f"{tag}\n</body>", 1)
	return page
