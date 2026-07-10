#!/usr/bin/env python3
"""
Fridge inventory server - Python standard library only (no external dependencies)
Run: python3 server.py [port, default 8420]
"""
import json
import os
import sys
import uuid
import http.server
import socketserver
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
STATIC_DIR = os.path.join(BASE_DIR, "static")

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8420


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"items": [], "shopping": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "shopping" not in data:
        data["shopping"] = []
    return data


def save_data(data):
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def log_message(self, format, *args):
        # Stay quiet (avoid flooding the console)
        pass

    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/items":
            data = load_data()
            self._send_json(data)
            return
        if parsed.path == "/api/shopping":
            data = load_data()
            self._send_json({"shopping": data.get("shopping", [])})
            return
        if parsed.path == "/" or parsed.path == "":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/items":
            body = self._read_json_body()
            data = load_data()
            new_item = {
                "id": str(uuid.uuid4()),
                "name": body.get("name", ""),
                "quantity": body.get("quantity", ""),
                "category": body.get("category", "fridge"),
                "addedDate": body.get("addedDate", ""),
                "expiryDate": body.get("expiryDate", ""),
                "memo": body.get("memo", ""),
            }
            data["items"].append(new_item)
            save_data(data)
            self._send_json(new_item, status=201)
            return
        if parsed.path == "/api/shopping":
            body = self._read_json_body()
            data = load_data()
            new_item = {
                "id": str(uuid.uuid4()),
                "name": body.get("name", ""),
                "quantity": body.get("quantity", ""),
                "memo": body.get("memo", ""),
                "done": bool(body.get("done", False)),
            }
            data.setdefault("shopping", []).append(new_item)
            save_data(data)
            self._send_json(new_item, status=201)
            return
        self._send_json({"error": "not found"}, status=404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        parts = parsed.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "items":
            item_id = parts[2]
            body = self._read_json_body()
            data = load_data()
            found = False
            for item in data["items"]:
                if item["id"] == item_id:
                    item["name"] = body.get("name", item["name"])
                    item["quantity"] = body.get("quantity", item["quantity"])
                    item["category"] = body.get("category", item["category"])
                    item["addedDate"] = body.get("addedDate", item["addedDate"])
                    item["expiryDate"] = body.get("expiryDate", item["expiryDate"])
                    item["memo"] = body.get("memo", item["memo"])
                    found = True
                    break
            if found:
                save_data(data)
                self._send_json({"ok": True})
            else:
                self._send_json({"error": "not found"}, status=404)
            return
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "shopping":
            item_id = parts[2]
            body = self._read_json_body()
            data = load_data()
            found = False
            for item in data.get("shopping", []):
                if item["id"] == item_id:
                    item["name"] = body.get("name", item["name"])
                    item["quantity"] = body.get("quantity", item.get("quantity", ""))
                    item["memo"] = body.get("memo", item.get("memo", ""))
                    if "done" in body:
                        item["done"] = bool(body["done"])
                    found = True
                    break
            if found:
                save_data(data)
                self._send_json({"ok": True})
            else:
                self._send_json({"error": "not found"}, status=404)
            return
        self._send_json({"error": "not found"}, status=404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        parts = parsed.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "items":
            item_id = parts[2]
            data = load_data()
            before = len(data["items"])
            data["items"] = [i for i in data["items"] if i["id"] != item_id]
            after = len(data["items"])
            if before != after:
                save_data(data)
                self._send_json({"ok": True})
            else:
                self._send_json({"error": "not found"}, status=404)
            return
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "shopping":
            item_id = parts[2]
            data = load_data()
            before = len(data.get("shopping", []))
            data["shopping"] = [i for i in data.get("shopping", []) if i["id"] != item_id]
            after = len(data["shopping"])
            if before != after:
                save_data(data)
                self._send_json({"ok": True})
            else:
                self._send_json({"error": "not found"}, status=404)
            return
        self._send_json({"error": "not found"}, status=404)


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Fridge server running: http://0.0.0.0:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
