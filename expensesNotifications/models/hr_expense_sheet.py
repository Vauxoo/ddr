from odoo import models, fields, api, _
import logging

_logger = logging.getLogger(__name__)


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    state_id = fields.Many2one(
        'res.country.state', string="Entidad Federativa")
    city_id = fields.Many2one(
        'res.city', string="Ciudad"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env['res.currency'].search(
            [('name', '=', 'MXN')], limit=1),
        string="Moneda"
    )

    currency_mxn_id = fields.Many2one(
        'res.currency', compute="_get_mxn_currency", store=False, default=lambda self: self.env['res.currency'].search([('name', '=', 'MXN')], limit=1)
    )
    amount_mxn = fields.Monetary(
        string="Total en MXN",
        compute="_compute_amount_mxn",
        currency_field='currency_mxn_id'
    )

    def _get_mxn_currency(self):
        for record in self:
            mxn_currency = self.env['res.currency'].search(
                [('name', '=', 'MXN')], limit=1
            )
            if not mxn_currency:
                _logger.warning("MXN currency not found for record: %s", record.id)
            record.currency_mxn_id = mxn_currency or False

    def _compute_amount_mxn(self):
        mxn_currency = self.env['res.currency'].search(
            [('name', '=', 'MXN')], limit=1
        )
        if not mxn_currency:
            _logger.warning("MXN currency not found during amount computation.")
        for sheet in self:
            if not sheet.currency_id:
                _logger.warning("Currency ID is missing for sheet: %s", sheet.id)
            if not mxn_currency:
                _logger.warning("Skipping computation for sheet %s due to missing MXN currency.", sheet.id)
            sheet.amount_mxn = sheet.currency_id._convert(
                sheet.total_amount,
                mxn_currency,
                sheet.company_id,
                sheet.accounting_date or fields.Date.today()
            ) if mxn_currency and sheet.currency_id else 0.0

    def action_submit_expense_sheets(self):
        res = super().action_submit_expense_sheets()
        settings = self.env['expenses.notification.settings'].get_default_settings(
        )
        if settings:
            for sheet in self:
                for user in settings.notify_manager_ids:
                    sheet.message_post(
                        body=_(
                            'El reporte de gastos %s ha sido enviado para aprobación.') % sheet.name,
                        partner_ids=[user.partner_id.id],
                    )
        return res

    def action_approve_expense_sheets(self):
        res = super().action_approve_expense_sheets()
        settings = self.env['expenses.notification.settings'].get_default_settings(
        )
        if settings:
            for sheet in self:
                for user in settings.notify_approval_ids:
                    sheet.message_post(
                        body=_(
                            'El reporte de gastos %s ha sido aprobado.') % sheet.name,
                        partner_ids=[user.partner_id.id],
                    )
        return res

    def action_sheet_move_create(self):
        res = super().action_sheet_move_create()
        settings = self.env['expenses.notification.settings'].get_default_settings(
        )
        if settings:
            for sheet in self:
                for user in settings.notify_accounting_ids:
                    sheet.message_post(
                        body=_(
                            'Se han registrado los asientos contables del reporte de gastos %s.') % sheet.name,
                        partner_ids=[user.partner_id.id],
                    )
        return res
