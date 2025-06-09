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


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    def _prepare_analytic_distribution(self, **kwargs):
        """ Preparar distribución analítica al 100% para la cuenta analítica de la orden """
        distribution = super(PurchaseOrderLine, self)._prepare_analytic_distribution(**kwargs)
        if self.order_id.analytic_account_id:
            distribution = {str(self.order_id.analytic_account_id.id): 100.0}
        return distribution