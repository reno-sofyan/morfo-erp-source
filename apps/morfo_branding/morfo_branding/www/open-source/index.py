# SPDX-License-Identifier: AGPL-3.0-or-later
from morfo_branding.open_source import page_context

no_cache = 1

def get_context(context):
	context.update(page_context())
