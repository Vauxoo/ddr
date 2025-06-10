from odoo import models, fields, api

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        help='Proyecto asociado a la orden de compra'
    )

    @api.model
    def create(self, vals):
        """ Asignar cuenta analítica desde el punto de pedido si existe """
        if 'orderpoint_id' in vals and not vals.get('analytic_account_id'):
            orderpoint = self.env['stock.warehouse.orderpoint'].browse(vals['orderpoint_id'])
            if orderpoint.analytic_account_id:
                vals['analytic_account_id'] = orderpoint.analytic_account_id.id
        return super(PurchaseOrder, self).create(vals)

    def write(self, vals):
        """ Manejar actualización de cuenta analítica si se cambia el punto de pedido """
        result = super(PurchaseOrder, self).write(vals)
        if 'orderpoint_id' in vals and not vals.get('analytic_account_id'):
            for order in self:
                orderpoint = order.orderpoint_id
                if orderpoint and orderpoint.analytic_account_id:
                    order.analytic_account_id = orderpoint.analytic_account_id.id
        return result

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    @api.model
    def create(self, vals):
        """ Asignar distribución analítica al crear línea """
        line = super(PurchaseOrderLine, self).create(vals)
        if line.order_id.analytic_account_id:
            line.analytic_distribution = {str(line.order_id.analytic_account_id.id): 100.0}
        return line

    def write(self, vals):
        """ Actualizar distribución analítica al escribir """
        result = super(PurchaseOrderLine, self).write(vals)
        if 'order_id' in vals or 'analytic_distribution' not in vals:
            for line in self:
                if line.order_id.analytic_account_id:
                    line.analytic_distribution = {str(line.order_id.analytic_account_id.id): 100.0}
        return result