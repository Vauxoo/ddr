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
        """Override para incluir cuenta analítica en nueva cotización"""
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
        """Preparar valores de pedido de venta desde lead"""
        values = super()._prepare_sale_order_values(partner, company)
        if self.project_id and self.project_id.analytic_account_id:
            values.update({
                'analytic_account_id': self.project_id.analytic_account_id.id,
                'project_id': self.project_id.id
            })
        return values

# Método alternativo si necesitas forzar la asignación


class CrmLeadAlternative(models.Model):
    _inherit = 'crm.lead'

    @api.model
    def create_quotation_with_project(self):
        """Método alternativo para crear cotización con proyecto"""
        if not self.partner_id:
            raise UserError("Debe seleccionar un cliente primero")

        # Crear la cotización
        sale_order_vals = {
            'partner_id': self.partner_id.id,
            'opportunity_id': self.id,
            'team_id': self.team_id.id if self.team_id else False,
            'campaign_id': self.campaign_id.id if self.campaign_id else False,
            'medium_id': self.medium_id.id if self.medium_id else False,
            'source_id': self.source_id.id if self.source_id else False,
        }

        # Agregar proyecto y cuenta analítica si existen
        if self.project_id:
            sale_order_vals.update({
                'project_id': self.project_id.id,
            })

            if self.project_id.analytic_account_id:
                sale_order_vals['analytic_account_id'] = self.project_id.analytic_account_id.id

        # Crear el pedido
        sale_order = self.env['sale.order'].create(sale_order_vals)

        # Cambiar etapa del lead
        self.stage_id = self.env.ref('crm.stage_lead3').id  # Quotation stage

        return {
            'type': 'ir.actions.act_window',
            'name': 'Cotización',
            'res_model': 'sale.order',
            'res_id': sale_order.id,
            'view_mode': 'form',
            'target': 'current',
        }
