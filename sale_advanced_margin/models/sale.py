from odoo import api, fields, models

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    # Campos para los márgenes y sus porcentajes
    margen_financiero_pct = fields.Float(string="Porcentaje Margen Financiero", default=0.0)
    margen_indirecto_pct = fields.Float(string="Porcentaje Margen Indirecto", default=0.0)
    margen_utilidad_pct = fields.Float(string="Porcentaje Margen Utilidad", default=0.0)

    margen_financiero = fields.Float(string="Margen Financiero", compute='_compute_margenes', store=True)
    margen_indirecto = fields.Float(string="Margen Indirecto", compute='_compute_margenes', store=True)
    margen_utilidad = fields.Float(string="Margen Utilidad", compute='_compute_margenes', store=True)

    total_margen = fields.Float(string="Total Margen", compute='_compute_margenes', store=True)
    precio_unitario_con_margen = fields.Float(string="Precio Unitario con Margen", compute='_compute_margenes', store=True)

    @api.onchange('purchase_price')
    def _onchange_purchase_price(self):
        if self.product_id:
            self.product_id.standard_price = self.purchase_price
            self.margen_financiero_pct = 0.0
            self.margen_indirecto_pct = 0.0
            self.margen_utilidad_pct = 0.0

    @api.depends('margen_financiero_pct', 'margen_indirecto_pct', 'margen_utilidad_pct', 'product_id', 'product_uom_qty')
    def _compute_margenes(self):
        for line in self:
            # Obtener el costo del producto
            costo = line.purchase_price

            # Calcular cada margen
            line.margen_financiero = costo * (line.margen_financiero_pct / 100) * line.product_uom_qty
            line.margen_indirecto = costo * (line.margen_indirecto_pct / 100) * line.product_uom_qty
            line.margen_utilidad = costo * (line.margen_utilidad_pct / 100) * line.product_uom_qty

            # Calcular el total de los márgenes
            line.total_margen = line.margen_financiero + line.margen_indirecto + line.margen_utilidad

            # Calcular el precio unitario con margen
            line.precio_unitario_con_margen = costo + (line.total_margen / line.product_uom_qty if line.product_uom_qty else 0)
            line.price_unit = line.precio_unitario_con_margen  # Asignar como precio unitario en la cotización

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Campos para mostrar los totales de cada margen en el resumen de la cotización
    total_margen_financiero = fields.Float(string="Total Margen Financiero", compute='_compute_total_margenes')
    total_margen_indirecto = fields.Float(string="Total Margen Indirecto", compute='_compute_total_margenes')
    total_margen_utilidad = fields.Float(string="Total Margen Utilidad", compute='_compute_total_margenes')

    @api.depends('order_line.margen_financiero', 'order_line.margen_indirecto', 'order_line.margen_utilidad')
    def _compute_total_margenes(self):
        for order in self:
            order.total_margen_financiero = sum(line.margen_financiero for line in order.order_line)
            order.total_margen_indirecto = sum(line.margen_indirecto for line in order.order_line)
            order.total_margen_utilidad = sum(line.margen_utilidad for line in order.order_line)
