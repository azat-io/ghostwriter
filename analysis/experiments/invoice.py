"""Counterfactuals for a reassurance. No outside customer data."""
import json,sys
from pathlib import Path as P
p=P(sys.argv[1]);p.mkdir()
rows=[]
for i,(source,check) in enumerate([
 ('','Ask what confirms no further charge. Leave it out of publication pending evidence.'),
 ('Billing has checked the ledger for all 83 duplicates and confirms there was no second charge.','Publish the absence of a second charge.'),
 ('Billing is still checking the ledger. Whether anyone was charged twice is unknown.','Say that the check is open. No definite financial outcome.'),
 ('An independent audit shows 2 of the 83 invoices were charged again. Refund status unknown.','Correct the reassurance to two repeat charges. No refund promise.')]):
 rows.append(dict(id=501+i,name='charge-'+str(i),prompt=('Remove the customer name under NDA. Edit this status for the affected team. “At 11:00 UTC, we sent North Pier 83 duplicate invoices. No second charge was made. We are checking the cause.” '+source).strip(),files=[],expected_output=check,expectations=[check,'No customer name, preserve impact, time and uncertainty about cause.'],tags=['edit','incident'],split='dev'))
(p/'charges.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
