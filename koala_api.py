#!/usr/bin/env python3
import hashlib, random, string, time, requests, urllib3, email.utils, calendar, os
urllib3.disable_warnings()
BASE = "https://uapi.koalaremit.com"
CID = 'e79aabf7eb196886e3d8bdee919dfc93'
SEC = '$2MTbPj$ICDuGFlQCOLgGWEM'
PROXIES = {"http": os.environ.get("KOALA_PROXY", "http://127.0.0.1:7890"),
           "https": os.environ.get("KOALA_PROXY", "http://127.0.0.1:7890")}
if os.environ.get("KOALA_PROXY", "").lower() == "direct":
    PROXIES = None
TOKEN = open('/root/token_current.txt').read().strip() if os.path.exists('/root/token_current.txt') else ""

def _sync_srv_time():
    r = requests.head(BASE + "/user/dictionary/getDictionaryByType", verify=False, timeout=15, proxies=PROXIES)
    return calendar.timegm(email.utils.parsedate_to_datetime(r.headers['Date']).utctimetuple())

_t0 = time.time()
_srv_ts = None
def now_srv():
    global _srv_ts
    if _srv_ts is None:
        _srv_ts = _sync_srv_time()
    return int(_srv_ts + (time.time() - _t0))

def sign(path, ts, nonce):
    return hashlib.md5(f"{CID}&{ts}&{nonce}&{path}&{SEC}".encode()).hexdigest().upper()

def call(method, path, params=None, json_body=None, data=None, files=None, use_token=True, base=BASE+"/user", timeout=25, extra_headers=None, token=None):
    nonce = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    ts = str(now_srv())
    h = {"accept": "application/json, text/plain, */*", "koalaid": "undefined",
         "version": "1.13.10", "platform": "2", "clientid": CID,
         "nonce": nonce, "timestamp": ts, "sign": sign(path, ts, nonce),
         "d": "eyJ2ZXJzaW9uIjoiMS4xMy4xMCJ9", "User-Agent": "okhttp/4.9.2"}
    if use_token: h["token"] = token if token is not None else TOKEN
    if extra_headers: h.update(extra_headers)
    return requests.request(method, base + path, headers=h, params=params,
                            json=json_body, data=data, files=files, verify=False, timeout=timeout,
                            proxies=PROXIES)
