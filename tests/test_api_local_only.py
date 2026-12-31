"""The API has no login and a message can spend money: it must answer only this machine talking to itself."""

import founder_dashboard_server as server


def _client():
    return server.app.test_client()


def test_a_page_on_another_site_cannot_send_or_run_a_cycle():
    c = _client()
    for origin in ("https://evil.example", "http://evil.example:5173", "null", "http://localhost.evil.example"):
        r = c.post("/api/comms/send", json={"text": "spend", "receivers": ["council"]}, headers={"Origin": origin})
        assert r.status_code == 403, origin
        assert c.post("/api/cycle/run", headers={"Origin": origin}).status_code == 403, origin
    assert not list(server.INBOX_DIR.glob("*.json"))  # nothing was written


def test_a_text_plain_form_post_from_another_site_is_refused_too():
    """A cross-site form needs no preflight; the Origin check is what stops it."""
    r = _client().post("/api/comms/send", data='{"text": "spend", "receivers": ["council"]}',
                       content_type="text/plain", headers={"Origin": "https://evil.example"})
    assert r.status_code == 403 and not list(server.INBOX_DIR.glob("*.json"))


def test_a_foreign_host_name_pointed_at_this_machine_is_refused():
    c = _client()
    assert c.get("/api/table", headers={"Host": "evil.example:8765"}).status_code == 403
    assert c.get("/api/health", headers={"Host": "127.0.0.1.evil.example"}).status_code == 403


def test_the_console_and_local_tools_pass():
    c = _client()
    assert c.get("/api/health").status_code == 200                                    # curl, tests: no Origin
    for host in ("localhost:5173", "127.0.0.1:8765", "[::1]:8765"):
        assert c.get("/api/health", headers={"Host": host}).status_code == 200, host
    for origin in ("http://localhost:5173", "http://127.0.0.1:5173", "http://[::1]:5173"):
        r = c.post("/api/comms/send", json={"text": "For information.", "receivers": ["cfo"], "intent": "fyi"},
                   headers={"Origin": origin, "Host": "localhost:5173"})
        assert r.status_code == 200, origin


def test_only_local_pages_may_read_answers():
    c = _client()
    ok = c.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert ok.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"
    refused = c.get("/api/health", headers={"Origin": "https://evil.example"})
    assert refused.status_code == 403 and "Access-Control-Allow-Origin" not in refused.headers
