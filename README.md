# URL Shortener & Click Analytics API

A RESTful URL-shortening microservice built with **Python**, **FastAPI**, **SQLAlchemy**, and **SQLite**. It converts long URLs into compact Base62 aliases, supports custom aliases and expiration timestamps, and tracks visitor click analytics.

## Features
- **URL Shortening:** Generates collision-free 6-character Base62 short codes (`62^6` combinations) using Python's `secrets` module.
- **Custom Aliases & Expiration:** Supports user-defined aliases (with conflict detection) and optional link expiration dates.
- **Click Analytics:** Logs every redirect with timestamp, client IP address, and browser `User-Agent`.
- **Interactive API Docs:** Auto-generated Swagger UI available at `/docs`.

## Project Structure
```text
url-shortener/
├── app/
│   ├── __init__.py      # Marks app as a Python package
│   ├── main.py          # FastAPI routes and business logic
│   ├── database.py      # SQLite engine and session dependency
│   ├── models.py        # SQLAlchemy ORM table definitions
│   ├── schemas.py       # Pydantic request/response validation models
│   └── utils.py         # Cryptographic Base62 code generator
├── requirements.txt     # Project dependencies
└── README.md            # Project documentation