{
    "name": "DDR - Notificaciones y Personalización de Gastos",
    "version": "1.0",
    "depends": ["hr_expense"],
    "author": "Santiago Alcalá",
    "website": "https://github.com/santiagoyeal",
    "data": [
        "security/ir.model.access.csv",  # Agregado para incluir permisos
        "views/hr_expense_views.xml",
        "views/notification_settings_views.xml"
    ],
    "installable": True,
    "application": False,
    "auto_install": False
}
