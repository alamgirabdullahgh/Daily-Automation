# শুধু পড়ে: কোন চাবি কোন Google Cloud প্রজেক্টের। কোনো গোপন মান ছাপে না।
import json, os
from google.oauth2 import service_account
from google.auth.transport.requests import AuthorizedSession
out = []
for n in ["YOUTUBE_CLIENT_ID", "BLOGGER_CLIENT_ID", "RAHCARE_PWA_BLOGGER_CLIENT_ID"]:
    v = os.environ.get(n, "").strip()
    out.append(f"{n}: project number {v.split('-')[0] if '-' in v else 'none'}")
try:
    info = json.loads(os.environ["GCP_SA_KEY"])
    out.append(f"GCP_SA_KEY project: {info['project_id']}")
    s = AuthorizedSession(service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/cloud-platform"]))
    r = s.get("https://cloudresourcemanager.googleapis.com/v1/projects")
    if r.ok:
        ps = r.json().get("projects", [])
        out.append(f"visible projects: {len(ps)}")
        for p in ps:
            t = s.post(f"https://cloudresourcemanager.googleapis.com/v1/projects/{p['projectId']}:testIamPermissions",
                       json={"permissions": ["resourcemanager.projects.update"]}).json()
            out.append(f"{p['projectId']} | {p['projectNumber']} | {p.get('name')} | rename={'permissions' in t}")
    else:
        out.append(f"list error: {r.status_code} {r.json().get('error', {}).get('message')}")
except Exception as e:
    out.append(f"SA error: {type(e).__name__}")
print("::notice::" + "%0A".join(out))
