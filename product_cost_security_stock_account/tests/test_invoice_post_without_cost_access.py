# Copyright 2026 Kreilabs
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.tests import new_test_user, tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestInvoicePostWithoutCostAccess(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.invoice_user = new_test_user(
            cls.env,
            login="user_invoice_no_cost",
            groups="account.group_account_invoice,base.group_user",
            company_id=cls.env.company.id,
            company_ids=[Command.set(cls.env.company.ids)],
        )
        cls.invoice_stock_user = new_test_user(
            cls.env,
            login="user_invoice_stock_no_cost",
            groups="account.group_account_manager,stock.group_stock_manager,base.group_user",
            company_id=cls.env.company.id,
            company_ids=[Command.set(cls.env.company.ids)],
        )
        cost_group = cls.env.ref("product_cost_security.group_product_cost")
        (cls.invoice_user | cls.invoice_stock_user).sudo().write(
            {"group_ids": [Command.unlink(cost_group.id)]}
        )
        cls.categ_avco = cls.env["product.category"].create(
            {
                "name": "AVCO real time",
                "property_cost_method": "average",
                "property_valuation": "real_time",
            }
        )
        cls.categ_std = cls.env["product.category"].create(
            {
                "name": "Standard real time",
                "property_cost_method": "standard",
                "property_valuation": "real_time",
            }
        )
        cls.product_avco = cls.env["product.product"].create(
            {
                "name": "AVCO product",
                "type": "consu",
                "is_storable": True,
                "categ_id": cls.categ_avco.id,
                "standard_price": 10.0,
                "list_price": 20.0,
            }
        )
        cls.product_std = cls.env["product.product"].create(
            {
                "name": "Standard product",
                "type": "consu",
                "is_storable": True,
                "categ_id": cls.categ_std.id,
                "standard_price": 10.0,
                "list_price": 20.0,
            }
        )

    def _post_as_invoice_user(self, move_type, product, price_unit, user=None):
        move = (
            self.env["account.move"]
            .with_user(user or self.invoice_user)
            .create(
                {
                    "move_type": move_type,
                    "partner_id": self.partner_a.id,
                    "invoice_date": "2026-12-01",
                    "invoice_line_ids": [
                        Command.create(
                            {
                                "product_id": product.id,
                                "quantity": 1.0,
                                "price_unit": price_unit,
                            }
                        )
                    ],
                }
            )
        )
        move.action_post()
        self.assertEqual(move.state, "posted")
        return move

    def test_customer_invoice_avco_without_cost_access(self):
        self._post_as_invoice_user("out_invoice", self.product_avco, 20.0)

    def test_customer_invoice_standard_without_cost_access(self):
        self._post_as_invoice_user("out_invoice", self.product_std, 20.0)

    def test_vendor_bill_standard_without_cost_access(self):
        self._post_as_invoice_user("in_invoice", self.product_std, 12.0)

    def test_vendor_bill_avco_without_cost_access(self):
        self._post_as_invoice_user("in_invoice", self.product_avco, 12.0)

    def test_manager_without_cost_access_posts_documents(self):
        for move_type, product in (
            ("out_invoice", self.product_avco),
            ("out_invoice", self.product_std),
            ("in_invoice", self.product_avco),
            ("in_invoice", self.product_std),
        ):
            with self.subTest(move_type=move_type, product=product.name):
                self._post_as_invoice_user(
                    move_type, product, 15.0, user=self.invoice_stock_user
                )

    def test_manager_without_cost_access_invoices_after_receipt(self):
        user = self.invoice_stock_user
        warehouse = self.env["stock.warehouse"].search(
            [("company_id", "=", self.env.company.id)], limit=1
        )
        picking = (
            self.env["stock.picking"]
            .with_user(user)
            .create(
                {
                    "picking_type_id": warehouse.in_type_id.id,
                    "partner_id": self.partner_a.id,
                    "move_ids": [
                        Command.create(
                            {
                                "product_id": self.product_avco.id,
                                "product_uom_qty": 2.0,
                                "location_id": self.env.ref(
                                    "stock.stock_location_suppliers"
                                ).id,
                                "location_dest_id": warehouse.lot_stock_id.id,
                            }
                        )
                    ],
                }
            )
        )
        picking.action_confirm()
        picking.button_validate()
        self.assertEqual(picking.state, "done")
        self._post_as_invoice_user("out_invoice", self.product_avco, 20.0, user=user)
