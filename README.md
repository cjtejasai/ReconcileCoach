# ReconcileCoach
A coaching tool for junior accounts-payable staff: compare purchase orders with invoices, explain discrepancies, and create a review queue instead of relying on expert memory.

## Demo
Python 3.10+, standard library, offline.
```sh
python reconcilecoach.py orders.json invoices.json
python -m unittest -v
```
One fictional invoice matches and another has an unexpected price. The JSON output shows evidence and an appropriate escalation. Nothing is posted, approved or paid.

## YC connection
Independent MVP addressing **The $15-an-Hour Expert**, Winter 2027, Brad Flora: https://www.ycombinator.com/rfs/ . The aim is to help workers learn a specialist workflow with transparent checks and supervision, not replace certified accountants or define wages. The SBA identifies bookkeeping and business automation as distinct from professional accounting expertise: https://www.sba.gov/counseling/manage-your-business/ .

## Limits
Two-way matching only, full-order invoices only. No OCR, receipt matching, tax, partial invoices, cross-run duplicate detection, accounting treatment, real customer data or payment initiation. Rule-based coaching, not an LLM. Human reviewer required.
