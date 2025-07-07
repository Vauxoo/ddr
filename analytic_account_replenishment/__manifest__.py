{
    'name': 'Integración de Cuenta Analítica en Reabastecimiento',
    'version': '1.0',
    'summary': 'Integra la cuenta analítica desde CRM hasta órdenes de compra',
    'description': """
        Este módulo permite llevar la cuenta analítica (proyecto) desde las oportunidades del CRM
        hasta las órdenes de compra generadas en el proceso de reabastecimiento.
    """,
    'author': 'Santiago Alcalá',
    'website': 'https://github.com/santiagoyeal',
    'depends': [
        'crm',
        'sale',
        'purchase',
        'stock',
        'analytic',
    ],
    'data': [
        'views/crm_lead_views.xml',
        'views/sale_order_views.xml',
        'views/stock_warehouse_orderpoint_views.xml',
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}