"""Firestore database client and collections for Omnimall Agent."""

from google.cloud import firestore

# Hardcoded Project ID string as strictly required for Agent Platform compatibility
PROJECT_ID = "qwiklabs-gcp-04-76fdf783a911"

_db = None


def get_db() -> firestore.Client:
    """Returns the singleton Firestore Client initialized with the explicit project ID."""
    global _db
    if _db is None:
        _db = firestore.Client(project=PROJECT_ID)
    return _db
