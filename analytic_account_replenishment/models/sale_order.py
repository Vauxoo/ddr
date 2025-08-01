from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_id = fields.Many2one('project.project', string='Proyecto')

    def action_confirm(self):
        """Override action_confirm para asignar cuenta analítica a reglas de reabastecimiento"""
        res = super(SaleOrder, self).action_confirm()

        for order in self:
            if not order.analytic_account_id:
                continue

            # Buscar todas las reglas de reabastecimiento para los productos en las líneas de la orden
            product_ids = order.order_line.mapped('product_id').ids
            orderpoints = self.env['stock.warehouse.orderpoint'].search([
                ('product_id', 'in', product_ids)
            ])

            # Forzar sincronización de cuenta analítica y venta
            orderpoints._force_sync_analytic_account()
            # Asegurar que todos los orderpoints tengan la cuenta analítica y venta
            orderpoints.write({
                'analytic_account_id': order.analytic_account_id.id,
                'sale_id': order.id  # Opcional: relacionar la regla con la orden de venta
            })

            for line in order.order_line:
                product = line.product_id
                orderpoint = self.env['stock.warehouse.orderpoint'].search([
                    ('product_id', '=', product.id)
                ], limit=1)
                qty = line.product_uom_qty or 0
                if not orderpoint:
                    # Crear el orderpoint si no existe, usando la cantidad de la línea de venta
                    orderpoint = self.env['stock.warehouse.orderpoint'].create({
                        'product_id': product.id,
                        'analytic_account_id': order.analytic_account_id.id,
                        'sale_id': order.id,
                        'product_min_qty': qty,
                        'product_max_qty': qty,
                        'qty_multiple': 1,
                        'location_id': line.order_id.warehouse_id.lot_stock_id.id if line.order_id.warehouse_id else False,
                        'warehouse_id': line.order_id.warehouse_id.id if line.order_id.warehouse_id else False,
                    })
                else:
                    # Actualizar si falta algún dato
                    vals = {}
                    if not orderpoint.analytic_account_id:
                        vals['analytic_account_id'] = order.analytic_account_id.id
                    if not orderpoint.sale_id:
                        vals['sale_id'] = order.id
                    if not orderpoint.product_min_qty:
                        vals['product_min_qty'] = qty
                    if not orderpoint.product_max_qty:
                        vals['product_max_qty'] = qty
                    if vals:
                        orderpoint.write(vals)

        return res

    @api.model
    def create(self, vals):
        """Override create para asignar automáticamente la cuenta analítica desde el proyecto asociado a la oportunidad"""
        # Si viene de una oportunidad (CRM Lead)
        if vals.get('opportunity_id'):
            opportunity = self.env['crm.lead'].browse(vals['opportunity_id'])

            # Obtener el proyecto asociado a la oportunidad
            if opportunity.project_id:
                project = opportunity.project_id
                vals['project_id'] = project.id

                # Asignar la cuenta analítica del proyecto a la cotización
                if project.analytic_account_id:
                    vals['analytic_account_id'] = project.analytic_account_id.id

        # Crear la cotización
        order = super(SaleOrder, self).create(vals)

        # Si se asignó una cuenta analítica, actualizar las líneas
        if order.analytic_account_id:
            order.order_line.write({
                'analytic_distribution': {str(order.analytic_account_id.id): 100}
            })

        return order

    def write(self, vals):
        """Override write para mantener sincronización"""
        result = super().write(vals)

        # Si se cambia el proyecto, actualizar cuenta analítica
        if 'project_id' in vals:
            for order in self:
                if order.project_id and order.project_id.analytic_account_id:
                    # Actualizar la cuenta analítica del pedido
                    order.analytic_account_id = order.project_id.analytic_account_id
                    # Actualizar líneas de pedido con la cuenta analítica
                    order.order_line.write({
                        'analytic_distribution': {
                            str(order.project_id.analytic_account_id.id): 100
                        }
                    })

        return result


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.model
    def create(self, vals):
        """Override create para asignar distribución analítica automáticamente"""
        line = super().create(vals)

        # Si el pedido tiene cuenta analítica, asignarla a la línea
        if line.order_id.analytic_account_id:
            line.analytic_distribution = {
                str(line.order_id.analytic_account_id.id): 100}
        # Si no tiene cuenta analítica pero tiene proyecto, asignar la del proyecto
        elif line.order_id.project_id and line.order_id.project_id.analytic_account_id:
            line.analytic_distribution = {
                str(line.order_id.project_id.analytic_account_id.id): 100}

        return line
