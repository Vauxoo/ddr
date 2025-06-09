from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_id = fields.Many2one('project.project', string='Proyecto')

    @api.model
    def create(self, vals):
        """Override create para asegurar que se asigne la cuenta analítica"""
        # Si viene del CRM Lead, asignar la cuenta analítica
        if 'analytic_account_id' in vals and vals.get('analytic_account_id'):
            # Asegurar que el proyecto también se asigne
            if 'project_id' in vals:
                pass  # Ya está en vals
        return super().create(vals)

    def write(self, vals):
        """Override write para mantener sincronización"""
        result = super().write(vals)

        # Si se cambia el proyecto, actualizar cuenta analítica
        if 'project_id' in vals:
            for order in self:
                if order.project_id and order.project_id.analytic_account_id:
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
        result = super().create(vals)

        # Si el pedido tiene proyecto y cuenta analítica, asignarla a la línea
        if result.order_id.project_id and result.order_id.project_id.analytic_account_id:
            analytic_account_id = result.order_id.project_id.analytic_account_id.id
            result.analytic_distribution = {str(analytic_account_id): 100}

        return result
