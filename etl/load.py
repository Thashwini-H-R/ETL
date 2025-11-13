"""Loading helpers for ecommerce ETL.

This module provides a light-weight CSV fallback and an optional Postgres
loader that uses SQLAlchemy when available. The code is defensive so it will
work in minimal environments (writing processed CSVs) and in full environments
that have a database configured.
"""
from typing import List, Dict
import os
import csv


def save_to_csv(rows: List[Dict], out_path: str) -> None:
	"""Save cleaned rows to a CSV file (creates directory if needed)."""
	if not rows:
		os.makedirs(os.path.dirname(out_path), exist_ok=True)
		# write an empty file with no rows
		with open(out_path, 'w', newline='', encoding='utf-8') as fh:
			fh.write('')
		return

	fieldnames = list({k for r in rows for k in r.keys()})
	os.makedirs(os.path.dirname(out_path), exist_ok=True)
	with open(out_path, 'w', newline='', encoding='utf-8') as fh:
		writer = csv.DictWriter(fh, fieldnames=fieldnames)
		writer.writeheader()
		for r in rows:
			writer.writerow(r)


def save_to_postgres(rows: List[Dict], table_name: str, connection_string: str) -> None:
	"""Save rows to Postgres using SQLAlchemy. Falls back to CSV if SQLAlchemy
	isn't available.
	"""
	try:
		# import modules at runtime to avoid static analyzer errors when packages
		# aren't installed in minimal environments
		import importlib
		sqlalchemy = importlib.import_module('sqlalchemy')
		create_engine = getattr(sqlalchemy, 'create_engine')
		pd = importlib.import_module('pandas')
	except Exception:
		# fallback: write to csv in data/processed
		out = os.path.join('data', 'processed', f'{table_name}_processed.csv')
		save_to_csv(rows, out)
		return

	df = pd.DataFrame(rows)
	engine = create_engine(connection_string)
	# simple append/replace behaviour: if table exists, append
	df.to_sql(table_name, con=engine, if_exists='append', index=False)


def load_processed_to(table_name: str, conn_str: str, processed_csv: str) -> None:
	"""Convenience: read processed CSV and push to Postgres using SQLAlchemy.
	If SQLAlchemy isn't installed, simply ensures processed CSV exists.
	"""
	if not os.path.exists(processed_csv):
		raise FileNotFoundError(processed_csv)

	rows = []
	with open(processed_csv, newline='', encoding='utf-8') as fh:
		reader = csv.DictReader(fh)
		for r in reader:
			rows.append(r)

	save_to_postgres(rows, table_name, conn_str)


def load_processed_from_env(table_name: str, processed_csv: str) -> None:
	"""Convenience wrapper: read DATABASE_URL from env and load processed CSV.

	If DATABASE_URL is not set, falls back to CSV behavior (no-op beyond
	ensuring processed CSV exists).
	"""
	conn = os.environ.get('DATABASE_URL')
	if not conn:
		# ensure processed CSV exists and exit gracefully
		if not os.path.exists(processed_csv):
			raise FileNotFoundError(processed_csv)
		# leave processed CSV as-is
		return
	load_processed_to(table_name, conn, processed_csv)


if __name__ == '__main__':
	print('Use load.save_to_csv or load.save_to_postgres')

