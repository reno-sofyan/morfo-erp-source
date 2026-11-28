// SPDX-License-Identifier: AGPL-3.0-or-later
// Morfo ERP: send links to upstream documentation and websites (about 700 of them across
// Frappe, ERPNext and CRM) to the Morfo help centre instead. Loaded in the desk (app_include_js)
// and on /crm (crm_html.py). Config comes from this script's data attributes on /crm, or from
// frappe.boot.morfo_links (boot.py) in the desk; both are filled from brand.py.
(function (root) {
	function hostOf(url) {
		try {
			const parsed = new URL(url, "https://morfo.invalid");
			if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return "";
			return parsed.hostname.toLowerCase();
		} catch (e) {
			return "";
		}
	}

	function isUpstream(url, domains) {
		const host = url ? hostOf(url) : "";
		if (!host || host === "morfo.invalid") return false;
		return domains.some((domain) => host === domain || host.endsWith("." + domain));
	}

	function upstreamRepo(url, repos) {
		const lower = String(url || "").toLowerCase();
		return (repos || []).find((prefix) => lower.startsWith(prefix.toLowerCase()));
	}

	function rewrite(url, domains, helpUrl, repos, sourceUrl) {
		if (isUpstream(url, domains)) return helpUrl;
		if (sourceUrl && upstreamRepo(url, repos)) {
			return /\/issues(\/|$|\?)/.test(new URL(url).pathname + "/") ? helpUrl : sourceUrl;
		}
		return url;
	}

	function onClick(event, domains, helpUrl, repos, sourceUrl) {
		const target = event.target;
		const anchor = target && target.closest ? target.closest("a[href]") : null;
		if (anchor) {
			const href = rewrite(anchor.href, domains, helpUrl, repos, sourceUrl);
			if (href !== anchor.href) anchor.href = href;
		}
	}

	// Rewrite hrefs as soon as anchors exist, so the status bar and copied links show the Morfo URL.
	function rewriteAnchors(root, domains, helpUrl, repos, sourceUrl) {
		const anchors = [];
		if (root.matches && root.matches("a[href]")) anchors.push(root);
		if (root.querySelectorAll) anchors.push(...root.querySelectorAll("a[href]"));
		for (const anchor of anchors) {
			const href = rewrite(anchor.href, domains, helpUrl, repos, sourceUrl);
			if (href !== anchor.href) anchor.href = href;
		}
	}

	function patchWindowOpen(win, domains, helpUrl, repos, sourceUrl) {
		const original = win.open;
		win.open = function (url, ...rest) {
			return original.call(win, rewrite(url, domains, helpUrl, repos, sourceUrl), ...rest);
		};
	}

	function config() {
		const script = root.document && root.document.currentScript;
		if (script && script.dataset && script.dataset.helpUrl) {
			return {
				help_url: script.dataset.helpUrl,
				upstream_domains: JSON.parse(script.dataset.upstreamDomains || "[]"),
				source_url: script.dataset.sourceUrl || "",
				upstream_repos: JSON.parse(script.dataset.upstreamRepos || "[]"),
			};
		}
		return (root.frappe && root.frappe.boot && root.frappe.boot.morfo_links) || null;
	}

	root.MorfoLinks = { isUpstream, rewrite, onClick, rewriteAnchors, patchWindowOpen };

	const cfg = config();
	if (cfg && root.document) {
		const args = [cfg.upstream_domains, cfg.help_url, cfg.upstream_repos || [], cfg.source_url || ""];
		const handler = (event) => onClick(event, ...args);
		// Capture phase, so the href is rewritten before any other handler or the navigation.
		root.document.addEventListener("click", handler, true);
		root.document.addEventListener("auxclick", handler, true);
		patchWindowOpen(root, ...args);

		const rewriteAll = (node) => rewriteAnchors(node, ...args);
		const observe = () => {
			rewriteAll(root.document);
			new MutationObserver((mutations) => {
				for (const m of mutations) {
					if (m.type === "attributes") rewriteAll(m.target);
					for (const node of m.addedNodes) if (node.nodeType === 1) rewriteAll(node);
				}
			}).observe(root.document.documentElement, {
				childList: true,
				subtree: true,
				attributes: true,
				attributeFilter: ["href"],
			});
		};
		if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", observe);
		else observe();
	}
})(window);
