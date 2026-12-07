#!/usr/bin/env python3
"""Local mock for the GSC and Bing APIs. Serves canned JSON, logs requests.

Usage: mock_server.py <port> <logfile>
Each request appends one line to the logfile: METHOD PATH
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

LOG = sys.argv[2]

GSC_QUERY = {
    "rows": [
        {
            "keys": [
                "best time to visit santorini",
                "https://fledgetravel.com/greece/cities/santorini",
            ],
            "clicks": 12,
            "impressions": 900,
            "ctr": 0.0133,
            "position": 7.3,
        },
        {
            "keys": ["fledge travel", "https://fledgetravel.com/"],
            "clicks": 30,
            "impressions": 400,
            "ctr": 0.075,
            "position": 1.4,
        },
    ]
}

GSC_SITEMAPS = {
    "sitemap": [
        {
            "path": "https://fledgetravel.com/sitemap.xml",
            "lastSubmitted": "2026-11-23T00:00:00Z",
            "isPending": False,
            "isSitemapsIndex": False,
            "type": "sitemap",
            "errors": 0,
            "warnings": 1,
            "contents": [{"type": "web", "submitted": 3212, "indexed": 55}],
        }
    ]
}

GSC_INSPECT = {
    "inspectionResult": {
        "indexStatusResult": {
            "verdict": "PASS",
            "coverageState": "Submitted and indexed",
            "robotsTxtState": "ALLOWED",
            "indexingState": "INDEXING_ALLOWED",
            "googleCanonical": "https://fledgetravel.com/",
            "userCanonical": "https://fledgetravel.com/",
            "crawledAs": "MOBILE",
        }
    }
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        body = json.dumps(obj).encode() if obj is not None else b""
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _log(self):
        with open(LOG, "a") as f:
            f.write(f"{self.command} {urlparse(self.path).path}\n")

    def do_GET(self):
        self._log()
        p = urlparse(self.path).path
        if p.endswith("/dns-query"):
            return self._send(
                {"Answer": [{"name": "fledgetravel.com", "type": 1,
                             "data": "203.0.113.10"}]}
            )
        if p.endswith("/v1/servers"):
            return self._send({"servers": []})
        if p.endswith("/webmasters/v3/sites"):
            return self._send(
                {"siteEntry": [
                    {"siteUrl": "sc-domain:fledgetravel.com",
                     "permissionLevel": "siteOwner"}
                ]}
            )
        if "/sitemaps" in p:
            return self._send(GSC_SITEMAPS)
        if p.endswith("/GetSiteList"):
            return self._send(
                {"d": [{"Url": "https://fledgetravel.com/",
                        "Name": "Fledge Travel"}]}
            )
        if p.endswith("/GetFeedDetails"):
            return self._send(
                {"d": {
                    "Url": "https://fledgetravel.com/sitemap.xml",
                    "Type": "SiteMap",
                    "Status": "Success",
                    "UrlCount": 3212,
                    "Submitted": "2026-11-23",
                    "LastCrawled": "2026-12-01",
                }}
            )
        if p.endswith("/GetQueryStats"):
            return self._send(
                {"d": [{
                    "Query": "best time to visit santorini",
                    "Clicks": 9,
                    "Impressions": 700,
                    "AvgImpressionPosition": 8.1,
                }]}
            )
        if p.endswith("/SubmitFeed") or p.endswith("/SubmitUrl"):
            return self._send({"d": ""})
        return self._send({"error": "not found"}, 404)

    def do_POST(self):
        self._log()
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        p = urlparse(self.path).path
        if "searchAnalytics/query" in p:
            return self._send(GSC_QUERY)
        if "urlInspection/index:inspect" in p:
            return self._send(GSC_INSPECT)
        if p.endswith("/indexnow"):
            return self._send({}, 200)
        return self._send({"error": "not found"}, 404)

    def do_PUT(self):
        self._log()
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        p = urlparse(self.path).path
        if "/sitemaps/" in p:
            return self._send(None, 204)
        return self._send({"error": "not found"}, 404)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
