# SPDX-License-Identifier: AGPL-3.0-or-later
from morfo_branding import brand


def extend_bootinfo(bootinfo):
	"""Rebrand app tiles in the desk boot data.

	Only titles and logos change. Identifiers stay: the desk keys app_data by app_name and desktop icons by
	label (folders, saved layouts). apps_data is filled after this hook runs, so the tiles are also exposed
	for public/js/morfo_branding.js to patch in the browser.
	"""
	tiles = brand.APP_TILES
	for app in bootinfo.get("app_data") or []:
		tile = tiles.get(app.get("app_name"))
		if tile:
			app["app_title"] = tile["title"]
			app["app_logo_url"] = tile["logo"]
	for icon in bootinfo.get("desktop_icons") or []:
		tile = tiles.get(icon.get("app"))
		if tile and icon.get("icon_type") == "App":
			icon["logo_url"] = tile["logo"]
	bootinfo["morfo_app_tiles"] = tiles
	bootinfo["morfo_about"] = {
		"name": brand.PRODUCT_NAME,
		"attribution": brand.ATTRIBUTION,
		"statement": brand.OPEN_SOURCE_STATEMENT,
		"notices_url": brand.OPEN_SOURCE_NOTICES_URL,
		"logo": brand.LOGO_URL,
	}
	bootinfo["morfo_links"] = {
		"help_url": brand.HELP_URL,
		"upstream_domains": brand.UPSTREAM_DOMAINS,
		"source_url": brand.OPEN_SOURCE_NOTICES_URL,
		"upstream_repos": brand.UPSTREAM_REPOS,
	}
