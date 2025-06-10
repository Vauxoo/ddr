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
                # analytic_distribution es un dict {analytic_account_id: percent}
                # Si es un campo Many2many o json, ajusta según tu implementación.
                if line.analytic_distribution:
                    accounts.update(line.analytic_distribution.keys())
            order.analytic_account_ids = [(6, 0, list(accounts))]

    @api.model
    def create(self, vals):
        # Eliminar uso de orderpoint_id en purchase.order, si existía
        return super(PurchaseOrder, self).create(vals)

    def write(self, vals):
        # Similar, no se usa orderpoint_id en purchase.order
        return super(PurchaseOrder, self).write(vals)

    @api.model
    def _prepare_purchase_order(self, picking_type, company_id, origin, values):
        res = super(PurchaseOrder, self)._prepare_purchase_order(
            picking_type, company_id, origin, values)
        # Elimina cualquier referencia a orderpoint_id en purchase.order
        return res


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    analytic_distribution = fields.Json(string='Distribución Analítica')

    @api.model
    def _prepare_purchase_order_line(self, product_id, product_qty, product_uom, company_id, values, po):
        res = super(PurchaseOrderLine, self)._prepare_purchase_order_line(
            product_id, product_qty, product_uom, company_id, values, po)

        analytic_account_id = False

        # 1. Verificar si la orden de compra tiene cuentas analíticas (puedes elegir la principal)
        if po.analytic_account_ids:
            # Puedes elegir la primera o alguna lógica más avanzada
            analytic_account_id = po.analytic_account_ids[0].id if po.analytic_account_ids else False
        else:
            # 2. Buscar orderpoint asociado (si hay en contexto o values)
            orderpoint = None
            orderpoint_id = self.env.context.get('orderpoint_id')

            if isinstance(values, dict):
                orderpoint_id = orderpoint_id or values.get('orderpoint_id')

            if orderpoint_id:
                orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                    orderpoint_id)

            if orderpoint and orderpoint.analytic_account_id:
                analytic_account_id = orderpoint.analytic_account_id.id
            else:
                # 3. Buscar orderpoints activos para este producto con cuenta analítica
                product = self.env['product.product'].browse(product_id)
                orderpoints = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', product.id),
                    ('analytic_account_id', '!=', False)
                ], limit=1)

                if orderpoints:
                    analytic_account_id = orderpoints[0].analytic_account_id.id

        if analytic_account_id:
            # Guardamos en formato {analytic_account_id: 100} para distribución total
            res['analytic_distribution'] = {analytic_account_id: 100}

        return res

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)

        for line in lines:
            if not line.analytic_distribution and line.order_id.analytic_account_ids:
                line.analytic_distribution = {
                    line.order_id.analytic_account_ids[0].id: 100
                }
            elif not line.analytic_distribution:
                orderpoints = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', line.product_id.id),
                    ('analytic_account_id', '!=', False)
                ], limit=1)

                if orderpoints:
                    line.analytic_distribution = {
                        orderpoints[0].analytic_account_id.id: 100
                    }

        return lines
