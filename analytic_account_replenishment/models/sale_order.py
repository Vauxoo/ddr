from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_id = fields.Many2one(
        'project.project', string='Proyecto Relacionado')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        required=True  # Hacer obligatorio si es necesario
    )

    @api.model
    def create(self, vals):
        """Garantizar que siempre tenga cuenta analítica si viene de un proyecto"""
        # Obtener del contexto si está disponible
        if not vals.get('analytic_account_id') and self._context.get('default_analytic_account_id'):
            vals['analytic_account_id'] = self._context['default_analytic_account_id']

        # Si viene de un proyecto, usar su cuenta analítica
        if not vals.get('analytic_account_id') and vals.get('project_id'):
            project = self.env['project.project'].browse(vals['project_id'])
            if project.analytic_account_id:
                vals['analytic_account_id'] = project.analytic_account_id.id

        return super().create(vals)
