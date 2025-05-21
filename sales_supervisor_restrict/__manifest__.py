# -*- coding: utf-8 -*-
{
    'name': 'Restricción de Confirmación de Cotizaciones',
    'version': '1.0',
    'summary': 'Restringe la visibilidad del botón confirmar en cotizaciones a supervisores de ventas',
    'description': """
        Este módulo crea un nuevo grupo de seguridad 'Supervisores de Ventas' y restringe
        la visibilidad del botón de confirmación en las cotizaciones solo a miembros de este grupo.
    """,
    'category': 'Sales',
    'author': 'Tu Nombre',
    'website': 'https://www.tuempresa.com',
    'license': 'LGPL-3',
    'depends': ['sale_management','base', 'sale'],
    'data': [
        'security/security_groups.xml',
        # 'security/ir.model.access.csv',
        'views/sale_order_view.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}