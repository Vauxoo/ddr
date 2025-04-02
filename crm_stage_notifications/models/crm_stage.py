from odoo import api, fields, models

class CrmStage(models.Model):
    """ Extends CRM Stage model to add notification capabilities """
    _inherit = 'crm.stage'  # Extends the existing CRM Stage model
    
    # Fields definition:
    notification_ids = fields.One2many(
        'crm.stage.notification',  # Related model
        'stage_id',                # Inverse field in the related model
        string='Notifications',    # Field label
        help='List of notifications configured for this stage'
    )
    
    notification_count = fields.Integer(
        compute='_compute_notification_count',  # Computed field
        string='Notification Count',
        help='Number of notifications configured for this stage'
    )
    
    def _compute_notification_count(self):
        """ Compute method to count notifications for each stage """
        for stage in self:
            # Set count to the number of linked notifications
            stage.notification_count = len(stage.notification_ids)
    
    def action_view_notifications(self):
        """ Action to view notifications for this specific stage """
        self.ensure_one()  # Ensure this is called on a single record
        
        # Return window action configuration
        return {
            'name': 'Stage Notifications',  # Window title
            'view_mode': 'tree,form',       # Display modes (list view and form view)
            'res_model': 'crm.stage.notification',  # Model to display
            'domain': [('stage_id', '=', self.id)],  # Filter for current stage
            'type': 'ir.actions.act_window',  # Action type
            'context': {
                'default_stage_id': self.id  # Default value for new records
            },
        }