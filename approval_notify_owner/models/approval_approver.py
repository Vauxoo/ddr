# -*- coding: utf-8 -*-
from odoo import models, api

class ApprovalApprover(models.Model):
    _inherit = 'approval.approver'

    @api.multi
    def write(self, vals):
        res = super(ApprovalApprover, self).write(vals)
        if 'status' in vals:
            for approver in self:
                request = approver.request_id
                owner = request.request_owner_id
                if owner and owner.email:
                    template = self.env.ref('approval_notify_owner.mail_template_notify_owner')
                    template.with_context(
                        approver_name=approver.user_id.name,
                        approver_status=approver.status,
                        request=request,
                        approvers=request.approver_ids
                    ).send_mail(request.id, force_send=True)
        return res
