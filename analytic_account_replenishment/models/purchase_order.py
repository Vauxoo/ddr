from odoo import models, fields, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    analytic_account_ids = fields.Many2many(
        'account.analytic.account',
        string='Cuentas Analíticas',
        compute='_compute_analytic_accounts',
        store=True,
        readonly=False
    )

    @api.depends('order_line.analytic_distribution')
    def _compute_analytic_accounts(self):
        for order in self:
            accounts = set()
            for line in order.order_line:
                if line.analytic_distribution:
                    accounts.update(line.analytic_distribution.keys())
            order.analytic_account_ids = [(6, 0, list(accounts))]


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    analytic_distribution = fields.Json(string='Distribución Analítica')

    @api.model
    def _prepare_purchase_order_line(self, product_id, product_qty, product_uom, company_id, values, po):
        res = super()._prepare_purchase_order_line(
            product_id, product_qty, product_uom, company_id, values, po)

        analytic_account_id = False

        if po.analytic_account_ids:
            analytic_account_id = po.analytic_account_ids[0].id
        else:
            orderpoint_id = self.env.context.get('orderpoint_id') or (
                values.get('orderpoint_id') if isinstance(values, dict) else False)
            orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                orderpoint_id) if orderpoint_id else None

            if orderpoint and orderpoint.analytic_account_id:
                analytic_account_id = orderpoint.analytic_account_id.id
            else:
                # Corrección aquí: usar product_id.id si es un objeto, o product_id si es un entero
                product_id_value = product_id.id if hasattr(
                    product_id, 'id') else product_id
                orderpoints = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', product_id_value),
                    ('analytic_account_id', '!=', False)
                ], limit=1)
                if orderpoints:
                    analytic_account_id = orderpoints[0].analytic_account_id.id

        if analytic_account_id:
            res['analytic_distribution'] = {str(analytic_account_id): 100}

        return res

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)

        for line in lines:
            if not line.analytic_distribution and line.order_id.analytic_account_ids:
                line.analytic_distribution = {
                    str(line.order_id.analytic_account_ids[0].id): 100
                }
            elif not line.analytic_distribution and line.product_id:
                orderpoints = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', line.product_id.id),
                    ('analytic_account_id', '!=', False)
                ], limit=1)
                if orderpoints:
                    line.analytic_distribution = {
                        str(orderpoints[0].analytic_account_id.id): 100
                    }

        return lines
