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
        string="Ciudad",
        domain="[('state_id', '=', parent.state_id)]"
    )
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self._get_default_currency(),
        string="Moneda"
    )

    currency_mxn_id = fields.Many2one(
        'res.currency',
        compute="_get_mxn_currency",
        store=False
    )
    amount_mxn = fields.Monetary(
        string="Total en MXN",
        compute="_compute_amount_mxn",
        currency_field='currency_mxn_id'
    )

    def _get_default_currency(self):
        """Obtiene la moneda MXN por defecto de forma segura"""
        try:
            return self.env['res.currency'].search([('name', '=', 'MXN')], limit=1)
        except:
            return self.env['res.currency']

    @api.depends()
    def _get_mxn_currency(self):
        """Obtiene la moneda MXN de forma segura"""
        mxn_currency = self.env['res.currency'].search(
            [('name', '=', 'MXN')], limit=1)
        for record in self:
            record.currency_mxn_id = mxn_currency.id if mxn_currency else False

    @api.depends('total_amount', 'currency_id', 'accounting_date')
    def _compute_amount_mxn(self):
        """Calcula el monto en MXN con validaciones"""
        mxn_currency = self.env['res.currency'].search(
            [('name', '=', 'MXN')], limit=1)

        for sheet in self:
            try:
                if (mxn_currency and sheet.currency_id and
                        sheet.total_amount and sheet.company_id):

                    # Validar que la moneda actual sea válida
                    if not hasattr(sheet.currency_id, 'id') or not sheet.currency_id.id:
                        sheet.amount_mxn = 0.0
                        continue

                    # Validar que la fecha sea válida
                    conversion_date = sheet.accounting_date or fields.Date.today()

                    sheet.amount_mxn = sheet.currency_id._convert(
                        sheet.total_amount,
                        mxn_currency,
                        sheet.company_id,
                        conversion_date
                    )
                else:
                    sheet.amount_mxn = 0.0
            except Exception:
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

    @api.onchange('state_id')
    def _onchange_state_id(self):
        """Dynamically update the domain of city_id based on state_id."""
        if self.state_id:
            return {
                'domain': {
                    'city_id': [('state_id', '=', self.state_id.id)]
                }
            }
        else:
            self.city_id = False
            return {
                'domain': {
                    'city_id': []
                }
            }
