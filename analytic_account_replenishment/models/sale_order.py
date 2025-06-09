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
        """ Triple garantía para asignar la cuenta analítica """
        # Opción 1: Si viene directamente en los valores
        if vals.get('analytic_account_id'):
            return super(SaleOrder, self).create(vals)

        # Opción 2: Buscar por opportunity_id
        opportunity = None
        if vals.get('opportunity_id'):
            opportunity = self.env['crm.lead'].browse(vals['opportunity_id'])
        elif vals.get('lead_id'):
            opportunity = self.env['crm.lead'].browse(vals['lead_id'])

        if opportunity and opportunity.project_id and opportunity.project_id.analytic_account_id:
            vals['analytic_account_id'] = opportunity.project_id.analytic_account_id.id

        # Opción 3: Buscar en el contexto por si acaso
        if not vals.get('analytic_account_id') and self._context.get('default_analytic_account_id'):
            vals['analytic_account_id'] = self._context['default_analytic_account_id']

        return super(SaleOrder, self).create(vals)
