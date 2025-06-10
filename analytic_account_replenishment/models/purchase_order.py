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
        return res

    @api.model
    def _prepare_purchase_order(self, picking_type, company_id, origin, values):
        res = super(PurchaseOrder, self)._prepare_purchase_order(
            picking_type, company_id, origin, values)

        # Buscar orderpoint por ID si está en el contexto
        orderpoint_id = self.env.context.get('orderpoint_id')
        if not orderpoint_id and origin:
            # Intentar extraer el ID del orderpoint del origen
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

        # Obtener la cuenta analítica en este orden de prioridad:
        # 1. De la orden de compra (si existe)
        # 2. Del orderpoint asociado (si existe)
        # 3. Del orderpoint del producto (si existe)

        analytic_account_id = False

        # 1. Verificar si la orden de compra tiene cuenta analítica
        if po.analytic_account_id:
            analytic_account_id = po.analytic_account_id.id
        else:
            # 2. Buscar en el orderpoint asociado (si viene en contexto o values)
            orderpoint = None
            orderpoint_id = self.env.context.get('orderpoint_id')

            if isinstance(values, dict):
                orderpoint_id = orderpoint_id or values.get('orderpoint_id')

            if orderpoint_id:
                orderpoint = self.env['stock.warehouse.orderpoint'].browse(
                    orderpoint_id)
            elif po.orderpoint_id:
                orderpoint = po.orderpoint_id

            if orderpoint and orderpoint.analytic_account_id:
                analytic_account_id = orderpoint.analytic_account_id.id
            else:
                # 3. Buscar orderpoints activos para este producto
                product = self.env['product.product'].browse(product_id)
                orderpoints = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', product.id),
                    ('analytic_account_id', '!=', False)
                ], limit=1)

                if orderpoints:
                    analytic_account_id = orderpoints[0].analytic_account_id.id

        if analytic_account_id:
            res['analytic_distribution'] = {analytic_account_id: 100}

        return res

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)

        for line in lines:
            # Si la línea no tiene distribución analítica pero la orden sí
            if not line.analytic_distribution and line.order_id.analytic_account_id:
                line.analytic_distribution = {
                    line.order_id.analytic_account_id.id: 100}
            # Si no tiene ninguna, buscar en orderpoints del producto
            elif not line.analytic_distribution:
                orderpoints = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', line.product_id.id),
                    ('analytic_account_id', '!=', False)
                ], limit=1)

                if orderpoints:
                    line.analytic_distribution = {
                        orderpoints[0].analytic_account_id.id: 100}

        return lines
