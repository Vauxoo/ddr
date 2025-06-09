from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string='Proyecto')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        related='project_id.analytic_account_id',
        store=True
    )

    def action_sale_quotations_new(self):
        """Método principal para crear cotizaciones desde CRM"""
        action = super().action_sale_quotations_new()

        # Pasar la cuenta analítica directamente al contexto
        if self.project_id and self.project_id.analytic_account_id:
            context = action.get('context', {})
            context.update({
                'default_analytic_account_id': self.project_id.analytic_account_id.id,
                'default_project_id': self.project_id.id  # Opcional: pasar también el proyecto
            })
            action['context'] = context

        return action
