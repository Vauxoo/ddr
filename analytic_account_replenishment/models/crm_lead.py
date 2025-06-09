from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string='Proyecto')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Analytic Account'
    )

    def action_new_quotation(self):
        """ Override to ensure analytic account is passed """
        action = super(CrmLead, self).action_new_quotation()
        if self.project_id and self.project_id.analytic_account_id:
            # Update context to pass analytic account
            context = dict(action.get('context', {}))
            context.update({
                'default_analytic_account_id': self.project_id.analytic_account_id.id
            })
            action['context'] = context
        return action

    def _prepare_sale_order_data(self, partner, company, team, user):
        """ Sobreescribe el método para incluir la cuenta analítica del proyecto en la cotización """
        res = super(CrmLead, self)._prepare_sale_order_data(
            partner, company, team, user)
        if self.project_id and self.project_id.analytic_account_id:
            res['analytic_account_id'] = self.project_id.analytic_account_id.id
        return res
