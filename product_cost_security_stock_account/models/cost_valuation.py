# Copyright 2026 Kreilabs
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import _
from odoo.exceptions import AccessError

GROUP_PRODUCT_COST = "product_cost_security.group_product_cost"


def sudo_for_cost_valuation(records, access="read"):
    """Elevate records the user may already access, without a spoofable context flag."""
    if not records or records.env.su:
        return records
    records.check_access(access)
    if "company_id" in records._fields:
        allowed_companies = set(records.env.companies.ids)
        outside = records.filtered(
            lambda record: record.company_id
            and record.company_id.id not in allowed_companies
        )
        if outside:
            raise AccessError(
                _("You cannot value records that belong to another company.")
            )
    return records.sudo()