"""WSGI entrypoint for production servers (Gunicorn, Render).

This exposes a top-level ``app`` object so servers can import it with
``wsgi:app``. It uses the factory `create_app` from `dashboard.app`.
"""
from dashboard.app import create_app

app = create_app()


if __name__ == '__main__':
    # local debug run
    app.run(host='0.0.0.0', port=8050, debug=True)
