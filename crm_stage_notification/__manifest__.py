{
'name': 'CRM Stage Notifications',
'version': '1.0',
'summary': 'Send email notifications when opportunities reach specific stages',
'description': """
This module allows configuring email notifications that are sent
to specific users when opportunities reach designated stages in the
CRM pipeline.
""",
'category': 'Sales/CRM',
'author': 'S4G',
'website': 'https://www.soluciones4g.com',
'depends': ['crm', 'mail'],
'data': [
'security/ir.model.access.csv',
'views/crm_stage_notification_views.xml',
'views/crm_stage_views.xml',
'data/email_template.xml',
],
'installable': True,
'application': False,
'license': 'LGPL-3',
}
