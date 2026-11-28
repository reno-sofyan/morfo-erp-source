# SPDX-License-Identifier: AGPL-3.0-or-later
import importlib
import sys
import types
import unittest
from unittest.mock import patch

frappe = types.ModuleType("frappe")
sys.modules.setdefault("frappe", frappe)
from morfo_core import messaging


class Settings:
    enabled = False
    service_url = "https://messaging.example.invalid"
    tenant_id = "tenant-a"
    def get_password(self, field):
        return "a" * 32


class TestMessaging(unittest.TestCase):
    def test_disabled_sends_nothing(self):
        with patch.object(messaging.frappe, "get_single", return_value=Settings(), create=True), patch.object(messaging, "build_opener") as opener:
            messaging.on_lead_created(None)
            opener.assert_not_called()

    def test_rejects_insecure_url(self):
        settings = Settings()
        settings.enabled = True
        settings.service_url = "http://example.invalid"
        with patch.object(messaging.frappe, "get_single", return_value=settings, create=True), self.assertRaises(ValueError):
            messaging.on_lead_created(None)

    def test_sends_minimal_event_with_tenant_credentials(self):
        settings = Settings()
        settings.enabled = True
        with patch.object(messaging.frappe, "get_single", return_value=settings, create=True), patch.object(messaging, "build_opener") as opener:
            opener.return_value.open.return_value.__enter__.return_value.status = 202
            messaging.on_lead_created(object())
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.get_header("X-tenant-id"), "tenant-a")
            self.assertEqual(request.get_header("Authorization"), "Bearer " + "a" * 32)
            self.assertEqual(request.data, b"{\"event\": \"lead.created\"}")
