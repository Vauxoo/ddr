# -*- coding: utf-8 -*-
from odoo import models, api

class ApprovalApprover(models.Model):
    _inherit = 'approval.approver'

    def write(self, vals):
        res = super(ApprovalApprover, self).write(vals)
        if 'status' in vals:
            # Agrupar por request_id
            requests = self.mapped('request_id')
            for request in requests:
                owner = request.request_owner_id
                if owner and owner.email:
                    template = self.env.ref('approval_notify_owner.mail_template_notify_owner')
                    # Mandar un solo correo por request
                    template.with_context(
                        request=request,
                        approvers=request.approver_ids
                    ).send_mail(request.id, force_send=True)
        return res
