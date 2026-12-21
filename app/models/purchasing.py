from app.extensions import db
from app.timeutils import utcnow


class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    document_number = db.Column(db.String(30), unique=True)
    contact = db.Column(db.String(150))
    phone = db.Column(db.String(30))
    email = db.Column(db.String(150))
    address = db.Column(db.String(250))
    notes = db.Column(db.Text)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class SupplierQuote(db.Model):
    __tablename__ = 'supplier_quotes'
    __table_args__ = (db.UniqueConstraint('supplier_id', 'part_id'),)
    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    part_id = db.Column(db.Integer, db.ForeignKey('parts.id'), nullable=False)
    unit_cost = db.Column(db.Numeric(12, 2), nullable=False)
    quoted_on = db.Column(db.Date, nullable=False)
    valid_until = db.Column(db.Date)
    delivery_days = db.Column(db.Integer, nullable=False, default=0)
    notes = db.Column(db.Text)
    updated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    supplier = db.relationship('Supplier')
    part = db.relationship('Part')


class PartPriceHistory(db.Model):
    __tablename__ = 'part_price_history'
    id = db.Column(db.Integer, primary_key=True)
    part_id = db.Column(db.Integer, db.ForeignKey('parts.id'), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    old_cost = db.Column(db.Numeric(12, 2), nullable=False)
    new_cost = db.Column(db.Numeric(12, 2), nullable=False)
    old_sale = db.Column(db.Numeric(12, 2), nullable=False)
    new_sale = db.Column(db.Numeric(12, 2), nullable=False)
    changed_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    reason = db.Column(db.String(250), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    part = db.relationship('Part')
    supplier = db.relationship('Supplier')
    user = db.relationship('User')
