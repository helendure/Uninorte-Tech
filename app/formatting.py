from decimal import Decimal


def guaranies(value):
    amount=Decimal(value or 0)
    digits=0 if amount==amount.to_integral_value() else 2
    return f'{amount:,.{digits}f}'.translate(str.maketrans({',':'.', '.':','}))
