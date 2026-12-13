"""Eligibility of a candidate remote operation (holdout protocol, amendment 2, item 1).
Checks client identity in the same file instead of trusting method names. Developed on development repositories only.
eligible(text, line, expr, stratum) -> (bool, reason).
"""
import re

HTTP_LIBS = ("axios", "got", "ky", "requests", "httpx", "aiohttp", "superagent", "needle", "node-fetch", "undici")
CLIENT_CTOR = re.compile(r"\baxios\.create\s*\(|\bgot\.extend\s*\(|\bky\.(create|extend)\s*\(|\bhttpx\.(Async)?Client\s*\(|"
                         r"\brequests\.Session\s*\(|\baiohttp\.ClientSession\s*\(|\b(AsyncClient|ClientSession)\s*\(|\binject\s*\(\s*HttpClient\s*\)")
CLIENT_TYPE = re.compile(r"\b(AxiosInstance|httpx\.(Async)?Client|AsyncClient|requests\.Session|aiohttp\.ClientSession|"
                         r"ClientSession|Got|KyInstance|HttpClient)\b")
VERB_METHOD = re.compile(r"((?:[A-Za-z_$][\w$]*\s*\.\s*)*[A-Za-z_$][\w$]*)\s*\.\s*(get|post|put|patch|delete|request|stream|head)"
                         r"\s*(<[^>]*>)?\s*\(")
GLOBAL_FETCH = re.compile(r"(?<![\w$.])(globalThis\.|window\.)?fetch\s*\(")
REQUEST_OBJECT = re.compile(r"""\bmethod\s*:\s*['"`](GET|POST|PUT|PATCH|DELETE)['"`]""", re.I)
URL_FIELD = re.compile(r"""\b(url|path|baseURL|uri|endpoint)\s*[:,]|\(\s*[`'"]https?://|\(\s*\w*(url|uri|endpoint)\w*\s*[,)]""", re.I)
ROUTE = re.compile(r"register\w*Route|\baddRoute\s*\(|\.route\s*\(|^\s*@\w+(\.\w+)*\.(get|post|put|patch|delete|route)\b|"
                   r"\b(app|router|server|fastify|hono|api|r)\s*\.\s*(get|post|put|patch|delete|all|use)\s*\(\s*['\"`]/[^'\"`]*['\"`]\s*,"
                   r"\s*(async\s*)?(\(|function|\w+\s*=>|\w+\s*\))", re.I)
INPROC = re.compile(r"\b(QueryClient|useQueryClient|queryClient|LRUCache|lru|cache|Cache|Map|WeakMap|store|Store|"
                    r"localStorage|sessionStorage|indexedDB|EventEmitter)\b")
SDK_RECEIVER = re.compile(r"((?:this|self)\s*\.\s*)?([A-Za-z_$][\w$]*)((?:\s*\.\s*[A-Za-z_$][\w$]*)*)\s*\.\s*[A-Za-z_$][\w$]*\s*(<[^>]*>)?\s*\(")


def lib_aliases(text):
    """Names under which an HTTP library is imported in this file."""
    names = set()
    for lib in HTTP_LIBS:
        q = re.escape(lib)
        for m in re.finditer(rf"""import\s+(?:\*\s+as\s+)?([\w$]+)[^;\n]*from\s+['"]{q}['"]""", text):
            names.add(m.group(1))
        for m in re.finditer(rf"""([\w$]+)\s*=\s*require\(\s*['"]{q}['"]\s*\)""", text):
            names.add(m.group(1))
        for m in re.finditer(rf"^\s*import\s+{q}(?:\s+as\s+(\w+))?\s*$", text, re.M):
            names.add(m.group(1) or lib)
        if re.search(rf"^\s*from\s+{q}(\.\w+)*\s+import\b", text, re.M):
            names.add(lib)
    return names


def bound_to_client(text, name):
    """True if `name` is bound in this file to an HTTP library client (assignment, `with ... as`, or type)."""
    n = re.escape(name)
    for m in re.finditer(rf"(?:\b|\.){n}\s*(?::\s*([^=\n;]+))?=\s*([^\n;]+)", text):
        if CLIENT_CTOR.search(m.group(2)) or (m.group(1) and CLIENT_TYPE.search(m.group(1))):
            return True
    if re.search(rf"\bwith\s+[^\n]*({CLIENT_CTOR.pattern})[^\n]*\bas\s+{n}\b", text):
        return True
    return bool(re.search(rf"(?:\b|\.){n}\s*[?!]?\s*:\s*({CLIENT_TYPE.pattern})", text))


VERBS = {"GET": {"get"}, "POST": {"post"}, "PUT_PATCH": {"put", "patch"}, "DELETE": {"delete"}}
LIT = re.compile(r"""\bmethod\s*[:=]\s*['"`](GET|POST|PUT|PATCH|DELETE)['"`]|\(\s*['"`](GET|POST|PUT|PATCH|DELETE)['"`]\s*,""", re.I)
URLLIB = re.compile(r"\burllib\.request\.(Request|urlopen)\s*\(|(?<![\w.])(Request|urlopen)\s*\(")


def literals(expr):
    out = set()
    for m in LIT.finditer(expr):
        v = (m.group(1) or m.group(2)).upper()
        out.add("PUT_PATCH" if v in ("PUT", "PATCH") else v)
    return out


def http_identity(text, line, expr, stratum):
    """The verb that put the operation in its stratum must belong to an identified HTTP client."""
    lit = stratum in literals(expr)
    aliases = lib_aliases(text)
    for m in VERB_METHOD.finditer(line):
        parts = [p.strip() for p in m.group(1).split(".")]
        method = m.group(2).lower()
        if not (method in VERBS[stratum] or (method in ("request", "stream") and lit)):
            continue
        if parts[0] in aliases:
            return True, f"library {parts[0]} imported"
        if bound_to_client(text, parts[-1]):
            return True, f"{parts[-1]} bound to an HTTP client"
    if lit and GLOBAL_FETCH.search(line):
        return True, "global fetch with method literal"
    if lit and any(re.search(rf"(?<![\w$.]){re.escape(a)}\s*\(", line) for a in aliases):
        return True, "library function call with method literal"
    if lit and re.search(r"^\s*(import urllib|from urllib)", text, re.M) and URLLIB.search(line):
        return True, "urllib.request with method literal"
    if lit and REQUEST_OBJECT.search(expr) and URL_FIELD.search(expr):
        return True, "request object with method literal and url/path"
    return False, "HTTP client not identified for this verb (e.g. mapping lookup, cache, unidentified wrapper)"


def sdk_identity(text, line):
    m = SDK_RECEIVER.search(line.split("await", 1)[-1])
    if not m:
        return False, "no receiver"
    name = m.group(2)
    if name in ("this", "self") and m.group(3):
        name = m.group(3).split(".")[1].strip()
    n = re.escape(name)
    binds = [b.group(0) for b in re.finditer(rf"(?:\b|\.){n}\s*(?:[?!]?\s*:\s*[^=\n;,)]+)?\s*=\s*[^\n;]+|"
                                             rf"(?:\b|\.){n}\s*[?!]?\s*:\s*[A-Z][\w.<>\[\]| ]*", text)]
    if INPROC.search(name) or any(INPROC.search(b) for b in binds):
        return False, "in-process cache or store"
    if any(re.search(r"=\s*(await\s+)?(new\s+[\w.]+|[\w.]+\s*\()|:\s*[A-Z]", b) for b in binds):
        return True, f"{name} bound to a client object"
    if re.search(rf"\bwith\s+[^\n]*\bas\s+{n}\b", text):
        return True, f"{name} bound by with"
    return False, f"client {name} not bound in this file"


def eligible(text, line, expr, stratum):
    if ROUTE.search(line) or ROUTE.search(expr.split("\n", 1)[0]):
        return False, "server route registration"
    if stratum == "SDK":
        return sdk_identity(text, line)
    return http_identity(text, line, expr, stratum)
