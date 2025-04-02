# See LICENSE file for full copyright and licensing details.
{
    "name": "Show Hide Send Message Button",
    "version": "1.1",
    "author": "TechUltra Solutions Private Limited",
    "category": "Discuss",
    "company": "TechUltra Solutions Private Limited",
    "website": "https://www.techultrasolutions.com/",
    "summary": "",
    "description": """
        Discuss
        Button
        Hide
        Show
        Send
        Message
        Send Message
    """,
    "depends": ["web", "mail"],
    "data": [
        "security/ir.model.access.csv",
        "views/res_users_view_inherit.xml",
    ],
    "assets": {
        "mail.assets_discuss_public": [
            "show_hide_send_message_button/static/src/js/models/*/*.js",
        ],
        "web.assets_backend": [
            "show_hide_send_message_button/static/src/js/models/*/*.js",
            "show_hide_send_message_button/static/src/xml/*.xml",
        ],
    },
    "images": [
        "static/description/main_screen.gif",
    ],
    "currency": "USD",
    "price": 15.9,
    "application": False,
    "auto_install": False,
    "installable": True,
    "license": "OPL-1",
}
