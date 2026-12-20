# Copyright 2026 Kreilabs
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models

from .cost_valuation import GROUP_PRODUCT_COST


class StockQuant(models.Model):
    _inherit = "stock.quant"

    value = fields.Monetary(groups=GROUP_PRODUCT_COST, compute_sudo=True)