from odoo import models, fields, api


class ExpensesNotificationSettings(models.Model):
    _name = 'expenses.notification.settings'
    _description = 'Configuración de notificaciones de gastos'
    _inherit = ['mail.thread']

    notify_manager_ids = fields.Many2many(
        'res.users',
        'expenses_notify_manager_rel',  # nombre único de tabla de relación
        string='Usuarios para notificación de aprobación')
    notify_approval_ids = fields.Many2many(
        'res.users',
        'expenses_notify_approval_rel',  # otro nombre único de tabla de relación
        string='Usuarios para notificación de aprobación final')
    notify_accounting_ids = fields.Many2many(
        'res.users',
        'expenses_notify_accounting_rel',  # otro nombre único de tabla de relación
        string='Usuarios para notificación de asientos contables')

    @api.model
    def get_default_settings(self):
        return self.search([], limit=1)

    @api.model
    def notify_event(self, event_type, expense):
        settings = self.get_default_settings()
        if not settings:
            return
        if event_type == 'to_approve':
            users = settings.notify_manager_ids
        elif event_type == 'approved':
            users = settings.notify_approval_ids
        elif event_type == 'account_move':
            users = settings.notify_accounting_ids
        else:
            users = self.env['res.users']
        for user in users:
            expense.message_post(
                body=f'Notificación automática para {user.name}', partner_ids=[user.partner_id.id])
