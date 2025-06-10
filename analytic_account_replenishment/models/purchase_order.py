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
        """ Actualizar cuenta analítica si cambia el orderpoint """
        res = super().write(vals)
        if 'orderpoint_id' in vals:
            for order in self:
                orderpoint = order.orderpoint_id
                if orderpoint and orderpoint.analytic_account_id:
                    order.analytic_account_id = orderpoint.analytic_account_id.id
        return res

    @api.model
    def _prepare_purchase_order(self, picking_type, company_id, origin, values):
        res = super(PurchaseOrder, self)._prepare_purchase_order(picking_type, company_id, origin, values)
        orderpoint_id = self.env['stock.warehouse.orderpoint'].search([('name', '=', origin)], limit=1)
        if orderpoint_id and orderpoint_id.analytic_account_id:
            res['analytic_account_id'] = orderpoint_id.analytic_account_id.id
        return res

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'
    
    @api.model
    def _prepare_purchase_order_line(self, product_id, product_qty, product_uom, company_id, values, po):
        res = super(PurchaseOrderLine, self)._prepare_purchase_order_line(
            product_id, product_qty, product_uom, company_id, values, po)
        
        # Verificar si viene de un orderpoint y obtener el analytic account
        if self.env.context.get('orderpoint_id'):
            orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                self.env.context.get('orderpoint_id'))
            if orderpoint.analytic_account_id:
                res['analytic_distribution'] = {orderpoint.analytic_account_id.id: 100}
        
        return res