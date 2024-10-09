# -*- coding: utf-8 -*-
# Part of UpriseCode. See LICENSE file for full copyright and licensing details.
import math
import re
import datetime
from odoo import api, fields, models, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    executive_number = fields.Integer('Executive number')


class crmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string="Projects", copy=False)
    project_count = fields.Integer(string='Projects count', compute="compute_projects_count", store=True, copy=False)
    project_type = fields.Selection([
        ('A', 'Project Engineering'),
        ('B', 'Supply, no Engineering required'),
    ], string="Project Type")
    date_sequence = fields.Date(
        string='Fecha de creacion secuencia',
        default=fields.Date.context_today,
    )

    def get_project_sequence(self):
        Project = self.env['project.project']
        self._cr.execute("SELECT MAX(project_sequence) FROM %s " % Project._table)
        max_sequence = self._cr.fetchone()[0]
        if max_sequence is None:
            return 1
        return max_sequence + 1

    def create_project(self):
        """ Create a new project. Its name is a combination of lead´s name and client"""
        ean = str(self.get_project_sequence())
        ean = re.sub("[A-Za-z]", "0", ean)
        ean = re.sub("[^0-9]", "", ean)
        ean = ean[:3]
        if len(ean) < 3:
            ean = ean + '0' * (3 - len(ean))
        eancode = ean
        if len(eancode) != 3:
            return -1
        oddsum = 0
        evensum = 0
        eanvalue = eancode
        reversevalue = eanvalue[::-1]
        finalean = reversevalue[1:]
        for i in range(len(finalean)):
            if i % 2 == 0:
                oddsum += int(finalean[i])
            else:
                evensum += int(finalean[i])
        total = (oddsum * 3) + evensum
        check = int(10 - math.ceil(total % 10.0)) % 10
        barcode = ean[:-1]+str(check)
        x = datetime.datetime.now()
        sequence = str(self.project_type)+str(x.strftime('%y'))+str(self.user_id.executive_number)+str(barcode)
        new_project = self.env['project.project'].create({
            'name': sequence,
            'project_sequence': self.get_project_sequence(),
            'partner_id': self.partner_id.id,
            'allow_billable': True if self.partner_id else False,
            'is_favorite': False,
        })
        self.project_id += new_project

    def action_show_lead_project(self):
        """ Return a list with all lead projects"""
        return {
            "name": _("Projects"),
            "type": "ir.actions.act_window",
            "res_model": "project.project",
            "view_mode": "tree,form",
            "domain": [('id', 'in', self.project_id.id)],
        }

    @api.depends('project_id')
    def compute_projects_count(self):
        """ Compute projects quantity"""
        for record in self:
            record.project_count = len(record.project_id)