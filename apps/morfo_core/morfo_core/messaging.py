# SPDX-License-Identifier: AGPL-3.0-or-later
"""Thin event integration; disabled until the messaging service supports processing."""
import json
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import frappe


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def on_lead_created(doc, method=None):
    settings = frappe.get_single("Messaging Settings")
    if not settings.enabled:
        return
    url = (settings.service_url or "").rstrip("/")
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment:
        raise ValueError("URL layanan harus menggunakan HTTPS")
    tenant = settings.tenant_id or ""
    token = settings.get_password("service_token")
    if not tenant or not token:
        raise ValueError("Konfigurasi layanan belum lengkap")
    payload = json.dumps({"event": "lead.created"}).encode()
    request = Request(url + "/v1/events", data=payload, headers={"Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Tenant-ID": tenant}, method="POST")
    with build_opener(NoRedirect()).open(request, timeout=5) as response:
        if response.status != 202:
            raise ValueError("Layanan tidak menerima event")
