"""Aggregate Olist order items into per-order totals and produce a processed CSV.

Produces: data/processed/orders_processed.csv with fields:
- all original order columns (from staging/orders.csv)
- item_count: number of items
- total_amount: sum of price per order (float)

This script is defensive and uses CSV module so it runs without extra deps.
"""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]
STAGING = ROOT / 'data' / 'staging'
PROCESSED = ROOT / 'data' / 'processed'
PROCESSED.mkdir(parents=True, exist_ok=True)

# Prefer the Olist orders dataset filename when available (brazilian dataset)
olist_orders = list(STAGING.glob('olist_orders*.csv'))
if olist_orders:
    orders_path = olist_orders[0]
else:
    orders_path = STAGING / 'orders.csv'
# order items filename may vary; look for a file starting with olist_order_items
order_items_candidates = list(STAGING.glob('olist_order_items*.csv')) + list(STAGING.glob('order_items*.csv'))
if order_items_candidates:
    order_items_path = order_items_candidates[0]
else:
    # also check Downloads folder as fallback
    dl = Path.home() / 'Downloads' / 'brazilian dataset'
    items = list(dl.glob('olist_order_items*.csv')) + list(dl.glob('order_items*.csv'))
    if items:
        order_items_path = items[0]
    else:
        raise SystemExit(f'order_items CSV not found in staging or Downloads ({STAGING}, {dl})')

print('Using orders:', orders_path)
print('Using order items:', order_items_path)

# Read orders into dict by order_id
orders = {}
with orders_path.open(newline='', encoding='utf-8') as fh:
    reader = csv.DictReader(fh)
    orders_fieldnames = reader.fieldnames or []
    for r in reader:
        orders[r['order_id']] = dict(r)

# Aggregate items
totals = {}
counts = {}
with order_items_path.open(newline='', encoding='utf-8') as fh:
    reader = csv.DictReader(fh)
    for r in reader:
        oid = r.get('order_id')
        if not oid:
            continue
        # price column may be 'price' or 'item_price'
        price_s = r.get('price') or r.get('item_price') or r.get('unit_price') or '0'
        qty_s = r.get('quantity') or r.get('order_item_id') or '1'
        try:
            price = float(price_s) if price_s not in (None, '') else 0.0
        except Exception:
            price = 0.0
        try:
            qty = int(float(qty_s)) if qty_s not in (None, '') else 1
        except Exception:
            qty = 1
        totals[oid] = totals.get(oid, 0.0) + price * qty
        counts[oid] = counts.get(oid, 0) + qty

# Compose processed rows
out_path = PROCESSED / 'orders_processed.csv'
fieldnames = list(dict.fromkeys(list(orders_fieldnames) + ['item_count', 'total_amount']))
with out_path.open('w', newline='', encoding='utf-8') as fh:
    writer = csv.DictWriter(fh, fieldnames=fieldnames)
    writer.writeheader()
    for oid, o in orders.items():
        row = dict(o)
        row['item_count'] = counts.get(oid, 0)
        row['total_amount'] = f"{totals.get(oid, 0.0):.2f}"
        writer.writerow(row)

print('Wrote', out_path, 'rows=', len(orders))
