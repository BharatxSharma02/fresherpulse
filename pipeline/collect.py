import os
import requests
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

# Jinki jobs Greenhouse pe public hain. 404 aaye to us company ko hata dena.
COMPANIES = [
    "groww", "databricks", "stripe", "cloudflare", "datadog",
    "coinbase", "gitlab", "mongodb", "twilio", "okta", "figma", "dropbox",
]


def fetch_jobs(company):
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs"
    try:
        r = requests.get(url, timeout=15)
        if r.status_code != 200:
            print(f"- {company}: nahi mila (status {r.status_code})")
            return []
        return r.json().get("jobs", [])
    except Exception as e:
        print(f"- {company}: error {e}")
        return []


def main():
    rows = []
    for company in COMPANIES:
        jobs = fetch_jobs(company)
        count = 0
        for j in jobs:
            loc = j.get("location", {}).get("name", "")
            if "india" not in loc.lower():
                continue
            rows.append({
                "title": j["title"].strip(),
                "company": company,
                "location": loc,
                "url": j["absolute_url"],
                "source": "greenhouse",
                "posted_at": j.get("updated_at"),
            })
            count += 1
        print(f"{company}: {len(jobs)} total, {count} India")

    # duplicate URL hatao
    rows = list({r["url"]: r for r in rows}.values())

    # database me save (same URL dobara aaye to update hoga, duplicate nahi banega)
    for i in range(0, len(rows), 200):
        supabase.table("jobs").upsert(rows[i:i + 200], on_conflict="url").execute()

    print(f"\nSaved {len(rows)} jobs in database")


if __name__ == "__main__":
    main()