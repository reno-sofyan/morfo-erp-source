// SPDX-License-Identifier: AGPL-3.0-or-later
// Run from the repo root: node --test 'apps/morfo_branding/morfo_branding/tests/js/*.test.mjs'
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("../../public/js/morfo_crm.js", import.meta.url), "utf8");

function load() {
	const context = {};
	context.window = context;
	vm.createContext(context);
	vm.runInContext(source, context);
	return context.MorfoCRM;
}

test("the Frappe Mail provider option is hidden", () => {
	const crm = load();
	assert.equal(crm.isHiddenOption("Frappe Mail"), true);
	assert.equal(crm.isHiddenOption("  Frappe Mail "), true);
	assert.equal(crm.isHiddenOption("Gmail"), false);
	assert.equal(crm.isHiddenOption("Frappe Mail is great"), false);
});

test("Frappe CRM is replaced in text", () => {
	const crm = load();
	assert.equal(crm.replaceText("About Frappe CRM", "Morfo ERP"), "About Morfo ERP");
	assert.equal(crm.replaceText("Leads", "Morfo ERP"), "Leads");
});
