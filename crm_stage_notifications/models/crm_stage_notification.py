from odoo import api, fields, models

class CrmStageNotification(models.Model):
    """ Model to configure notifications that should be sent when opportunities reach specific stages """
    _name = 'crm.stage.notification'  # Technical model name
    _description = 'CRM Stage Notification Configuration'  # Human-readable description
    
    # Fields definition:
    name = fields.Char('Name', required=True,
                      help='Identification name for this notification configuration')
    
    stage_id = fields.Many2one(
        'crm.stage',  # Related to CRM stages
        string='Stage', 
        required=True,
        help='When an opportunity reaches this stage, a notification will be sent'
    )
    
    user_ids = fields.Many2many(
        'res.users',  # Related to Odoo users
        string='Users to Notify',
        help='Users who will receive the notification when opportunity reaches the specified stage'
    )
    
    template_id = fields.Many2one(
        'mail.template',  # Related to email templates
        string='Email Template',
        domain=[('model', '=', 'crm.lead')],  # Only show templates for CRM lead model
        default=lambda self: self.env.ref(  # Default template (if exists)
            'crm_stage_notifications.email_template_crm_stage_notification', 
            False
        ),
        required=True,
        help='Email template that will be used for the notification'
    )
    
    active = fields.Boolean(
        default=True,
        help='Enable/disable this notification configuration'
    )