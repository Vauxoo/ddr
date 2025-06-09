from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string='Proyecto')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Analytic Account'
    )

    def action_sale_quotations_new(self):
        """ Sobreescribir el método específico para crear cotizaciones """
        action = super(CrmLead, self).action_sale_quotations_new()

        # Asegurar que la cuenta analítica se pase de dos formas:
        # 1. A través del contexto (para el formulario)
        if self.project_id and self.project_id.analytic_account_id:
            context = dict(action.get('context', {}))
            context.update({
                'default_analytic_account_id': self.project_id.analytic_account_id.id
            })
            action['context'] = context

        # 2. Si se crea directamente (sin pasar por formulario)
        if 'context' in action and 'default_opportunity_id' in action['context']:
            opportunity_id = action['context']['default_opportunity_id']
            opportunity = self.browse(opportunity_id)
            if opportunity.project_id and opportunity.project_id.analytic_account_id:
                if 'context' not in action:
                    action['context'] = {}
                action['context']['default_analytic_account_id'] = opportunity.project_id.analytic_account_id.id

        return action

    def _prepare_sale_order_data(self, partner, company, team, user):
        """ Método de respaldo para cuando se crea la cotización programáticamente """
        res = super(CrmLead, self)._prepare_sale_order_data(
            partner, company, team, user)
        if self.project_id and self.project_id.analytic_account_id:
            res['analytic_account_id'] = self.project_id.analytic_account_id.id
        return res
