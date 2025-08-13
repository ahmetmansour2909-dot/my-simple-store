# features: coupons + tax (business rules) • typing/constants
from typing import Dict, Tuple, List

TAX_RATE = 0.18
DISCOUNTS = {"SAVE10": 0.10, "VIP5": 0.05}

def compute_bill(cart: Dict[str, int], price_lookup: Dict[str, float], coupon: str | None = None):
    subtotal = 0.0
    lines: List[Tuple[str, int, float, float]] = []
    for sku, qty in cart.items():
        unit = price_lookup[sku]
        line_total = unit * qty
        lines.append((sku, qty, unit, line_total))
        subtotal += line_total
    code = (coupon or "").upper()
    disc_rate = DISCOUNTS.get(code, 0.0)
    disc_amt = subtotal * disc_rate
    taxable = subtotal - disc_amt
    tax = taxable * TAX_RATE
    total = taxable + tax
    return {
        "lines": lines,
        "subtotal": round(subtotal, 2),
        "discount_rate": disc_rate,
        "discount_amount": round(disc_amt, 2),
        "tax": round(tax, 2),
        "total": round(total, 2),
    }
