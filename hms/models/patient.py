
import re

from odoo import models,fields,api
from datetime import date
from odoo.exceptions import ValidationError

class PatientLogs(models.Model):
    _name = 'hms.patient.logs'
    _description = 'Patient Logs'
    
    patient_id = fields.Many2one('hms.patient', string='Patient')
    log_date = fields.Datetime(string='Log Date', default=fields.Datetime.now)
    log_description = fields.Text(string='Log Description')

class PatientRecord(models.Model):
    _name = 'hms.patient'
    _description = 'Patient Medical Record'
    _rec_name = 'first_name'
    
    first_name = fields.Char(string='First Name', required=True)
    last_name = fields.Char(string='Last Name', required=True)
    email = fields.Char(string='Email')
    address = fields.Text(string='Address')
    
    
    birth_date = fields.Date(string='Birth Date')
    age = fields.Integer(string='Age' ,compute='_compute_age', store=True)
    
    
    history = fields.Html(string='History')
    
    cr_ratio = fields.Float(string='CR Ratio', digits=(4, 2))
    image = fields.Binary(string='Patient Image')
    

    blood_type = fields.Selection([
        ('a_positive', 'A+'),
        ('a_negative', 'A-'),
        ('b_positive', 'B+'),
        ('b_negative', 'B-'),
        ('ab_positive', 'AB+'),
        ('ab_negative', 'AB-'),
        ('o_positive', 'O+'),
        ('o_negative', 'O-')
    ], string='Blood Type')
    
    pcr = fields.Boolean(string='PCR Test Completed', default=False)
    osd_2 = fields.Boolean(string='OSD 2 Status', default=False)
    hms = fields.Boolean(string='HMS Enrolled', default=False)
    state = fields.Selection([
        ('undetermined', 'Undetermined'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('serious', 'Serious')
    ], string='Status', default='undetermined', required=True)
    doctor_ids= fields.Many2many(
        'hms.doctor',
        string='Doctor'
    )
    department_id = fields.Many2one(
        'hms.department', 
        string='department'
    )
    department_capacity = fields.Integer(
        string='Department Capacity',
        related='department_id.capacity',
        readonly=True
    )
    state_logs = fields.One2many(
        'hms.patient.logs',
        'patient_id',
        string='State Change Logs'
    )
    @api.onchange('age')
    def _onchange_age(self):
        """adjust attributes based on age"""
        for record in self:
            if record.age and record.age <30:
                record.pcr = True
                return {
                    'warning': {
                        'title': ('Warning!'),
                        'message':('PCR has been checked'),
                    
                    }
                }
            else:
                record.pcr = False

    @api.onchange('state')
    def _onchange_state(self):
        """log state changes"""
        for record in self:
            self.env['hms.patient.logs'].create({
                'patient_id': record._origin.id,
                'log_description': f'Status changed to {record.state}'
            })
       
    @api.constrains('pcr', 'cr_ratio')
    def _check_cr_ratio(self):
        for record in self:
            if record.pcr and record.cr_ratio == 0.00:
                raise ValidationError("CR Ratio cannot be 0.00 when PCR Test is completed.")
            
    @api.constrains('email')
    def _check_email(self):
        email_regex = r"^\S+@\S+\.\S+$"
        
        emails_to_check = []
        for record in self:
            if not record.email:
                continue  
                
            if not re.match(email_regex, record.email):
                raise ValidationError(("Invalid email format."))
                
            emails_to_check.append(record.email)

        if not emails_to_check:
            return

        existing_records = self.search([
            ('email', 'in', emails_to_check),
            ('id', 'not in', self.ids)
        ])
        
        # 3. Raise an error if a duplicate exists anywhere in the batch
        if existing_records:
            raise ValidationError(("Email must be unique. This email is already used by another patient."))
    @api.depends('birth_date')
    def _compute_age(self):
        today = date.today()
        for rec in self:
            if rec.birth_date:
                rec.age = today.year - rec.birth_date.year - (
                    (today.month, today.day) < (rec.birth_date.month, rec.birth_date.day)
                )
            else:
                rec.age = 0



