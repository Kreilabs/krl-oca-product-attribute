# Copyright 2026 Kreilabs
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models

from .cost_valuation import GROUP_PRODUCT_COST


class ProductValue(models.Model):
    _inherit = "product.value"

    old_cost = fields.Float(groups=GROUP_PRODUCT_COST)
    new_cost = fields.Float(groups=GROUP_PRODUCT_COST)
    old_value = fields.Monetary(groups=GROUP_PRODUCT_COST)
    new_value = fields.Monetary(groups=GROUP_PRODUCT_COST)
    value = fields.Monetary(groups=GROUP_PRODUCT_COST)
    adjustment = fields.Monetary(groups=GROUP_PRODUCT_COST)
    current_value = fields.Monetary(groups=GROUP_PRODUCT_COST)