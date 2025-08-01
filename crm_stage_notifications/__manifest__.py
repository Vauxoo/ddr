{
    'name': 'CRM Stage Notifications',
    'version': '1.1',
    'summary': 'Send email notifications when opportunities reach specificstages',
    'description': """
        This module allows configuring email notifications that are sent 
        to specific users when opportunities reach designated stages in the
CRM pipeline.
    """,
    'category': 'Sales/CRM',
    'author': 'Santiago Alcalá',
    'website': 'https://github.com/santiagoyeal',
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
