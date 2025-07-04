from odoo import models, fields, api, _


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    # state_id = fields.Many2one(
    #     'res.country.state',
    #     string="Entidad Federativa",
    #     domain="[('country_id.code', '=', 'MX')]",
    #     ondelete='set null'
    # )
    # city_id = fields.Many2one(
    #     'res.city',
    #     string="Ciudad",
    #     ondelete='set null'
    # )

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

    @api.model
    def clean_orphaned_many2one(self):
        """Limpia todos los campos Many2one huérfanos en hr.expense.sheet."""
        sheets = self.search([])
        for sheet in sheets:
            for field in sheet._fields:
                f = sheet._fields[field]
                if f.type == 'many2one':
                    val = getattr(sheet, field)
                    if val and not val.exists():
                        setattr(sheet, field, False)

    @api.model
    def init(self):
        # Ejecuta la limpieza automáticamente al actualizar el módulo
        self.clean_orphaned_many2one()

    def action_clean_orphaned_many2one(self):
        """Limpia todos los campos Many2one huérfanos en los registros seleccionados."""
        for sheet in self:
            for field in sheet._fields:
                f = sheet._fields[field]
                if f.type == 'many2one':
                    val = getattr(sheet, field)
                    if val and not val.exists():
                        setattr(sheet, field, False)
