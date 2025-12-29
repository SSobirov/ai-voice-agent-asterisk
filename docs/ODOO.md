# Odoo Integration

This project assumes Odoo is used as CRM/ERP and is connected to Asterisk.
The exact module and setup can vary, but the flow is generally the same.

## High-Level Flow

1. Asterisk handles the SIP call.
2. Odoo connects to Asterisk (AMI or SIP-based connector).
3. Odoo maps internal users to extensions.
4. When a call arrives, Odoo shows the caller and allows call actions.

## Typical Setup Steps

1. Install Odoo (Community or Enterprise).
2. Install a PBX/telephony integration module (AMI or SIP connector).
3. Configure Asterisk host/port and credentials in Odoo.
4. Map each Odoo user to an extension.
5. Test inbound and outbound calls from the Odoo UI.

## Example Settings (placeholders)

See `configs/odoo_pbx_settings.example` for a template.
