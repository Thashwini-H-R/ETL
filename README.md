# ecommerce-etl-dashboard

This repository is a small, opinionated scaffold for an ecommerce ETL and
simple dashboard. It contains ETL ingestion/transform/load modules, an Airflow
DAG scaffold, SQL schema, dashboard app, and unit tests.

Recommended dataset (Kaggle): the classic "Online Retail" CSV (search Kaggle
for "Online Retail" or similar e-commerce transaction datasets). Example
workflow to download using the Kaggle CLI:

1. Install and configure the Kaggle CLI: place your `kaggle.json` in `~/.kaggle/`.
2. Run (example):

```powershell
# change to repo root
cd c:\Users\dell\OneDrive\文件\ETL
# download into data/staging and unzip
kaggle datasets download -d <owner>/<dataset-slug> -p data/staging --unzip
```

After downloading, place the dataset files in `data/staging/` and run the
transform. This project supports the Brazilian "Olist" dataset filenames
(`olist_orders_dataset.csv`, `olist_order_items_dataset.csv`, etc.) and will
prefer those files when present. If you prefer a generic filename, rename the
main orders file to `data/staging/orders.csv`.

Example transform command (preferred if you placed Olist files in staging):
```powershell
# transform using the Olist orders dataset (preferred)
python -c "from etl.transform import transform_csv; transform_csv('data/staging/olist_orders_dataset.csv','data/processed/orders_processed.csv')"
# or fallback to the generic filename:
python -c "from etl.transform import transform_csv; transform_csv('data/staging/orders.csv','data/processed/orders_processed.csv')"
```

See the `tests/` folder for quick unit tests and `dashboard/app.py` for a
minimal Flask dashboard that reads `data/processed/orders_processed.csv`.

Deploying to Render (Recommended over Docker for simple hosting)
--------------------------------------------------------------
This project can be deployed to Render (https://render.com) with a
managed PostgreSQL database and a web service for the dashboard.

Quick steps (manual)

1. Create a new PostgreSQL database on Render (Managed Database). Note the
	 connection string (postgres://user:pass@host:port/dbname).
2. Create a new Web Service on Render, connect it to this Git repo. Use these
	 settings:
	 - Environment: Python
	 - Build command: pip install -r requirements-dev.txt
	 - Start command: gunicorn wsgi:app -b 0.0.0.0:$PORT --workers 2
3. In the Render dashboard, add an environment variable named `DATABASE_URL`
	 with the Postgres connection string from step 1.
4. If your ETL tasks are run by Airflow, consider running Airflow separately
	 (Render can host background workers / cron jobs, but for full Airflow you
	 may prefer a managed Airflow or a VM). For simple scheduled runs you can
	 add Render Cron Jobs that call your DAG runner scripts.

Example `render.yaml` (infrastructure-as-code)

You can add an optional `render.yaml` to the repo and import it in Render to
create services automatically. Edit values to match your project and repo.

```yaml
services:
	- type: web
		name: etl-dashboard
		env: python
		plan: starter
		buildCommand: pip install -r requirements-dev.txt
		startCommand: gunicorn wsgi:app -b 0.0.0.0:$PORT --workers 2

databases:
	- name: etl-db
		plan: starter
```

Notes & tips
- The project uses a lightweight, standard-library-first approach. The
	dashboard will read `data/processed/orders_processed.csv` when present, but
	in production you should point it at `DATABASE_URL` so it reads from
	Postgres instead. `dashboard/app.py` will automatically fall back to CSV if
	no DB is available.
- For production use Gunicorn (start command above) or Render's default web
	process. Make sure to set the `$PORT` environment variable if you run the
	app manually.
- For Airflow orchestration consider using a managed Airflow or running a
	dedicated Airflow service; Render's cron jobs can run simpler scheduled
	scripts for small setups.

If you want, I can add a ready-to-go `render.yaml` and a short `deploy.md` with
exact steps (including environment variables and database initialization).

## ML Notebook

The repository includes a sample notebook `ml/train_example.ipynb` which trains a
small scikit-learn model to predict `total_amount` from order-level features.

How to run locally:

1. Ensure dependencies are installed:

```powershell
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

2. If you have a Postgres database, set `DATABASE_URL` in your environment. The
	 notebook will attempt to read the `orders` table; otherwise it falls back to
	 `data/processed/orders_processed.csv`.

```powershell
$env:DATABASE_URL = "postgres://user:pass@host:5432/dbname"
```

3. Open the notebook in Jupyter:

```powershell
jupyter notebook ml\train_example.ipynb
```

Notes:
- The notebook saves a trained model to `models/order_total_model.pkl`.
- If you don't have a DB, copy or generate `data/processed/orders_processed.csv`
	before running the notebook.
