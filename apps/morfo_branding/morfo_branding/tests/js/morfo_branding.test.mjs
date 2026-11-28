// SPDX-License-Identifier: AGPL-3.0-or-later
// Run from the repo root: node --test 'apps/morfo_branding/morfo_branding/tests/js/*.test.mjs'
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("../../public/js/morfo_branding.js", import.meta.url), "utf8");

function load(boot) {
	const shown = [];
	const context = {
		frappe: {
			boot,
			ui: {
				misc: { about: () => "upstream" },
				Dialog: class {
					constructor(opts) { this.opts = opts; }
					show() { shown.push(this.opts); }
				},
			},
		},
		__: (text) => text,
	};
	context.window = context;
	vm.createContext(context);
	vm.runInContext(source, context);
	return { context, shown };
}

const ABOUT = {
	name: "Morfo ERP",
	attribution: "Morfo ERP, dikembangkan oleh Morfo Biner, bagian dari Morfo Corp",
	statement: "Dibangun di atas teknologi open source.",
	notices_url: "/open-source",
	logo: "/assets/morfo_branding/images/morfo-erp-logo.svg",
};

test("the About dialog is replaced with Morfo content", () => {
	const { context, shown } = load({ apps_data: { apps: [] }, morfo_about: ABOUT });
	context.frappe.ui.misc.about();
	assert.equal(shown.length, 1);
	const html = shown[0].fields[0].options;
	for (const text of Object.values(ABOUT)) assert.ok(html.includes(text), text);
	assert.ok(!/frappe|erpnext/i.test(html.replaceAll("/assets/morfo_branding", "")));
});

test("About text is escaped", () => {
	const { context, shown } = load({ apps_data: { apps: [] }, morfo_about: { ...ABOUT, name: "<b>x</b>" } });
	context.frappe.ui.misc.about();
	assert.ok(shown[0].fields[0].options.includes("&lt;b&gt;x&lt;/b&gt;"));
});

test("without Morfo boot data the upstream dialog stays", () => {
	const { context } = load({ apps_data: { apps: [] } });
	assert.equal(context.frappe.ui.misc.about(), "upstream");
});

test("app tiles in apps_data are patched", () => {
	const boot = {
		apps_data: { apps: [{ name: "erpnext", title: "ERPNext", logo: "/e.svg" }] },
		morfo_app_tiles: { erpnext: { title: "Morfo ERP", logo: "/m.svg" } },
	};
	load(boot);
	assert.deepEqual({ ...boot.apps_data.apps[0] }, { name: "erpnext", title: "Morfo ERP", logo: "/m.svg" });
});
