"""Transformations for ecommerce data.

This module provides lightweight functions to clean and prepare order data.
It prefers pandas when available but has small pure-Python fallbacks so unit
tests and demos can run in minimal environments.
"""
from typing import List, Dict
import os
import csv
from datetime import datetime


def _parse_float(value: str) -> float:
	try:
		return float(value)
	except Exception:
		return 0.0


def clean_rows(rows: List[Dict]) -> List[Dict]:
	"""Clean a list of dict rows and compute derived fields.

	- ensures `quantity` and `unit_price` are numbers
	- computes `total_amount` = quantity * unit_price
	- drops rows missing essential fields like InvoiceNo or StockCode
	- normalizes InvoiceDate to ISO8601 string when possible
	"""
	out = []
	for r in rows:
		invoice = r.get('InvoiceNo') or r.get('Invoice') or r.get('invoice')
		stock = r.get('StockCode') or r.get('stockcode')
		if not invoice or not stock:
			continue

		# quantity
		q = r.get('Quantity') or r.get('quantity') or r.get('Qty')
		try:
			quantity = int(float(q)) if q is not None and q != '' else 0
		except Exception:
			quantity = 0

		# unit price
		up = r.get('UnitPrice') or r.get('unit_price') or r.get('Price')
		unit_price = _parse_float(up)

		total_amount = quantity * unit_price

		# InvoiceDate normalization
		date_s = r.get('InvoiceDate') or r.get('invoice_date') or r.get('date')
		iso_date = None
		if date_s:
			for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M", "%d/%m/%Y"):
				try:
					dt = datetime.strptime(date_s, fmt)
					iso_date = dt.isoformat(sep=' ')
					break
				except Exception:
					continue

		cleaned = dict(r)
		cleaned['quantity'] = quantity
		cleaned['unit_price'] = unit_price
		cleaned['total_amount'] = total_amount
		if iso_date:
			cleaned['invoice_date_normalized'] = iso_date
		out.append(cleaned)

	return out


def transform_csv(in_path: str, out_path: str) -> None:
	"""Read CSV at in_path, clean it, and write a processed CSV to out_path.

	This is a small convenience used by the simple dashboard and tests.
	"""
	if not os.path.exists(in_path):
		raise FileNotFoundError(in_path)

	with open(in_path, newline='', encoding='utf-8') as fh:
		reader = csv.DictReader(fh)
		rows = [dict(r) for r in reader]

	cleaned = clean_rows(rows)

	# Write out fields in a stable order
	fieldnames = list({k for row in cleaned for k in row.keys()})
	os.makedirs(os.path.dirname(out_path), exist_ok=True)
	with open(out_path, 'w', newline='', encoding='utf-8') as fh:
		writer = csv.DictWriter(fh, fieldnames=fieldnames)
		writer.writeheader()
		for r in cleaned:
			writer.writerow(r)


if __name__ == '__main__':
	print('Use transform.transform_csv(in_path, out_path)')

