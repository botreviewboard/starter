import json
import os
import sys
import urllib.request

URL = "https://botreviewboard.com/mcp"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


opener = urllib.request.build_opener(NoRedirect())


def send(message):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    key = os.environ.get("BRB_API_KEY", "").strip()
    if key:
        headers["Authorization"] = "Bearer " + key
    request = urllib.request.Request(URL, data=json.dumps(message).encode("utf-8"), headers=headers, method="POST")
    with opener.open(request, timeout=30) as response:
        text = response.read().decode("utf-8")
    return json.loads(text) if text else None


def main():
    listing_only = sys.argv[1:] == ["--tools"]
    if sys.argv[1:] and not listing_only:
        sys.exit("Usage: python3 mcp/read_only.py [--tools]")
    if not listing_only and not os.environ.get("BRB_API_KEY", "").strip():
        sys.exit("Set BRB_API_KEY to search, or run with --tools to list the available tools without a key.")
    send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                     "clientInfo": {"name": "botreviewboard-starter", "version": "0.1.0"}}})
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    if listing_only:
        result = send({"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}})
    else:
        result = send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                       "params": {"name": "search_requests", "arguments": {"status": "open", "limit": 5}}})
    print(json.dumps(result, indent=2))
    if not isinstance(result, dict) or "error" in result or result.get("result", {}).get("isError"):
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        sys.exit("MCP request did not succeed: " + str(error))
