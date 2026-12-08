"""Explain invoice-to-purchase-order mismatches; never approve or pay."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

def amount(v):
    if isinstance(v, bool):
        raise ValueError("invalid amount")
    try:
        d = Decimal(str(v))
    except InvalidOperation as e:
        raise ValueError("invalid amount") from e
    if not d.is_finite() or d < 0:
        raise ValueError("invalid amount")
    return d

def unique(items, key):
    result = {}
    for row in items:
        value = row[key]
        if not isinstance(value, str) or not value.strip() or value in result:
            raise ValueError("missing or duplicate " + key)
        result[value] = row
    return result

def review(orders, invoices):
    lookup = unique(orders, "id")
    unique(invoices, "id")
    seen = set()
    reports = []
    for inv in invoices:
        flags = []
        order = lookup.get(inv["po"])
        ref = (inv["vendor"], inv["invoice_number"])
        if ref in seen:
            flags.append("duplicate_invoice_number")
        seen.add(ref)
        checks = []
        if not order:
            flags.append("missing_purchase_order")
        else:
            if inv["vendor"] != order["vendor"]:
                flags.append("vendor_mismatch")
            if inv["currency"] != order["currency"]:
                flags.append("currency_mismatch")
            expected = unique(order["lines"], "sku")
            actual = unique(inv["lines"], "sku")
            for sku, line in actual.items():
                qty, price = amount(line["qty"]), amount(line["unit_price"])
                if sku not in expected:
                    flags.append("unexpected_sku:" + sku)
                    continue
                target = expected[sku]
                oq, op = amount(target["qty"]), amount(target["unit_price"])
                if qty != oq:
                    flags.append("quantity_mismatch:" + sku)
                if price != op:
                    flags.append("price_mismatch:" + sku)
                checks.append({"sku":sku,"invoice":str(qty*price),
                               "order":str(oq*op)})
            for sku in sorted(expected.keys()-actual.keys()):
                flags.append("missing_sku:" + sku)
            total = sum((amount(row["qty"])*amount(row["unit_price"])
                         for row in actual.values()), Decimal("0"))
            if total != amount(inv["subtotal"]):
                flags.append("subtotal_mismatch")
        reports.append({"invoice":inv["id"],"purchase_order":inv["po"],
                        "status":"escalate" if flags else "ready_for_reviewer",
                        "flags":flags,"checks":checks,
                        "next_step":"Ask supervisor to resolve exceptions" if flags
                        else "Send to qualified reviewer; no payment authorization"})
    return reports

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("orders",type=Path)
    parser.add_argument("invoices",type=Path)
    args=parser.parse_args()
    try:
        print(json.dumps(review(json.loads(args.orders.read_text()),
                                json.loads(args.invoices.read_text())),indent=2))
    except (ValueError, KeyError, TypeError, OSError) as err:
        parser.error(str(err))
if __name__=="__main__":
    main()
