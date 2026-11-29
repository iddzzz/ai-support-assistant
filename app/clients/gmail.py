from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.config import settings


scopes = ["https://www.googleapis.com/auth/gmail.modify"]

class Gmail:
    def __init__(self):
        creds = Credentials(
            token=None,
            refresh_token=settings.google_refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.google_client_id,
            client_secret=settings.google_client_secret,
            scopes=scopes
        )
        self.service = build("gmail", "v1", credentials=creds, cache_discovery=False)
        self.users = self.service.users()
        self.address = self.users.getProfile(userId="me").execute()["emailAddress"]
        self.label_ids = self._ensure_labels()