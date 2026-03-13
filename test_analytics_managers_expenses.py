import json
import os
import socket
import urllib.error
import urllib.request

BASE_URL = os.environ.get("HR_BASE_URL", "http://localhost:8000")


def request(method, path, token=None, data=None, timeout=30):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8") if exc.fp else ""
        raise RuntimeError(f"HTTP {exc.code} for {method} {path}: {body}") from exc
    except (socket.timeout, urllib.error.URLError) as exc:
        raise RuntimeError(f"Timeout for {method} {path}: {exc}") from exc


def login(email, password):
    payload = {"email": email, "password": password}
    result = request("POST", "/auth/login", data=payload)
    return result["access_token"]


def assert_keys(name, payload, keys):
    missing = [k for k in keys if k not in payload]
    if missing:
        raise AssertionError(f"{name} missing keys: {missing}")


def main():
    admin_token = login("admin@company.com", "Admin@123")
    manager_token = login("manager@company.com", "Manager@123")
    employee_token = login("employee@company.com", "Employee@123")

    print("Testing analytics endpoints as admin...")
    overview = request("GET", "/analytics/overview", token=admin_token)
    assert_keys("overview", overview, ["scope", "team", "hiring", "performance", "attendance", "leave", "payroll"])

    predictions = request("GET", "/analytics/predictions", token=admin_token)
    assert_keys("predictions", predictions, ["performance_forecast", "hiring_demand", "absence_risk", "attrition_risks"])

    turnover = request("GET", "/analytics/turnover", token=admin_token)
    assert_keys("turnover", turnover, ["total_employees", "turnover_rate_percent", "status_breakdown"])

    headcount = request("GET", "/analytics/headcount-growth", token=admin_token)
    assert_keys("headcount", headcount, ["current_headcount", "open_positions", "projected_headcount", "by_department"])

    salary_costs = request("GET", "/analytics/salary-costs", token=admin_token)
    assert_keys("salary_costs", salary_costs, ["total_employees", "total_salary_cost", "average_salary", "by_department"])

    expense_analytics = request("GET", "/analytics/expense-analytics", token=admin_token)
    assert_keys("expense_analytics", expense_analytics, ["total_expenses", "total_amount", "by_status", "by_category"])

    overtime = request("GET", "/analytics/overtime-analysis", token=admin_token)
    assert_keys("overtime", overtime, ["total_overtime_hours", "records_with_overtime", "top_overtime_employees"])

    print("Testing manager features...")
    manager_team = request("GET", "/employees", token=manager_token)
    if not isinstance(manager_team, list):
        raise AssertionError("Manager team response is not a list")

    org_chart = request("GET", "/employees/org-chart", token=manager_token)
    assert_keys("org_chart", org_chart, ["nodes", "hierarchy", "total_employees"])

    print("Testing expenses workflow...")
    expense_payload = {
        "amount": 89.5,
        "currency": "USD",
        "category": "Meals",
        "description": "Team lunch",
    }
    expense = request("POST", "/expenses", token=employee_token, data=expense_payload)
    expense_id = expense.get("id")
    if not expense_id:
        raise AssertionError("Expense creation did not return id")

    print(f"Approving expense {expense_id} as manager...")
    request("PATCH", f"/expenses/{expense_id}/approve", token=manager_token)
    print(f"Reimbursing expense {expense_id} as admin...")
    request("PATCH", f"/expenses/{expense_id}/reimburse", token=admin_token)

    manager_expenses = request("GET", "/expenses", token=manager_token)
    if not isinstance(manager_expenses, list):
        raise AssertionError("Manager expenses response is not a list")

    print("All analytics, manager, and expenses tests passed.")


if __name__ == "__main__":
    main()
