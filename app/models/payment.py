from app.extensions import db
from app.timeutils import utcnow


class OrderPayment(db.Model):
    __tablename__ = 'order_payments'
    __table_args__ = (db.CheckConstraint('amount > 0', name='positive_payment_amount'),)

    id=db.Column(db.Integer,primary_key=True)
    order_id=db.Column(db.Integer,db.ForeignKey('orders.id',ondelete='RESTRICT'),nullable=False,index=True)
    received_by_id=db.Column(db.Integer,db.ForeignKey('users.id',ondelete='RESTRICT'),nullable=False)
    amount=db.Column(db.Numeric(12,2),nullable=False)
    method=db.Column(db.String(30),nullable=False)
    reference=db.Column(db.String(150))
    notes=db.Column(db.Text)
    request_token=db.Column(db.String(36),unique=True,nullable=False)
    received_at=db.Column(db.DateTime,default=utcnow,nullable=False)

    order=db.relationship('Order',back_populates='payments')
    received_by=db.relationship('User')
