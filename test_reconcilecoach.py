import unittest, subprocess, sys, json
from copy import deepcopy
from reconcilecoach import review, amount

class Tests(unittest.TestCase):
    def setUp(self):
        with open("orders.json") as f: self.orders=json.load(f)
        with open("invoices.json") as f: self.inv=json.load(f)[0]
    def flags(self): return review(self.orders,[self.inv])[0]["flags"]
    def test_match(self): self.assertEqual(self.flags(),[])
    def test_vendor(self):
        self.inv["vendor"]="other"; self.assertIn("vendor_mismatch",self.flags())
    def test_currency(self):
        self.inv["currency"]="AED"; self.assertIn("currency_mismatch",self.flags())
    def test_qty(self):
        self.inv["lines"][0]["qty"]="9"; self.assertIn("quantity_mismatch:PAPER",self.flags())
    def test_price(self):
        self.inv["lines"][0]["unit_price"]="4.00"; self.assertIn("price_mismatch:PAPER",self.flags())
    def test_subtotal(self):
        self.inv["subtotal"]="34"; self.assertIn("subtotal_mismatch",self.flags())
    def test_missing_po(self):
        self.inv["po"]="unknown"; self.assertIn("missing_purchase_order",self.flags())
    def test_missing_line(self):
        self.inv["lines"]=[]; self.assertIn("missing_sku:PAPER",self.flags())
    def test_duplicate_invoice(self):
        second=deepcopy(self.inv); second["id"]="other"
        self.assertIn("duplicate_invoice_number",review(self.orders,[self.inv,second])[1]["flags"])
    def test_decimal(self):
        self.assertEqual(str(amount("0.1")+amount("0.2")),"0.3")
        for v in ["NaN","Infinity","-1",True]:
            with self.assertRaises(ValueError): amount(v)
    def test_cli(self):
        data=json.loads(subprocess.check_output([sys.executable,"reconcilecoach.py","orders.json","invoices.json"]))
        self.assertEqual([r["status"] for r in data],["ready_for_reviewer","escalate"])

if __name__=="__main__": unittest.main()
