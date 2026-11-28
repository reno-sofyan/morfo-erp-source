// SPDX-License-Identifier: AGPL-3.0-or-later
// Morfo ERP branding for the desk. Data comes from frappe.boot (see boot.py), filled from brand.py.
(function () {
	const boot = window.frappe && frappe.boot;
	if (!boot) return;

	// Frappe fills apps_data after the extend_bootinfo hook, so its app titles and logos are patched here.
	const tiles = boot.morfo_app_tiles || {};
	for (const app of (boot.apps_data && boot.apps_data.apps) || []) {
		const tile = tiles[app.name];
		if (tile) {
			app.title = tile.title;
			app.logo = tile.logo;
		}
	}

	// Replace the About dialog (Frappe wordmark, upstream links and versions) with Morfo's. The open source
	// components, their licenses and versions are listed on the Open Source Notices page it links to.
	const about = boot.morfo_about;
	if (!about || !frappe.ui || !frappe.ui.misc) return;

	const escape = (value) =>
		String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

	frappe.ui.misc.about = function () {
		const html = `
			<div class="morfo-about" style="display:flex;flex-direction:column;gap:12px;padding:4px 0">
				<img src="${escape(about.logo)}" alt="${escape(about.name)}" style="height:40px;width:auto;align-self:flex-start">
				<p style="margin:0">${escape(about.attribution)}</p>
				<p class="text-muted" style="margin:0">${escape(about.statement)}</p>
				<p style="margin:0"><a href="${escape(about.notices_url)}" target="_blank" rel="noopener">${escape(
					__("Open Source Notices")
				)}</a></p>
			</div>`;
		new frappe.ui.Dialog({
			title: __("About {0}", [about.name]),
			fields: [{ fieldtype: "HTML", fieldname: "morfo_about", options: html }],
		}).show();
	};
})();
