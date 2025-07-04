from odoo import models, fields, api, _


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    state_id = fields.Many2one(
        'res.country.state',
        string="Entidad Federativa",
        domain="[('country_id.code', '=', 'MX')]"
    )
    city_id = fields.Many2one(
        'res.city',
        string="Ciudad"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self._get_default_currency(),
        string="Moneda"
    )

    # Eliminamos currency_mxn_id completamente y usamos Float
    amount_mxn = fields.Float(
        string="Total en MXN",
        compute="_compute_amount_mxn",
        digits='Product Price'
    )

    def _get_default_currency(self):
        """Obtiene la moneda MXN por defecto de forma segura"""
        try:
            return self.env['res.currency'].search([('name', '=', 'MXN')], limit=1)
        except:
            return self.env['res.currency']

    @api.depends('total_amount', 'currency_id', 'accounting_date', 'company_id')
    def _compute_amount_mxn(self):
        """Calcula el monto en MXN con validaciones mejoradas"""
        for sheet in self:
            try:
                # Obtener moneda MXN
                mxn_currency = self.env['res.currency'].search(
                    [('name', '=', 'MXN')], limit=1)

                # Validaciones básicas
                if not mxn_currency or not sheet.currency_id or not sheet.total_amount:
                    sheet.amount_mxn = 0.0
                    continue

                # Si ya está en MXN, no necesita conversión
                if sheet.currency_id == mxn_currency:
                    sheet.amount_mxn = sheet.total_amount
                    continue

                # Validar compañía
                if not sheet.company_id:
                    sheet.amount_mxn = 0.0
                    continue

                # Fecha de conversión
                conversion_date = sheet.accounting_date or fields.Date.today()

                # Realizar conversión
                sheet.amount_mxn = sheet.currency_id._convert(
                    sheet.total_amount,
                    mxn_currency,
                    sheet.company_id,
                    conversion_date
                )
            except Exception as e:
                # Log del error para debugging
                import logging
                _logger = logging.getLogger(__name__)
                _logger.error(
                    f"Error computing amount_mxn for sheet {sheet.id}: {str(e)}")
                sheet.amount_mxn = 0.0

    def action_submit_expense_sheets(self):
        """Envía las hojas de gasto con notificaciones"""
        res = super().action_submit_expense_sheets()
        try:
            settings = self.env['expenses.notification.settings'].get_default_settings(
            )
            if settings and settings.notify_manager_ids:
                for sheet in self:
                    for user in settings.notify_manager_ids:
                        if user.partner_id:
                            sheet.message_post(
                                body=_(
                                    'El reporte de gastos %s ha sido enviado para aprobación.') % sheet.name,
                                partner_ids=[user.partner_id.id],
                            )
        except Exception:
            pass  # Fallar silenciosamente si hay problemas con notificaciones
        return res

    def action_approve_expense_sheets(self):
        """Aprueba las hojas de gasto con notificaciones"""
        res = super().action_approve_expense_sheets()
        try:
            settings = self.env['expenses.notification.settings'].get_default_settings(
            )
            if settings and settings.notify_approval_ids:
                for sheet in self:
                    for user in settings.notify_approval_ids:
                        if user.partner_id:
                            sheet.message_post(
                                body=_(
                                    'El reporte de gastos %s ha sido aprobado.') % sheet.name,
                                partner_ids=[user.partner_id.id],
                            )
        except Exception:
            pass  # Fallar silenciosamente si hay problemas con notificaciones
        return res

    def action_sheet_move_create(self):
        """Crea los asientos contables con notificaciones"""
        res = super().action_sheet_move_create()
        try:
            settings = self.env['expenses.notification.settings'].get_default_settings(
            )
            if settings and settings.notify_accounting_ids:
                for sheet in self:
                    for user in settings.notify_accounting_ids:
                        if user.partner_id:
                            sheet.message_post(
                                body=_(
                                    'Se han registrado los asientos contables del reporte de gastos %s.') % sheet.name,
                                partner_ids=[user.partner_id.id],
                            )
        except Exception:
            pass  # Fallar silenciosamente si hay problemas con notificaciones
        return res
