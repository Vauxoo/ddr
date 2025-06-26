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
                    accounts.update(
                        map(int, line.analytic_distribution.keys()))
            order.analytic_account_ids = [(6, 0, list(accounts))]

    def _set_analytic_from_related_sale(self):
        """Asigna cuentas analíticas desde la orden de venta relacionada"""
        for order in self:
            # Buscar reglas de reabastecimiento relacionadas con este pedido
            orderpoints = self.env['stock.warehouse.orderpoint'].search([
                ('id', 'in', order.order_line.mapped('orderpoint_id').ids)
            ])
            # Forzar sincronización antes de asignar
            orderpoints._force_sync_analytic_account()
            orderpoints = orderpoints.filtered(
                lambda op: op.sale_id and op.analytic_account_id)
            if not orderpoints:
                continue

            # Obtener cuentas analíticas de las órdenes de venta relacionadas
            sale_analytic_accounts = orderpoints.mapped(
                'sale_id.analytic_account_id')

            if not sale_analytic_accounts:
                continue

            # Asignar a las líneas sin distribución analítica
            for line in order.order_line.filtered(lambda l: not l.analytic_distribution):
                op = line.orderpoint_id
                if op and op.sale_id and op.sale_id.analytic_account_id:
                    line.analytic_distribution = {
                        str(op.sale_id.analytic_account_id.id): 100
                    }
                elif op and op.analytic_account_id:
                    line.analytic_distribution = {
                        str(op.analytic_account_id.id): 100
                    }
                else:
                    _logger = __import__('logging').getLogger(__name__)
                    _logger.warning(
                        f"[DDR] Línea de compra {line.id} sin cuenta analítica en orderpoint {op.id if op else 'N/A'}")

    @api.model
    def create(self, vals):
        """Override create para asignar cuentas analíticas después de crear el pedido"""
        order = super(PurchaseOrder, self).create(vals)
        order._set_analytic_from_related_sale()
        return order

    def write(self, vals):
        """Override write para actualizar cuentas analíticas si cambia algo relevante"""
        res = super().write(vals)
        if any(field in vals for field in ['order_line', 'origin']):
            self._set_analytic_from_related_sale()
        return res


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    analytic_distribution = fields.Json(string='Distribución Analítica')

    def _set_analytic_from_related_sale(self):
        """Asigna la cuenta analítica desde la orden de venta relacionada"""
        for line in self:
            if line.analytic_distribution or not line.orderpoint_id or not line.orderpoint_id.sale_id:
                continue

            if line.orderpoint_id.sale_id.analytic_account_id:
                line.analytic_distribution = {
                    str(line.orderpoint_id.sale_id.analytic_account_id.id): 100
                }

    @api.model
    def create(self, vals):
        """Override create para asignar cuentas analíticas después de crear la línea"""
        line = super().create(vals)
        line._set_analytic_from_related_sale()
        return line

    def write(self, vals):
        """Override write para actualizar cuentas analíticas si cambia algo relevante"""
        res = super().write(vals)
        if 'orderpoint_id' in vals:
            self._set_analytic_from_related_sale()
        return res
