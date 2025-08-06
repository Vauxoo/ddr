from odoo import models

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    def _check_and_send_stage_notification(self, lead):
        """
        Override para personalizar el asunto del correo de notificación de etapa.
        """
        if not lead.stage_id:
            return

        notifications = self.env['crm.stage.notification'].search([
            ('stage_id', '=', lead.stage_id.id),
            ('active', '=', True)
        ])

        for notification in notifications:
            users_to_notify = set()
            for user in notification.user_ids:
                if user:
                    users_to_notify.add(user)
            if lead.user_id:
                users_to_notify.add(lead.user_id)
            ingeniero = getattr(lead, 'x_studio_ingeniero_asignado', False)
            if ingeniero:
                users_to_notify.add(ingeniero)
            partner_ids = [user.partner_id.id for user in users_to_notify if user.partner_id]
            template = notification.template_id
            if template and partner_ids:
                lang = users_to_notify and next(iter(users_to_notify)).lang or lead.env.user.lang
                email_to = ','.join([user.partner_id.email for user in users_to_notify if user.partner_id and user.partner_id.email])
                # Construir el nuevo subject
                stage_name = lead.stage_id.name or ''
                project_number = getattr(lead, 'x_studio_numero_de_proyecto', '')
                client_name = lead.partner_id.name if lead.partner_id else ''
                opportunity_name = lead.name or ''
                custom_subject = f"{stage_name} {project_number} {client_name} {opportunity_name}".strip()
                template.with_context(lang=lang).send_mail(
                    lead.id,
                    force_send=True,
                    email_values={
                        'email_to': email_to,
                        'subject': custom_subject
                    }
                )
                message_body = template.body_html if template.body_html else template.body
                lead.message_post(
                    body=message_body,
                    partner_ids=partner_ids,
                    message_type='notification',
                    subtype_xmlid='mail.mt_note'
                )
