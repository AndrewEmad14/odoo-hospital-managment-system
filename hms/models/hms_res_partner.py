from odoo import models, fields,api
from odoo.exceptions import ValidationError
class ResPartner(models.Model):
    _inherit = 'res.partner'
    vat = fields.Char(string='VAT', required=True)
    related_patient_id = fields.Many2one(
        'hms.patient', 
        string='Related Patient',
        
    )
    @api.constrains('related_patient_id', 'email')
    def _check_unique_patient_email(self):
        for partner in self:
            if partner.related_patient_id and partner.email:
                
              
                domain = [
                    ('id', '!=', partner.id),
                    ('email', '=', partner.email),
                    ('related_patient_id', '!=', False),
                    ('related_patient_id', '!=', partner.related_patient_id.id)
                ]
                
                duplicate = self.search(domain, limit=1)
                
                if duplicate:
                    raise ValidationError((
                        "The email '%s' is already assigned to another customer (%s) "
                        "who is linked to a different patient record."
                    ) % (partner.email, duplicate.name))