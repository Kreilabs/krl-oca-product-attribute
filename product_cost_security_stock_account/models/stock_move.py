# Copyright 2026 Kreilabs
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models

from .cost_valuation import GROUP_PRODUCT_COST, sudo_for_cost_valuation


class StockMove(models.Model):
    _inherit = "stock.move"

    value = fields.Monetary(groups=GROUP_PRODUCT_COST)
    remaining_value = fields.Monetary(groups=GROUP_PRODUCT_COST)
    standard_price = fields.Float(groups=GROUP_PRODUCT_COST)

    def _set_value(self, recompute_date=None, skip_check=False):
        records = sudo_for_cost_valuation(self, access="write")
        if records.env is not self.env:
            return records._set_value(
                recompute_date=recompute_date, skip_check=skip_check
            )
        return super()._set_value(recompute_date=recompute_date, skip_check=skip_check)

    def _compute_value_manual(self):
        records = sudo_for_cost_valuation(self, access="read")
        if records.env is not self.env:
            return records._compute_value_manual()
        return super()._compute_value_manual()

    def _inverse_value_manual(self):
        records = sudo_for_cost_valuation(self, access="write")
        if records.env is not self.env:
            return records._inverse_value_manual()
        return super()._inverse_value_manual()