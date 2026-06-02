
from odoo import models,fields
from datetime import date


class DepartmentRecord(models.Model):
    _name = 'hms.department'
    _description = 'Medical Department'
    
    name = fields.Char(string='Name', required=True)
    capacity = fields.Integer(string='capacity')
    is_opened = fields.Boolean(string='opened', default=True)


    


