from odoo import api, fields, models

class CrmLead(models.Model):
    _inherit = 'crm.lead'  # Extends the existing CRM Lead model
    
    @api.model_create_multi
    def create(self, vals_list):
        """ Override the create method to check for stage notifications when new leads are created """
        # First create the leads using the parent class's method
        leads = super(CrmLead, self).create(vals_list)
        # For each newly created lead, check if we need to send stage notifications
        for lead in leads:
            self._check_and_send_stage_notification(lead)
        return leads
    
    def write(self, vals):
        """ Override the write method to check for stage notifications when leads are updated """
        # First update the leads using the parent class's method
        result = super(CrmLead, self).write(vals)
        # If the stage was changed in this update, check for notifications
        if 'stage_id' in vals:
            for lead in self:
                self._check_and_send_stage_notification(lead)
        return result
    
    def _check_and_send_stage_notification(self, lead):
        """ 
        Check if there are any notifications configured for the lead's current stage
        and send them to the appropriate users
        """
        # Skip if lead has no stage assigned
        if not lead.stage_id:
            return
            
        # Find all active notifications configured for this stage
        notifications = self.env['crm.stage.notification'].search([
            ('stage_id', '=', lead.stage_id.id),  # Notification is for this stage
            ('active', '=', True)                # Notification is active
        ])
        
        # Process each found notification
        for notification in notifications:
            # If notification has specific users assigned
            if notification.user_ids:
                # Send email to each user
                for user in notification.user_ids:
                    notification.template_id.with_context(
                        lang=user.lang  # Use the user's preferred language
                    ).send_mail(
                        lead.id,  # The lead record to use as email context
                        force_send=True,  # Send immediately (don't queue)
                        email_values={
                            'recipient_ids': [(6, 0, [user.partner_id.id])]  # Set recipient
                        }
                    )