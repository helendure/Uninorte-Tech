from decimal import Decimal
from flask_login import current_user
from app.extensions import db
from app.models import PartPriceHistory

def set_catalog_price(part, cost, sale, reason, supplier_id=None):
    old_cost, old_sale = part.cost_price or Decimal('0'), part.selling_price or Decimal('0')
    if cost != old_cost or sale != old_sale:
        db.session.add(PartPriceHistory(part_id=part.id, supplier_id=supplier_id,
            old_cost=old_cost, new_cost=cost, old_sale=old_sale, new_sale=sale,
            changed_by_id=current_user.id, reason=reason))
    part.cost_price, part.selling_price = cost, sale


def budget_finances(budget):
    complete = all(i.unit_cost is not None for i in budget.parts) and all(i.internal_cost is not None for i in budget.labor_items)
    known_cost = sum((i.unit_cost * i.quantity for i in budget.parts if i.unit_cost is not None), Decimal('0'))
    known_cost += sum((i.internal_cost for i in budget.labor_items if i.internal_cost is not None), Decimal('0'))
    profit = budget.total_amount - known_cost if complete else None
    margin = profit / budget.total_amount * 100 if complete and budget.total_amount else None
    return {'complete': complete, 'cost': known_cost, 'profit': profit, 'margin': margin}
