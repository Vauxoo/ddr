# Copyright 2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "Sale Extra Margin Display Amount",
    "summary": """
        This addon intends to display the amount of the margin computed on
        sale_order_line and sale_order level""",
    "version": "17.0.1.1.0",
    "license": "LGPL-3",
    "depends": ["sale_management"],
    "data": [
        "views/sale_view.xml",
    ],
    'installable': True,
    'application': False,
}