from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Cuenta Analítica',
        help='Cuenta analítica asociada a la orden de venta'
    )

    @api.model
    def create(self, vals):
        """ Refuerza la asignación de la cuenta analítica si viene de una oportunidad con proyecto """
        if 'opportunity_id' in vals and not vals.get('analytic_account_id'):
            opportunity = self.env['crm.lead'].browse(vals['opportunity_id'])
            if opportunity.project_id and opportunity.project_id.analytic_account_id:
                vals['analytic_account_id'] = opportunity.project_id.analytic_account_id.id
        return super(SaleOrder, self).create(vals)
