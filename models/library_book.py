from odoo import models, fields, api
from odoo.exceptions import ValidationError

class LibraryBook(models.Model):
    _name='library.book'
    _description='Library Book'
    _inherit=['mail.thread']

    name=fields.Char(string='Title', required=True, tracking=True)
    author=fields.Char(string='Author', required=True, tracking=True)
    isbn=fields.Char(string='ISBN', required=True, tracking=True)
    pages=fields.Integer(string='Pages')
    status=fields.Selection([
        ('available', 'Available'),
        ('borrowed', 'Borrowed'),
        ('lost', 'Lost'),
    ], string='Status', default='available', required=True, tracking=True)

    borrow_ids=fields.One2many('library.borrow', 'book_id', string='Borrow History')
    borrow_count=fields.Integer(compute='_compute_borrow_count', string='Times Borrowed')
    _sql_constraints = [
        ('unique_isbn', 'UNIQUE(isbn)', 'ISBN must be unique!'),
        ('positive_pages', 'CHECK(pages > 0)', 'Pages must be positive!'),
    ]

    def _compute_borrow_count(self):
        for rec in self:
            rec.borrow_count = len(rec.borrow_ids)

    def action_mark_lost(self):
        self.write({'status': 'lost'})