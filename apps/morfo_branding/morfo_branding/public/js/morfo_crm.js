// SPDX-License-Identifier: AGPL-3.0-or-later
// Morfo ERP branding for the Frappe CRM single-page app at /crm (injected by crm_html.py).
// A few strings in CRM's own code are not translatable (About dialog, setup page), so visible text nodes and
// the document title are rewritten as Vue renders them, and the "Frappe Mail" email provider option (Frappe's
// own mail service) is hidden. CRM's code is not modified. The copyright line in CRM's About dialog is kept:
// it is a legal notice of an AGPL program (see scripts/branding_allowlist.txt).
(function (root) {
	const UPSTREAM = /Frappe CRM/g;
	const HIDDEN_OPTIONS = ["Frappe Mail"];

	function replaceText(text, productName) {
		return text.replace(UPSTREAM, productName);
	}

	function isHiddenOption(text) {
		return HIDDEN_OPTIONS.includes(String(text).trim());
	}

	root.MorfoCRM = { replaceText, isHiddenOption };

	const doc = root.document;
	if (!doc) return;
	const script = doc.currentScript;
	const productName = (script && script.dataset.productName) || "Morfo ERP";

	function patch(node) {
		const walker = doc.createTreeWalker(node, NodeFilter.SHOW_TEXT);
		for (let text = walker.nextNode(); text; text = walker.nextNode()) {
			const value = text.nodeValue;
			if (isHiddenOption(value) && text.parentElement) {
				const option =
					text.parentElement.closest("button,[role=option],[role=menuitem],li,label") || text.parentElement;
				option.style.display = "none";
			} else if (value.includes("Frappe CRM")) {
				text.nodeValue = replaceText(value, productName);
			}
		}
		if (doc.title.includes("Frappe CRM")) doc.title = replaceText(doc.title, productName);
	}

	function start() {
		patch(doc.body);
		new MutationObserver((mutations) => {
			for (const m of mutations) {
				if (m.type === "characterData" && m.target.parentNode) patch(m.target.parentNode);
				for (const node of m.addedNodes) {
					if (node.nodeType === Node.TEXT_NODE) patch(node.parentNode || doc.body);
					else if (node.nodeType === Node.ELEMENT_NODE) patch(node);
				}
			}
			if (doc.title.includes("Frappe CRM")) doc.title = replaceText(doc.title, productName);
		}).observe(doc.documentElement, { childList: true, subtree: true, characterData: true });
	}

	if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", start);
	else start();
})(window);
