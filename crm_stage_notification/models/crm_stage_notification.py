from odoo import api, fields, models


class CrmStageNotification(models.Model):
	_name = 'crm.stage.notification'
	_description = 'CRM Stage Notification Configuration'
	
	name = fields.Char('Name', required=True)
	stage_id = fields.Many2one('crm.stage', string='Stage', required=True,
	help='When an opportunity reaches this stage,
	a notification will be sent')
	user_ids = fields.Many2many('res.users', string='Users to Notify',
	help='Users who will receive the
	notification')
	template_id = fields.Many2one('mail.template', string='Email Template',
	domain=[('model', '=', 'crm.lead')],
	default=lambda self:
	self.env.ref('crm_stage_notifications.email_template_crm_stage_notification
	', False),
	required=True)
	active = fields.Boolean(default=True)


class CrmStage(models.Model):
	_inherit = 'crm.stage'

	notification_ids = fields.One2many('crm.stage.notification',
	'stage_id', string='Notifications')
	notification_count =
	fields.Integer(compute='_compute_notification_count')
	
	def _compute_notification_count(self):
		for stage in self:
		stage.notification_count = len(stage.notification_ids)
	
	def action_view_notifications(self):
		self.ensure_one()
		return {
		'name': 'Stage Notifications',
		'view_mode': 'tree,form',
		'res_model': 'crm.stage.notification',
		'domain': [('stage_id', '=', self.id)],
		'type': 'ir.actions.act_window',
		'context': {'default_stage_id': self.id},
		}

class CrmLead(models.Model):
	_inherit = 'crm.lead'
	
	@api.model_create_multi
	def create(self, vals_list):
		leads = super(CrmLead, self).create(vals_list)
		for lead in leads:
			self._check_and_send_stage_notification(lead)
		return leads
	
	def write(self, vals):
		result = super(CrmLead, self).write(vals)
		# If stage has changed, check for notifications
		if 'stage_id' in vals:
			for lead in self:
			self._check_and_send_stage_notification(lead)
			return result
		def _check_and_send_stage_notification(self, lead):
			if not lead.stage_id:
			return
		notifications = self.env['crm.stage.notification'].search([
		('stage_id', '=', lead.stage_id.id),
		('active', '=', True)
		])
		for notification in notifications:
			if notification.user_ids:
				for user in notification.user_ids:
					# Send email to each user
					notification.template_id.with_context(
					lang=user.lang
					).send_mail(
					lead.id,
					force_send=True,
					email_values={'recipient_ids': [(6, 0,
					[user.partner_id.id])]}
					)
