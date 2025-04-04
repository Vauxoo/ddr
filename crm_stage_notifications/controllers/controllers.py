# -*- coding: utf-8 -*-
# from odoo import http


# class CrmStageNotifications(http.Controller):
#     @http.route('/crm_stage_notifications/crm_stage_notifications', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/crm_stage_notifications/crm_stage_notifications/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('crm_stage_notifications.listing', {
#             'root': '/crm_stage_notifications/crm_stage_notifications',
#             'objects': http.request.env['crm_stage_notifications.crm_stage_notifications'].search([]),
#         })

#     @http.route('/crm_stage_notifications/crm_stage_notifications/objects/<model("crm_stage_notifications.crm_stage_notifications"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('crm_stage_notifications.object', {
#             'object': obj
#         })

