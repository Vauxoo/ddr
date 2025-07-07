from odoo import models, fields, api


class StockWarehouseOrderpoint(models.Model):
    _inherit = 'stock.warehouse.orderpoint'

    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        help='Proyecto asociado al reabastecimiento'
    )
    sale_id = fields.Many2one(
        'sale.order',
        string='Orden de Venta relacionada',
        help='Orden de venta que generó este reabastecimiento'
    )

    @api.model
    def create(self, vals):
        """ Asignar cuenta analítica desde la orden de venta si existe """
        if 'sale_id' in vals and not vals.get('analytic_account_id'):
            sale_order = self.env['sale.order'].browse(vals['sale_id'])
            if sale_order.analytic_account_id:
                vals['analytic_account_id'] = sale_order.analytic_account_id.id
        return super(StockWarehouseOrderpoint, self).create(vals)

    def write(self, vals):
        """ Manejar actualización de cuenta analítica si se cambia la orden de venta """
        result = super(StockWarehouseOrderpoint, self).write(vals)
        if 'sale_id' in vals and not vals.get('analytic_account_id'):
            for orderpoint in self:
                sale_order = orderpoint.sale_id
                if sale_order and sale_order.analytic_account_id:
                    orderpoint.analytic_account_id = sale_order.analytic_account_id.id
        return result

    def _force_sync_analytic_account(self):
        """Forzar que el orderpoint tenga la cuenta analítica y la venta si es posible."""
        for op in self:
            # Si falta la cuenta analítica pero tiene venta relacionada
            if not op.analytic_account_id and op.sale_id and op.sale_id.analytic_account_id:
                op.analytic_account_id = op.sale_id.analytic_account_id.id
            # Si falta la venta pero tiene cuenta analítica y la orden de venta puede deducirse
            if not op.sale_id and op.analytic_account_id:
                sale = self.env['sale.order'].search([
                    ('analytic_account_id', '=', op.analytic_account_id.id)
                ], limit=1)
                if sale:
                    op.sale_id = sale.id
            # Log para depuración
            if not op.analytic_account_id or not op.sale_id:
                _logger = __import__('logging').getLogger(__name__)
                _logger.warning(
                    f"[DDR] Orderpoint {op.id} sin cuenta analítica o venta: analytic_account_id={op.analytic_account_id}, sale_id={op.sale_id}")
