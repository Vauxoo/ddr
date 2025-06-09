from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string='Proyecto')
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        compute='_compute_analytic_account',
        store=True
    )

    @api.depends('project_id.analytic_account_id')
    def _compute_analytic_account(self):
        for lead in self:
            lead.analytic_account_id = lead.project_id.analytic_account_id if lead.project_id else False

    def action_sale_quotations_new(self):
        if not self.partner_id:
            return self.env["ir.actions.actions"]._for_xml_id("sale_crm.crm_quotation_partner_action")
        else:
            action = self.action_new_quotation()
            if self.project_id and self.project_id.analytic_account_id:
                context = action.get('context', {})
                context.update({
                    'default_analytic_account_id': self.project_id.analytic_account_id.id,
                    'default_project_id': self.project_id.id
                })
                action['context'] = context
            return action

    def _prepare_sale_order_values(self, partner, company):
        """ Prepare sales order values from lead """
        values = super()._prepare_sale_order_values(partner, company)
        if self.project_id and self.project_id.analytic_account_id:
            values.update({
                'analytic_account_id': self.project_id.analytic_account_id.id,
                'project_id': self.project_id.id
            })
        return values
