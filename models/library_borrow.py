from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LibraryBorrow(models.Model):
    _name = 'library.borrow'
    _description = 'Borrow Record'
    _inherit = ['mail.thread']

    book_id = fields.Many2one('library.book', string='Book', required=True, tracking=True)
    borrower = fields.Char(string='Borrower Name', required=True, tracking=True)
    borrow_date = fields.Date(string='Borrow Date', default=fields.Date.today, required=True)
    return_date = fields.Date(string='Return Date')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('borrowed', 'Borrowed'),
        ('returned', 'Returned'),
    ], string='Status', default='draft', required=True, tracking=True)

    @api.constrains('return_date', 'borrow_date')
    def _check_dates(self):
        for rec in self:
            if rec.return_date and rec.return_date < rec.borrow_date:
                raise ValidationError("Return date can't be before borrow date!")

    @api.constrains('book_id', 'state')
    def _check_book_available(self):
        for rec in self:
            if rec.state == 'borrowed':
                existing = self.search([
                    ('book_id', '=', rec.book_id.id),
                    ('state', '=', 'borrowed'),
                    ('id', '!=', rec.id),
                ])
                if existing:
                    raise ValidationError(f"'{rec.book_id.name}' is already borrowed!")

    def action_borrow(self):
        for rec in self:
            rec.write({'state': 'borrowed'})
            rec.book_id.write({'status': 'borrowed'})

    def action_return(self):
        for rec in self:
            rec.write({
                'state': 'returned',
                'return_date': fields.Date.today(),
            })
            rec.book_id.write({'status': 'available'})