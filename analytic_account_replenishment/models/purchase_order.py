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
            orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                vals['orderpoint_id'])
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
                    # Actualizar líneas de la orden con la nueva cuenta analítica
                    order.order_line.write({
                        'analytic_distribution': {orderpoint.analytic_account_id.id: 100}
                    })
        return res

    @api.model
    def _prepare_purchase_order(self, picking_type, company_id, origin, values):
        res = super(PurchaseOrder, self)._prepare_purchase_order(
            picking_type, company_id, origin, values)

        # Buscar orderpoint por ID si está en el contexto (más robusto que por nombre)
        orderpoint_id = self.env.context.get('orderpoint_id')
        if not orderpoint_id and origin:
            # Intentar extraer el ID del orderpoint del origen (ej: "Reabastecimiento S00042")
            try:
                orderpoint_id = int(origin.split()[-1])
            except (ValueError, AttributeError):
                pass

        if orderpoint_id:
            orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                orderpoint_id)
            if orderpoint.exists() and orderpoint.analytic_account_id:
                res['analytic_account_id'] = orderpoint.analytic_account_id.id

        return res


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    @api.model
    def _prepare_purchase_order_line(self, product_id, product_qty, product_uom, company_id, values, po):
        res = super(PurchaseOrderLine, self)._prepare_purchase_order_line(
            product_id, product_qty, product_uom, company_id, values, po)

        # Manejar caso cuando values es un objeto supplierinfo
        if isinstance(values, dict):
            # Obtener orderpoint de múltiples fuentes posibles
            orderpoint = None
            orderpoint_id = self.env.context.get(
                'orderpoint_id') or values.get('orderpoint_id')

            if orderpoint_id:
                orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                    orderpoint_id)
            elif po.orderpoint_id:
                orderpoint = po.orderpoint_id

            # Asignar cuenta analítica si existe
            if orderpoint and orderpoint.analytic_account_id:
                res['analytic_distribution'] = {
                    orderpoint.analytic_account_id.id: 100}
            elif po.analytic_account_id:
                res['analytic_distribution'] = {po.analytic_account_id.id: 100}

        return res

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        # Asegurar que las líneas tengan la cuenta analítica si la orden la tiene
        for line in lines:
            if line.order_id.analytic_account_id and not line.analytic_distribution:
                line.analytic_distribution = {
                    line.order_id.analytic_account_id.id: 100}
        return lines
