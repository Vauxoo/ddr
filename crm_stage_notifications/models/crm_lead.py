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
        and send them to the appropriate users, including the lead's vendor and assigned engineer
        """
        if not lead.stage_id:
            return

        notifications = self.env['crm.stage.notification'].search([
            ('stage_id', '=', lead.stage_id.id),
            ('active', '=', True)
        ])

        for notification in notifications:
            users_to_notify = set()

            # Usuarios asignados manualmente a la notificación
            for user in notification.user_ids:
                if user:
                    users_to_notify.add(user)

            # Vendedor asignado
            if lead.user_id:
                users_to_notify.add(lead.user_id)

            # Ingeniero asignado
            ingeniero = getattr(lead, 'x_studio_ingeniero_asignado', False)
            if ingeniero:
                users_to_notify.add(ingeniero)

            # Obtener todos los partner_id válidos
            partner_ids = [user.partner_id.id for user in users_to_notify if user.partner_id]

            # Enviar correo usando la plantilla de esta notificación, solo si hay destinatarios
            template = notification.template_id
            if template and partner_ids:
                lang = users_to_notify and next(iter(users_to_notify)).lang or lead.env.user.lang
                # Obtener los emails de los partners
                email_to = ','.join([user.partner_id.email for user in users_to_notify if user.partner_id and user.partner_id.email])
                # Buscar el usuario Administrator
                admin_user = self.env['res.users'].search([('login', '=', 'Administrator')], limit=1)
                admin_email = admin_user.partner_id.email if admin_user and admin_user.partner_id and admin_user.partner_id.email else False
                # Construir el nuevo subject
                stage_name = lead.stage_id.name or ''
                project_number = getattr(lead, 'x_studio_numero_de_proyecto', '')
                client_name = lead.partner_id.name if lead.partner_id else ''
                opportunity_name = lead.name or ''
                custom_subject = f"{stage_name} {project_number} {client_name} {opportunity_name}".strip()
                email_values = {'email_to': email_to, 'subject': custom_subject}
                if admin_email:
                    email_values['email_bcc'] = admin_email
                template.with_context(lang=lang).send_mail(
                    lead.id,
                    force_send=True,
                    email_values=email_values
                )
                # Mostrar en el chatter el asunto personalizado y el cuerpo de la plantilla, reemplazando variables básicas
                message_body = template.body_html or template.body or ''
                # Reemplazo manual de variables comunes
                message_body = message_body.replace('${object.name}', opportunity_name)
                message_body = message_body.replace('${object.partner_id.name}', client_name)
                message_body = message_body.replace('${object.stage_id.name}', stage_name)
                message_body = message_body.replace('${object.x_studio_numero_de_proyecto}', project_number)
                # Mostrar el asunto personalizado arriba en negritas
                chatter_message = f"<b>{custom_subject}</b><br/><br/>{message_body}"
                lead.message_post(
                    body=chatter_message,
                    partner_ids=partner_ids,
                    message_type='notification',
                    subtype_xmlid='mail.mt_note'
                )