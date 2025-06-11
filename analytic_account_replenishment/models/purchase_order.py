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
        """Override create para asignar cuentas analíticas desde reglas de reabastecimiento"""
        order = super(PurchaseOrder, self).create(vals)
        
        # Si hay líneas sin distribución analítica, buscar en reglas de reabastecimiento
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
        """Versión optimizada para múltiples líneas"""
        lines_with_product = self.filtered(lambda l: not l.analytic_distribution and l.product_id)
        if not lines_with_product:
            return

        # Buscar todos los orderpoints necesarios en una sola consulta
        product_ids = lines_with_product.mapped('product_id.id')
        orderpoints = self.env['stock.warehouse.orderpoint'].search([
            ('product_id', 'in', product_ids),
            ('analytic_account_id', '!=', False)
        ])

        # Mapear {product_id: analytic_account_id} tomando el orderpoint más reciente
        product_analytic_map = {
            op.product_id.id: op.analytic_account_id.id
            for op in orderpoints.sorted(key=lambda x: x.id, reverse=True)
        }

        # Asignar las cuentas
        for line in lines_with_product:
            analytic_id = product_analytic_map.get(line.product_id.id)
            if analytic_id:
                line.analytic_distribution = {str(analytic_id): 100}

    @api.model
    def _prepare_purchase_order_line(self, product_id, product_qty, product_uom, company_id, values, po):
        """Prepara línea de compra con cuenta analítica desde regla de reabastecimiento"""
        res = super()._prepare_purchase_order_line(
            product_id, product_qty, product_uom, company_id, values, po)

        # Obtener ID del producto correctamente (puede ser objeto o ID)
        product_id_value = product_id.id if hasattr(product_id, 'id') else product_id
        
        # Buscar regla de reabastecimiento para el producto
        orderpoint = self.env['stock.warehouse.orderpoint'].search([
            ('product_id', '=', product_id_value),
            ('analytic_account_id', '!=', False)
        ], limit=1, order='id desc')  # Tomamos la más reciente

        if orderpoint:
            res['analytic_distribution'] = {
                str(orderpoint.analytic_account_id.id): 100
            }
        elif po.analytic_account_ids:
            # Si no hay regla de reabastecimiento, usar la primera cuenta analítica del pedido
            res['analytic_distribution'] = {
                str(po.analytic_account_ids[0].id): 100
            }

        return res

    @api.model_create_multi
    def create(self, vals_list):
        """Override create para asignar cuentas analíticas desde reglas de reabastecimiento"""
        lines = super().create(vals_list)
        
        # Filtrar líneas sin distribución analítica y con producto
        lines_to_update = lines.filtered(
            lambda l: not l.analytic_distribution and l.product_id
        )
        
        if lines_to_update:
            lines_to_update._set_analytic_from_orderpoint()
            
        return lines