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
        """Calcula las cuentas analíticas usadas en las líneas del pedido"""
        for order in self:
            accounts = set()
            for line in order.order_line:
                if line.analytic_distribution:
                    accounts.update(map(int, line.analytic_distribution.keys()))
            order.analytic_account_ids = [(6, 0, list(accounts))]

    @api.model
    def create(self, vals):
        """Sobreescribe create para asignar cuentas analíticas desde reglas de reabastecimiento"""
        order = super(PurchaseOrder, self).create(vals)
        
        # Verificar si el pedido viene de un reabastecimiento
        if order.origin and 'Reabastecimiento' in order.origin:  # Ajusta según cómo se identifiquen tus reabastecimientos
            lines_without_analytic = order.order_line.filtered(
                lambda l: not l.analytic_distribution and l.product_id
            )
            
            if lines_without_analytic:
                lines_without_analytic._set_analytic_from_orderpoint()
            
        return order


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    analytic_distribution = fields.Json(string='Distribución Analítica')

    def _set_analytic_from_orderpoint(self):
        """Asigna la cuenta analítica desde la regla de reabastecimiento"""
        for line in self:
            if line.analytic_distribution or not line.product_id:
                continue
                
            # Buscar la regla de reabastecimiento más reciente para este producto
            orderpoint = self.env['stock.warehouse.orderpoint'].search([
                ('product_id', '=', line.product_id.id),
                ('analytic_account_id', '!=', False)
            ], limit=1, order='id desc')
            
            if orderpoint:
                line.analytic_distribution = {str(orderpoint.analytic_account_id.id): 100}

    @api.model
    def _prepare_purchase_order_line(self, product_id, product_qty, product_uom, company_id, values, po):
        """Prepara línea de compra con cuenta analítica desde regla de reabastecimiento"""
        res = super()._prepare_purchase_order_line(
            product_id, product_qty, product_uom, company_id, values, po)

        # Verificar si el pedido viene de un reabastecimiento
        if po.origin and 'Reabastecimiento' in po.origin:  # Ajusta según tu lógica
            product_id_value = product_id.id if hasattr(product_id, 'id') else product_id
            
            orderpoint = self.env['stock.warehouse.orderpoint'].search([
                ('product_id', '=', product_id_value),
                ('analytic_account_id', '!=', False)
            ], limit=1, order='id desc')

            if orderpoint:
                res['analytic_distribution'] = {
                    str(orderpoint.analytic_account_id.id): 100
                }

        return res

    @api.model_create_multi
    def create(self, vals_list):
        """Sobreescribe create para asignar cuentas analíticas desde reglas de reabastecimiento"""
        lines = super().create(vals_list)
        
        # Verificar si el pedido padre viene de un reabastecimiento
        purchase_orders = lines.mapped('order_id')
        for order in purchase_orders:
            if order.origin and 'Reabastecimiento' in order.origin:  # Ajusta según tu lógica
                lines_to_update = lines.filtered(
                    lambda l: l.order_id == order and 
                    not l.analytic_distribution and 
                    l.product_id
                )
                
                if lines_to_update:
                    lines_to_update._set_analytic_from_orderpoint()
            
        return lines