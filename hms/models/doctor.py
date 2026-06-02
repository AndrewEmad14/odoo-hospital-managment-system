
from odoo import models,fields
from datetime import date


class DoctorRecord(models.Model):
    _name = 'hms.doctor'
    _description = 'Doctor'
    _rec_name = 'first_name'
    first_name = fields.Char(string='First Name', required=True)
    last_name = fields.Char(string='Last Name', required=True)
    image = fields.Binary(string='Doctor Image')
    department_id= fields.Many2one(
        'hms.department',
        string='department'
    )
    tag_ids = fields.Many2many(
        'hms.tag',
        string='tag'
    )
   