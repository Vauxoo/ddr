from odoo import models, fields, api

class StockWarehouseOrderpoint(models.Model):
    _inherit = 'stock.warehouse.orderpoint'

    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        help='Proyecto asociado al reabastecimiento'
    )

    @api.model
    def create(self, vals):
        """ Asignar cuenta analítica desde la orden de venta si existe """
        if 'sale_id' in vals and not vals.get('analytic_account_id'):
            sale_order = self.env['sale.order'].browse(vals['sale_id'])
            if sale_order.analytic_account_id:
                vals['analytic_account_id'] = sale_order.analytic_account_id.id
        return super(StockWarehouseOrderpoint, self).create(vals)