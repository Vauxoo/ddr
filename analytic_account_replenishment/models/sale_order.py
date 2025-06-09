from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_id = fields.Many2one(
        'project.project', string='Proyecto Relacionado')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        required=True,
        states={'draft': [('readonly', False)]}
    )

    @api.model
    def create(self, vals):
        # Si no viene cuenta analítica pero viene proyecto, usar la del proyecto
        if not vals.get('analytic_account_id') and vals.get('project_id'):
            project = self.env['project.project'].browse(vals['project_id'])
            if project.analytic_account_id:
                vals['analytic_account_id'] = project.analytic_account_id.id

        # Si aún no hay cuenta analítica, verificar el contexto
        if not vals.get('analytic_account_id') and self._context.get('default_analytic_account_id'):
            vals['analytic_account_id'] = self._context['default_analytic_account_id']

        return super().create(vals)
