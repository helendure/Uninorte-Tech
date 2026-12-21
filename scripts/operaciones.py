from sqlalchemy import delete, select, update
from app.extensions import db
from app.models import (Order, Part, OrderPart, OrderLabor, Budget, Diagnostic, Invoice,
                        InvoiceItem, OrderPayment, InventoryMovement, OrderStatusHistory,
                        QualityControl, Delivery, User)


def remove_order(order_id,actor_id):
    actor=db.session.get(User,actor_id)
    if not actor or not actor.is_admin():
        raise ValueError('La eliminación requiere un administrador.')
    number=db.session.execute(select(Order.order_number).where(Order.id==order_id)).scalar_one_or_none()
    if number is None:
        return False
    consumed=db.session.execute(select(OrderPart.part_id,OrderPart.quantity)
        .join(Budget,OrderPart.budget_id==Budget.id)
        .where(Budget.order_id==order_id,OrderPart.is_consumed.is_(True))).all()
    for part_id,quantity in consumed:
        db.session.execute(update(Part).where(Part.id==part_id)
            .values(stock_quantity=Part.stock_quantity+quantity))
        db.session.add(InventoryMovement(part_id=part_id,quantity=quantity,movement_type='ENTRADA',
            user_id=actor_id,notes=f'Reintegro por eliminación de la orden {number}'))
    db.session.execute(update(InventoryMovement).where(InventoryMovement.order_id==order_id).values(order_id=None))
    invoice_ids=select(Invoice.id).where(Invoice.order_id==order_id)
    budget_ids=select(Budget.id).where(Budget.order_id==order_id)
    db.session.execute(delete(InvoiceItem).where(InvoiceItem.invoice_id.in_(invoice_ids)))
    db.session.execute(delete(Invoice).where(Invoice.order_id==order_id))
    for model in (OrderPayment,QualityControl,Delivery,OrderStatusHistory):
        db.session.execute(delete(model).where(model.order_id==order_id))
    db.session.execute(delete(OrderPart).where(OrderPart.budget_id.in_(budget_ids)))
    db.session.execute(delete(OrderLabor).where(OrderLabor.budget_id.in_(budget_ids)))
    db.session.execute(delete(Budget).where(Budget.order_id==order_id))
    db.session.execute(delete(Diagnostic).where(Diagnostic.order_id==order_id))
    db.session.execute(delete(Order).where(Order.id==order_id))
    db.session.commit()
    return True
