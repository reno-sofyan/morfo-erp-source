# SPDX-License-Identifier: AGPL-3.0-or-later
app_name = "morfo_core"
app_title = "Morfo Core"
app_publisher = "Morfo Biner"
app_description = "Integrasi tipis Morfo ERP"
app_email = ""
app_license = "AGPL-3.0-or-later"

doc_events = {"CRM Lead": {"after_insert": "morfo_core.messaging.on_lead_created"}}
