"""TemuKampus - campus Lost & Found desktop app.

Run: python main.py

Signing in with an email only picks a local identity; it is not email authentication.
The SQLite database is stored next to this file (or next to the .exe when bundled).
Do not use it as a public multi-user service or for sensitive data.
"""
from app import TemuKampus

if __name__ == "__main__":
    TemuKampus().mainloop()
