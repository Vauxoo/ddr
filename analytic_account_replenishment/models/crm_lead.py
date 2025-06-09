from odoo import models, fields


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string='Proyecto')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Analytic Account'
    )

    def _prepare_sale_order_data(self, partner, company, team, user):
        """ Sobreescribe el método para incluir la cuenta analítica del proyecto en la cotización """
        res = super(CrmLead, self)._prepare_sale_order_data(
            partner, company, team, user)
        if self.project_id and self.project_id.analytic_account_id:
            res['analytic_account_id'] = self.project_id.analytic_account_id.id
        return res
