// SPDX-License-Identifier: AGPL-3.0-or-later
// Run from the repo root: node --test 'apps/morfo_branding/morfo_branding/tests/js/*.test.mjs'
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("../../public/js/morfo_links.js", import.meta.url), "utf8");

function load(globals = {}) {
	const context = { URL, console, ...globals };
	context.window = context;
	vm.createContext(context);
	vm.runInContext(source, context);
	return context.MorfoLinks;
}

const DOMAINS = ["frappe.io", "erpnext.com", "frappeframework.com"];
const HELP = "https://help.morfo.id";

test("upstream hosts and their subdomains are detected", () => {
	const links = load();
	for (const url of [
		"https://frappe.io/erpnext",
		"https://docs.frappe.io/erpnext/user/manual",
		"http://discuss.frappe.io/t/1",
		"https://erpnext.com/docs",
		"https://frappeframework.com",
	]) {
		assert.equal(links.isUpstream(url, DOMAINS), true, url);
	}
});

test("other links are left alone", () => {
	const links = load();
	for (const url of [
		"https://github.com/frappe/erpnext",
		"https://notfrappe.io/",
		"https://frappe.io.evil.example/",
		"/app/sales-invoice",
		"#",
		"mailto:x@frappe.io",
		"",
	]) {
		assert.equal(links.isUpstream(url, DOMAINS), false, url);
	}
});

test("rewrite sends upstream links to the help centre only", () => {
	const links = load();
	assert.equal(links.rewrite("https://docs.frappe.io/x", DOMAINS, HELP), HELP);
	assert.equal(links.rewrite("/app/todo", DOMAINS, HELP), "/app/todo");
});

test("window.open to upstream docs is redirected", () => {
	const opened = [];
	const fakeWindow = { open: (url, ...rest) => opened.push([url, ...rest]) };
	const links = load();
	links.patchWindowOpen(fakeWindow, DOMAINS, HELP);
	fakeWindow.open("https://docs.erpnext.com/page", "_blank");
	fakeWindow.open("/app/todo");
	assert.deepEqual(opened, [[HELP, "_blank"], ["/app/todo"]]);
});

test("clicked anchors are rewritten before navigation", () => {
	const links = load();
	const anchor = { href: "https://frappe.io/erpnext?source=x", closest: () => anchor };
	links.onClick({ target: anchor }, DOMAINS, HELP);
	assert.equal(anchor.href, HELP);
	const own = { href: "https://tenant.example/app", closest: () => own };
	links.onClick({ target: own }, DOMAINS, HELP);
	assert.equal(own.href, "https://tenant.example/app");
});

test("anchors already in the page are rewritten, so hovering shows the Morfo URL", () => {
	const links = load();
	const upstream = { href: "https://docs.frappe.io/x" };
	const own = { href: "/app/todo" };
	const root = { querySelectorAll: (selector) => (selector === "a[href]" ? [upstream, own] : []) };
	links.rewriteAnchors(root, DOMAINS, HELP);
	assert.equal(upstream.href, HELP);
	assert.equal(own.href, "/app/todo");
});

test("an added anchor element itself is rewritten too", () => {
	const links = load();
	const anchor = { href: "https://erpnext.com", matches: (s) => s === "a[href]", querySelectorAll: () => [] };
	links.rewriteAnchors(anchor, DOMAINS, HELP);
	assert.equal(anchor.href, HELP);
});

const REPOS = ["https://github.com/frappe/"];
const NOTICES = "/open-source";

test("upstream source code links go to the Open Source Notices page (AGPL source offer)", () => {
	const links = load();
	assert.equal(links.rewrite("https://github.com/frappe/crm", DOMAINS, HELP, REPOS, NOTICES), NOTICES);
	assert.equal(links.rewrite("https://github.com/frappe/crm/tree/main", DOMAINS, HELP, REPOS, NOTICES), NOTICES);
});

test("upstream issue trackers go to the help centre", () => {
	const links = load();
	assert.equal(links.rewrite("https://github.com/frappe/crm/issues", DOMAINS, HELP, REPOS, NOTICES), HELP);
	assert.equal(links.rewrite("https://github.com/frappe/crm/issues/new", DOMAINS, HELP, REPOS, NOTICES), HELP);
});

test("other GitHub links are left alone", () => {
	const links = load();
	for (const url of ["https://github.com/someone/frappe-thing", "https://github.com/frappeX/y"]) {
		assert.equal(links.rewrite(url, DOMAINS, HELP, REPOS, NOTICES), url);
	}
});
