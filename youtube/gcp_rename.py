# প্রজেক্টের শুধু দেখানো নাম বদলায়; ID ও চাবি আগের মতোই থাকে।
import json, os
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
info = json.loads(os.environ["GCP_SA_KEY"])
s = AuthorizedSession(service_account.Credentials.from_service_account_info(
    info, scopes=["https://www.googleapis.com/auth/cloud-platform"]))
u = "https://cloudresourcemanager.googleapis.com/v1/projects/my-agent-514201"
p = s.get(u).json()
p["name"] = "YouTube and Blogger"
r = s.put(u, json=p)
after = s.get(u).json()
print(f"::notice::update {r.status_code} | name now: {after.get('name')}" + ("" if r.ok else " | " + r.json()["error"]["message"]))
r.raise_for_status()
