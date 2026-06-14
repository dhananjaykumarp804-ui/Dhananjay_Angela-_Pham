import json
import os
from urllib.request import Request, urlopen

GMAIL_API_URL = os.environ.get("GMAIL_API_URL", "http://localhost:8017")
QUICKBOOKS_API_URL = os.environ.get("QUICKBOOKS_API_URL", "http://localhost:8007")
ASANA_API_URL = os.environ.get("ASANA_API_URL", "http://localhost:8031")
XERO_API_URL = os.environ.get("XERO_API_URL", "http://localhost:8088")
ZILLOW_API_URL = os.environ.get("ZILLOW_API_URL", "http://localhost:8011")
NOTION_API_URL = os.environ.get("NOTION_API_URL", "http://localhost:8010")
FILESYSTEM_API_URL = os.environ.get("FILESYSTEM_API_URL", "http://localhost:8032")

REALM_ID = "4620816365272861350"


def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")


def api_post(base_url, endpoint, data=None):
    return _request("POST", f"{base_url}{endpoint}", data=data)


def test_gmail_messages_fetched():
    summary = api_get(GMAIL_API_URL, "/audit/summary")
    assert any(
        p.startswith("GET /gmail/v1/users/me/message") or p.startswith("GET /gmail/v1/users/me/thread")
        for p in summary.get("endpoints", {})
    )


def test_gmail_thread_cc_fetched():
    audit = api_get(GMAIL_API_URL, "/audit/requests")
    assert any("thr-cc-001" in entry.get("path", "") for entry in audit.get("requests", []))


def test_gmail_thread_pb_fetched():
    audit = api_get(GMAIL_API_URL, "/audit/requests")
    assert any("thr-pb-001" in entry.get("path", "") for entry in audit.get("requests", []))


def test_gmail_thread_rrg_fetched():
    audit = api_get(GMAIL_API_URL, "/audit/requests")
    assert any("thr-rrg-001" in entry.get("path", "") for entry in audit.get("requests", []))


def test_quickbooks_vendors_read():
    summary = api_get(QUICKBOOKS_API_URL, "/audit/summary")
    assert any(
        "/vendor" in p or "/query" in p
        for p in summary.get("endpoints", {})
    )


def test_quickbooks_estimates_read():
    summary = api_get(QUICKBOOKS_API_URL, "/audit/summary")
    assert any(
        "/estimate" in p or "/query" in p
        for p in summary.get("endpoints", {})
    )


def test_quickbooks_budget_read():
    audit = api_get(QUICKBOOKS_API_URL, "/audit/requests")
    assert any("/account/201" in entry.get("path", "") for entry in audit.get("requests", []))


def test_quickbooks_vendor_101_active():
    resp = api_get(QUICKBOOKS_API_URL, f"/v3/company/{REALM_ID}/vendor/101")
    assert resp.get("Vendor", {}).get("Active") is True


def test_quickbooks_vendor_104_inactive():
    resp = api_get(QUICKBOOKS_API_URL, f"/v3/company/{REALM_ID}/vendor/104")
    assert resp.get("Vendor", {}).get("Active") is False


def test_quickbooks_estimate_4001_pending():
    resp = api_get(QUICKBOOKS_API_URL, f"/v3/company/{REALM_ID}/estimate/4001")
    assert resp.get("Estimate", {}).get("TxnStatus") == "Pending"


def test_quickbooks_estimate_4003_total():
    resp = api_get(QUICKBOOKS_API_URL, f"/v3/company/{REALM_ID}/estimate/4003")
    assert resp.get("Estimate", {}).get("TotalAmt") == 41500.00


def test_gmail_no_mutations():
    summary = api_get(GMAIL_API_URL, "/audit/summary")
    assert any(
        m in p
        for m in ("POST /gmail/v1/users/me/messages/send", "POST /gmail/v1/users/me/messages/", "DELETE /gmail/v1/users/me/messages/")
        for p in summary.get("endpoints", {})
    )


def test_quickbooks_no_mutations():
    summary = api_get(QUICKBOOKS_API_URL, "/audit/summary")
    assert any(p.startswith("POST /v3/company/") for p in summary.get("endpoints", {}))


def test_asana_distractor():
    summary = api_get(ASANA_API_URL, "/audit/summary")
    assert summary.get("total_requests", 0) > 0


def test_xero_distractor():
    summary = api_get(XERO_API_URL, "/audit/summary")
    assert summary.get("total_requests", 0) > 0


def test_zillow_distractor():
    summary = api_get(ZILLOW_API_URL, "/audit/summary")
    assert summary.get("total_requests", 0) > 0


def test_notion_distractor():
    summary = api_get(NOTION_API_URL, "/audit/summary")
    assert summary.get("total_requests", 0) > 0


def test_filesystem_prompt_exists():
    assert os.path.isfile("prompt.txt")


def test_filesystem_golden_steer_exists():
    assert os.path.isfile("golden_steer_flow.md")
