
from odoo import models,fields
from datetime import date


class  TagRecord(models.Model):
    _name = 'hms.tag'
    _description = 'Doctor'
    name = fields.Char(string='Name', required=True)
