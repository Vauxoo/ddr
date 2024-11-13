# -*- coding: utf-8 -*-
# Part of UpriseCode. See LICENSE file for full copyright and licensing details.
import math
import re
import datetime
from odoo import api, fields, models, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    executive_number = fields.Char('Executive number')


class crmLead(models.Model):
    _inherit = 'crm.lead'

    project_id = fields.Many2one('project.project', string="Proyecto", copy=False)
    project_count = fields.Integer(string='Projects count', compute="compute_projects_count", store=True, copy=False)
    project_type = fields.Selection([
        ('A', 'Proyecto de Ingeniería'),
        ('B', 'Suministros, no requiere ingeniería'),
    ], string="Tipo de Proyecto")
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

    def add_zeros(self, number, digit_count):
        # Convert the number to a string
        number_str = str(number)
        # Check if the number has fewer digits than the desired count
        if len(number_str) < digit_count:
            # Add the zeros using format
            number_str = '{:0>{}}'.format(number_str, digit_count)
        return number_str

    def create_project(self):
        """ Create a new project. Its name is a combination of lead´s name and client"""
        barcode = self.add_zeros(self.get_project_sequence(), 3)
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
        self.name = sequence

    def action_show_lead_project(self):
        """ Return a list with all lead projects"""
        return {
            "name": _("Projects"),
            "type": "ir.actions.act_window",
            "res_model": "project.project",
            "view_mode": "tree,form",
            "domain": [('id', '=', self.project_id.id)],
        }

    @api.depends('project_id')
    def compute_projects_count(self):
        """ Compute projects quantity"""
        for record in self:
            record.project_count = len(record.project_id)