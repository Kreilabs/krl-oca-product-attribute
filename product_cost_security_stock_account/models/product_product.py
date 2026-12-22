# Copyright 2026 Kreilabs
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime

from odoo import api, fields, models

from odoo.addons.stock_account.models.product import ProductProduct as StockAccountProductProduct

from .cost_valuation import GROUP_PRODUCT_COST, sudo_for_cost_valuation


class ProductProduct(models.Model):
    _inherit = "product.product"

    avg_cost = fields.Monetary(groups=GROUP_PRODUCT_COST)
    total_value = fields.Monetary(groups=GROUP_PRODUCT_COST)

    def _cache_cost_fields_for_valuation(self):
        if not self:
            return
        sudo_for_cost_valuation(self, access="read").read(["standard_price"])
        lots = self.env["stock.lot"].sudo().search([("product_id", "in", self.ids)])
        if lots:
            lots.sudo().read(["standard_price"])

    @api.model_create_multi
    def create(self, vals_list):
        """Skip stock_account create revaluation that reads standard_price in user env."""
        products = super(StockAccountProductProduct, self).create(vals_list)
        valued = sudo_for_cost_valuation(products, access="write")
        to_revalue = valued.filtered("standard_price")
        if to_revalue:
            to_revalue._change_standard_price(
                {product: 0 for product in to_revalue},
                valuation_date=datetime.min,
            )
        return products

    def write(self, vals):
        old_price = False
        if "standard_price" in vals and not self.env.context.get(
            "disable_auto_revaluation"
        ):
            old_price = {
                product: sudo_for_cost_valuation(product, access="write").standard_price
                for product in self
            }
        if "lot_valuated" in vals:
            self.product_tmpl_id.write({"lot_valuated": vals.pop("lot_valuated")})
        res = super(StockAccountProductProduct, self).write(vals)
        if old_price:
            self._change_standard_price(old_price)
        return res

    def _change_standard_price(self, old_price, valuation_date=None):
        records = sudo_for_cost_valuation(self, access="write")
        records._cache_cost_fields_for_valuation()
        old_price = {
            product.with_env(records.env): price for product, price in old_price.items()
        }
        env = records.env
        previous = getattr(env, "_cost_valuation_company_ids", None)
        env._cost_valuation_company_ids = env.companies.ids
        try:
            return super(ProductProduct, records)._change_standard_price(
                old_price,
                valuation_date=valuation_date,
            )
        finally:
            if previous is None:
                delattr(env, "_cost_valuation_company_ids")
            else:
                env._cost_valuation_company_ids = previous

    def _update_standard_price(self, extra_value=None, extra_quantity=None):
        records = sudo_for_cost_valuation(self, access="write")
        records._cache_cost_fields_for_valuation()
        return super(ProductProduct, records)._update_standard_price(
            extra_value=extra_value,
            extra_quantity=extra_quantity,
        )