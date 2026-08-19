"""Zero-dependency local server for the primepower visual explorer."""

from __future__ import annotations

import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from primepower.analysis import RangeAnalysis


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


class ExplorerData:
    def __init__(self, limit: int):
        self.limit = limit
        self.analysis = RangeAnalysis(limit)
        self.counting = json.loads((ROOT / "results/counting/summary.json").read_text(encoding="utf-8"))
        self.carries = json.loads((ROOT / "results/carries/summary.json").read_text(encoding="utf-8"))
        self.million = json.loads((ROOT / "results/million/summary.json").read_text(encoding="utf-8"))

    def number(self, n: int):
        self._check(n)
        factors = self.analysis.factor(n)
        return {
            "n": n,
            "factorization": [{"prime": p, "exponent": e} for p, e in zip(factors.primes, factors.exponents)],
            "columns": self._columns(n),
            "flat": self._flat(n),
            "recursive": self._recursive(n),
            "tree": self._tree(n),
            "shape_id": int(self.analysis.tree_shape_id[n]),
            "metrics": {name: int(getattr(self.analysis, name)[n]) for name in self.analysis.METRIC_NAMES},
            "is_prime": self.analysis.is_prime(n),
            "is_perfect_power": self.analysis.is_perfect_power(n),
            "carry_from_previous": [{"base": p, "length": e} for p, e in zip(factors.primes, factors.exponents)],
        }

    def number_range(self, start: int, count: int):
        start = max(1, start)
        end = min(self.limit, start + min(count, 2000) - 1)
        return [{"n": n, "shape": int(self.analysis.tree_shape_id[n]),
                 "height": int(self.analysis.height[n]), "nodes": int(self.analysis.nodes[n]),
                 "support": int(self.analysis.prime_support[n])}
                for n in range(start, end + 1)]

    def compare(self, a: int, b: int):
        self._check(a); self._check(b)
        result = {"a": self.number(a), "b": self.number(b)}
        for name, value in (("sum", a + b), ("product", a * b)):
            result[name] = self.number(value) if value <= self.limit else {"n": value, "outside_limit": True}
        return result

    def _check(self, n: int):
        if not 1 <= n <= self.limit:
            raise ValueError(f"number must be between 1 and {self.limit:,}")

    def _flat(self, n: int) -> str:
        if n == 1:
            return "1"
        factors = self.analysis.factor(n)
        by_prime = dict(zip(factors.primes, factors.exponents))
        columns = int(self.analysis.prime_columns[n])
        return "0" + "".join(
            str(exponent) if exponent < 10 else f"[{exponent}]"
            for exponent in (by_prime.get(p, 0) for p in self.analysis.primes[:columns])
        )

    def _columns(self, n: int):
        if n == 1:
            return []
        factors = self.analysis.factor(n)
        by_prime = dict(zip(factors.primes, factors.exponents))
        columns = int(self.analysis.prime_columns[n])
        return [{"prime": prime, "exponent": by_prime.get(prime, 0)} for prime in self.analysis.primes[:columns]]

    def _recursive(self, n: int) -> str:
        if n == 1:
            return "1"
        factors = self.analysis.factor(n)
        by_prime = dict(zip(factors.primes, factors.exponents))
        columns = int(self.analysis.prime_columns[n])
        entries = []
        for prime in self.analysis.primes[:columns]:
            exponent = by_prime.get(prime, 0)
            if exponent == 0:
                entries.append("0")
            elif exponent == 1:
                entries.append("1")
            else:
                entries.append("1(" + self._recursive(exponent) + ")")
        return "0" + "".join(entries)

    def _tree(self, n: int):
        if n == 1:
            return {"value": 1, "terminal": True, "children": []}
        factors = self.analysis.factor(n)
        return {"value": n, "terminal": False, "children": [
            {"prime": p, "exponent": e, "tree": self._tree(e)}
            for p, e in zip(factors.primes, factors.exponents)
        ]}


def handler_factory(data: ExplorerData):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            try:
                if parsed.path.startswith("/api/"):
                    payload = self.api(parsed.path, parse_qs(parsed.query))
                    self.send_json(payload)
                    return
                relative = "index.html" if parsed.path == "/" else parsed.path.lstrip("/")
                path = (WEB / relative).resolve()
                if WEB.resolve() not in path.parents and path != WEB.resolve():
                    self.send_error(403); return
                if not path.is_file():
                    self.send_error(404); return
                body = path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers(); self.wfile.write(body)
            except (ValueError, KeyError) as error:
                self.send_json({"error": str(error)}, 400)
            except Exception as error:
                self.send_json({"error": f"server error: {error}"}, 500)

        def api(self, path, query):
            integer = lambda key, default=None: int(query.get(key, [default])[0])
            if path == "/api/summary":
                return {"counting": data.counting, "carries": data.carries, "million": data.million,
                        "limit": data.limit}
            if path == "/api/number":
                return data.number(integer("n"))
            if path == "/api/range":
                return data.number_range(integer("start", 1), integer("count", 300))
            if path == "/api/compare":
                return data.compare(integer("a"), integer("b"))
            raise KeyError("unknown API endpoint")

        def send_json(self, payload, status=200):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body)

        def log_message(self, format, *args):
            print(f"{self.address_string()} - {format % args}")

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--limit", type=int, default=1_000_000)
    args = parser.parse_args()
    print(f"Loading structures through {args.limit:,}...")
    data = ExplorerData(args.limit)
    server = ThreadingHTTPServer((args.host, args.port), handler_factory(data))
    print(f"Primepower explorer: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
