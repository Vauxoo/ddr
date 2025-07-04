from odoo import models, fields, api, _

class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    state_id = fields.Many2one('res.country.state', string="Entidad Federativa")
    city_id = fields.Many2one(
        'res.city', string="Ciudad",
        domain="[('state_id', '=', state_id)]"
    )
    currency_id = fields.Many2one(
        default=lambda self: self.env.ref('base.MXN')
    )

    currency_mxn_id = fields.Many2one(
        'res.currency', compute="_get_mxn_currency", store=False
    )
    amount_mxn = fields.Monetary(
        string="Total en MXN",
        compute="_compute_amount_mxn",
        currency_field='currency_mxn_id'
    )

    def _get_mxn_currency(self):
        for record in self:
            record.currency_mxn_id = self.env.ref('base.MXN')

    def _compute_amount_mxn(self):
        mxn_currency = self.env.ref('base.MXN')
        for sheet in self:
            sheet.amount_mxn = sheet.currency_id._convert(
                sheet.total_amount,
                mxn_currency,
                sheet.company_id,
                sheet.accounting_date or fields.Date.today()
            )

    def action_submit_expense_sheets(self):
        res = super().action_submit_expense_sheets()
        gerente = self.env.ref('ddr_expense_custom.usuario_gerente', raise_if_not_found=False)
        for sheet in self:
            if gerente:
                sheet.message_post(
                    body=_("El reporte de gastos %s ha sido enviado para aprobación.") % sheet.name,
                    partner_ids=[gerente.partner_id.id],
                )
        return res

    def action_approve_expense_sheets(self):
        res = super().action_approve_expense_sheets()
        oscar = self.env.ref('ddr_expense_custom.usuario_oscar', raise_if_not_found=False)
        for sheet in self:
            if oscar:
                sheet.message_post(
                    body=_("El reporte de gastos %s ha sido aprobado.") % sheet.name,
                    partner_ids=[oscar.partner_id.id],
                )
        return res

    def action_sheet_move_create(self):
        res = super().action_sheet_move_create()
        cynthia = self.env.ref('ddr_expense_custom.usuario_cynthia', raise_if_not_found=False)
        for sheet in self:
            if cynthia:
                sheet.message_post(
                    body=_("Se han registrado los asientos contables del reporte de gastos %s.") % sheet.name,
                    partner_ids=[cynthia.partner_id.id],
                )
        return res
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         