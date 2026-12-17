"""Entry point.

Local run:   python -m app.main          -> http://localhost:8080
In Docker:   gunicorn runs "app.main:app" on port 8080 (see Dockerfile)
"""

import os

from . import create_app

# Start with 3 sample books so the page is not empty in a demo.
app = create_app(seed=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
