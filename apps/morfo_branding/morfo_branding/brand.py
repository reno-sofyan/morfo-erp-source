# SPDX-License-Identifier: AGPL-3.0-or-later
"""Single source of truth for Morfo ERP identity.

Every user-visible name, attribution, copyright string and brand asset URL must come from here.
"""

PRODUCT_NAME = "Morfo ERP"
ERP_PRODUCT_NAME = PRODUCT_NAME
DEVELOPER = "Morfo Biner"  # IT division of Morfo Corp, not a separate legal entity
PARENT_COMPANY = "Morfo Corp"
COPYRIGHT_HOLDER = PARENT_COMPANY
TRADEMARK_OWNER = PARENT_COMPANY

ATTRIBUTION = f"{PRODUCT_NAME}, dikembangkan oleh {DEVELOPER}, bagian dari {PARENT_COMPANY}"
OPEN_SOURCE_STATEMENT = "Dibangun di atas teknologi open source."

# Copied from brand/morfo-biner-v3 (brand pack v3.0).
_ASSETS = "/assets/morfo_branding/images"
LOGO_URL = f"{_ASSETS}/morfo-erp-logo.svg"  # wide "m ERP" logo: splash screen
SYMBOL_URL = f"{_ASSETS}/morfo-erp-symbol.svg"  # small "m" symbol: 28px sidebar slot, login page
FAVICON_URL = f"{_ASSETS}/favicon.svg"
APPLE_TOUCH_ICON_URL = f"{_ASSETS}/favicon-180.png"
PWA_ICON_URL = f"{_ASSETS}/favicon-512.png"
EMAIL_LOGO_URL = f"{_ASSETS}/morfo-erp-logo-email.png"  # PNG: most email clients do not render SVG

# Upstream names in user-visible text, replaced through Translation records (translations.py).
# Longest first; matched case-sensitively on word boundaries, so identifiers and URLs such as
# frappe.call or frappe.io are left alone (links are handled separately).
UPSTREAM_NAMES = [
	("Frappe Framework", PRODUCT_NAME),
	("Frappe Helpdesk", "Helpdesk"),
	("Frappe Cloud", PRODUCT_NAME),
	("Frappe CRM", PRODUCT_NAME),
	("Frappe HR", "HR"),
	("ERPNext", ERP_PRODUCT_NAME),
	("Frappe", PRODUCT_NAME),
]

# Open Source Notices page (Prompt 6); the desk About dialog and CRM's source links point here.
OPEN_SOURCE_NOTICES_URL = "/open-source"
IDENTITY_STATEMENT = (
	f"{PRODUCT_NAME} dikembangkan oleh {DEVELOPER}, bagian dari {PARENT_COMPANY}. "
	f"Morfo adalah merek dagang {TRADEMARK_OWNER}."
)
NON_AFFILIATION = (
	f"{PRODUCT_NAME} bukan produk resmi dan tidak berafiliasi dengan maupun didukung oleh Frappe Technologies. "
	"Frappe, ERPNext, dan Frappe CRM adalah merek dagang milik Frappe Technologies Pvt. Ltd."
)
# Public source repository chosen 2026-11-28 (Prompt 8); it must exist and be public before release.
SOURCE_REPO_URL = "https://github.com/reno-sofyan/morfo-erp-source"
# PLACEHOLDER until the owner confirms the mailbox for written source offers.
SOURCE_OFFER_EMAIL = "opensource@morfo.id"

# Placeholder until the Morfo help centre exists; change it here only.
HELP_URL = "https://help.morfo.id"

# Upstream source repositories. Links to them (outside the Open Source Notices page) go to that page, which
# offers the source of the running, modified version (AGPLv3 section 13); issue tracker links go to HELP_URL.
UPSTREAM_REPOS = ["https://github.com/frappe/"]

# Links to these hosts (and their subdomains) are sent to HELP_URL by public/js/morfo_links.js.
UPSTREAM_DOMAINS = [
	"frappe.io",
	"erpnext.com",
	"frappeframework.com",
	"frappe.school",
	"frappecloud.com",
]

# App tiles (desk app switcher, dock, desktop). Frappe shows app logos in square slots, and the brand
# pack has no square ERP/CRM product icons yet (only wide "m ERP" / "m CRM" logos, which would be
# squashed), so the tiles use the small "m" symbol and distinct functional titles.
APP_TILES = {
	# Frappe's own modules (Build, Automation, Integrations, ...) belong to the "frappe" app.
	"frappe": {"title": "Platform", "logo": SYMBOL_URL},
	"erpnext": {"title": ERP_PRODUCT_NAME, "logo": SYMBOL_URL},
	"crm": {"title": "Pelanggan", "logo": SYMBOL_URL},
}


def copyright_notice(year: int) -> str:
	return f"© {year} {COPYRIGHT_HOLDER}"
