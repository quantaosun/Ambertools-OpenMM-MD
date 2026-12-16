#!/usr/bin/env python3
"""Run the OpenMM Setup web app under Jupyter's ``/proxy/<port>/`` endpoint.

OpenMM Setup is a local Flask app (see ``openmmsetup.openmmsetup``).  It builds
absolute URLs from the site root (``url_for('selectFiles')`` -> ``/selectFiles``),
so on a remote Jupyter server such as Binder it only works if it is told where
jupyter-server-proxy mounts it.  jupyter-server-proxy sends the mount path in the
``X-Forwarded-Prefix`` header; copy that into WSGI ``SCRIPT_NAME`` so Flask emits
URLs like ``<base_url>/proxy/5000/selectFiles`` that go back through the proxy.

Usage::

    python binder/openmm_setup_proxy.py --port 5000

Then open ``<jupyter-base-url>/proxy/5000/``.
"""

import argparse

from werkzeug.serving import make_server


class ProxyPrefixMiddleware:
    """Apply jupyter-server-proxy's X-Forwarded-Prefix as WSGI SCRIPT_NAME."""

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        prefix = environ.get("HTTP_X_FORWARDED_PREFIX", "")
        if prefix:
            environ["SCRIPT_NAME"] = prefix.rstrip("/")
        return self.wsgi_app(environ, start_response)


def main():
    parser = argparse.ArgumentParser(description="OpenMM Setup behind jupyter-server-proxy")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    # Imported late so --help works without loading OpenMM.
    from openmmsetup.openmmsetup import app

    app.wsgi_app = ProxyPrefixMiddleware(app.wsgi_app)
    server = make_server("localhost", args.port, app)
    print(f"OpenMM Setup listening on http://localhost:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
