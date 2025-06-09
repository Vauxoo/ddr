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
        # Buscar por opportunity_id o lead_id (depende de la versión)
        opportunity = False
        if vals.get('opportunity_id'):
            opportunity = self.env['crm.lead'].browse(vals['opportunity_id'])
        elif vals.get('lead_id'):
            opportunity = self.env['crm.lead'].browse(vals['lead_id'])

        if opportunity and not vals.get('analytic_account_id'):
            if opportunity.project_id and opportunity.project_id.analytic_account_id:
                vals['analytic_account_id'] = opportunity.project_id.analytic_account_id.id

        return super(SaleOrder, self).create(vals)
