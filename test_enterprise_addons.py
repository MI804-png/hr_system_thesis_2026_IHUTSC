import json
import urllib.request

BASE_URL = "http://localhost:8000"


def request(method, path, token=None, data=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def login():
    payload = {"email": "admin@company.com", "password": "Admin@123"}
    result = request("POST", "/auth/login", data=payload)
    return result["access_token"]


def main():
    token = login()

    tests = [
        ("global mobility visa", "POST", "/global-mobility/visas",
         {"employee_id": 1, "country": "Germany", "visa_type": "work", "status": "active"}),
        ("global mobility relocation", "POST", "/global-mobility/relocation-packages",
         {"employee_id": 1, "destination_country": "Germany", "budget_amount": 15000, "currency": "EUR"}),
        ("global mobility assignment", "POST", "/global-mobility/assignments",
         {"employee_id": 1, "home_country": "USA", "host_country": "Germany", "status": "active"}),
        ("labor agreement", "POST", "/labor-relations/agreements",
         {"union_name": "UAW", "agreement_title": "2026 CBA", "status": "active"}),
        ("labor dues", "POST", "/labor-relations/dues-rules",
         {"union_name": "UAW", "calculation_method": "percent", "rate": 1.5, "currency": "USD"}),
        ("grievance", "POST", "/labor-relations/grievances",
         {"employee_id": 1, "category": "payroll", "status": "open"}),
        ("hse incident", "POST", "/hse/incidents",
         {"reported_by": "admin@company.com", "incident_type": "injury", "severity": "low"}),
        ("hse training", "POST", "/hse/training",
         {"employee_id": 1, "training_name": "Safety 101", "completion_status": "completed"}),
        ("hse risk", "POST", "/hse/risk-assessments",
         {"area": "Warehouse", "risk_level": "medium"}),
        ("case management", "POST", "/case-management/cases",
         {"employee_id": 1, "category": "harassment", "priority": "high"}),
        ("case sla", "POST", "/case-management/sla-policies",
         {"category": "harassment", "response_hours": 4, "resolution_hours": 72}),
        ("knowledge article", "POST", "/knowledge-base/articles",
         {"title": "Leave Policy", "category": "policy", "content": "Standard leave policy"}),
        ("knowledge suggestion", "POST", "/knowledge-base/policy-suggestions",
         {"query_text": "parental leave", "suggestion": "Refer to policy KB-102"}),
        ("warehouse export", "POST", "/data-warehouse/exports",
         {"destination": "snowflake", "status": "queued"}),
        ("warehouse connector", "POST", "/data-warehouse/connectors",
         {"provider": "bigquery", "connection_type": "realtime", "status": "active"}),
        ("mobile release", "POST", "/mobile-app/releases",
         {"platform": "iOS", "version": "1.2.0", "status": "active"}),
        ("mobile offline policy", "POST", "/mobile-app/offline-policies",
         {"enabled": True, "max_offline_hours": 8}),
        ("accessibility audit", "POST", "/accessibility/audits",
         {"standard": "WCAG 2.1", "status": "completed", "score": "AA"}),
        ("accessibility issue", "POST", "/accessibility/issues",
         {"area": "login", "severity": "high", "description": "Missing labels"}),
        ("esg diversity", "POST", "/esg-reporting/diversity-metrics",
         {"metric_name": "gender_diversity", "value": 0.48, "period": "2026-Q1"}),
        ("esg pay gap", "POST", "/esg-reporting/gender-pay-gap",
         {"period": "2026-Q1", "gap_percentage": 4.2, "methodology": "median"}),
        ("certification", "POST", "/certifications/certifications",
         {"certification": "SOC 2 Type II", "status": "in_progress"}),
        ("vendor risk", "POST", "/certifications/vendor-risk",
         {"package_name": "Vendor Risk 2026", "status": "draft"}),
    ]

    passed = 0
    failed = 0
    for name, method, path, payload in tests:
        try:
            response = request(method, path, token=token, data=payload)
            if isinstance(response, dict) and response.get("id"):
                passed += 1
                print(f"PASS: {name} -> id {response['id']}")
            else:
                passed += 1
                print(f"PASS: {name}")
        except Exception as exc:
            failed += 1
            print(f"FAIL: {name} -> {exc}")

    print("\nSummary")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    main()
