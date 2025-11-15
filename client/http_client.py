import requests
from dotenv import load_dotenv
import os

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

class HTTPClient:

    def __init__(self, base_url=None):
        host = base_url or os.getenv("BASE_URL", "http://localhost")
        PORT = 8000  
        self.base = f"{host}:{PORT}"

    def register(self, username: str, password: str):
        """Register a new user via API."""
        r = requests.post(
            f"{self.base}/api/v1/users/register",
            json={"username": username, "password": password}
        )
        r.raise_for_status()
        return r.json()

    def login(self, username: str, password: str):
        """Authenticate a user and get JWT token."""
        r = requests.post(
            f"{self.base}/api/v1/users/login",
            json={"username": username, "password": password}
        )
        r.raise_for_status()
        return r.json()

    def upload_file(self, target_type: str, target: str, path: str, token: str):
        """Upload a file to server with proper headers and form data."""
        with open(path, "rb") as f:
            files = {"file": (path.split("/")[-1], f)}
            data = {"target_type": target_type, "target": target}
            headers = {"Authorization": f"Bearer {token}"}
            r = requests.post(
                f"{self.base}/api/v1/files/upload",
                files=files,
                data=data,
                headers=headers
            )
            r.raise_for_status()
            return r.json()
