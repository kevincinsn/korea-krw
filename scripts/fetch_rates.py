"""Fetch KRW rates from Visa, Mastercard, Bank of Taiwan and Mega Bank.

Writes rates.json. A source that fails keeps its last good value (marked stale)
so the page never shows an empty number without saying why.
Usage: python fetch_rates.py <path/to/rates.json>
"""
import csv
import datetime as dt
import io
import json
import os
import re
import sys

import requests

OUT = sys.argv[1] if len(sys.argv) > 1 else "rates.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
H = {"User-Agent": UA, "Accept": "application/json, text/plain, */*",
     "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8"}
TPE = dt.timezone(dt.timedelta(hours=8))
now_utc = dt.datetime.now(dt.timezone.utc)


def iso(t):
    return t.astimezone(TPE).isoformat(timespec="seconds")


def visa():
    ref = "https://www.visa.com.tw/support/consumer/travel-support/exchange-rate-calculator.html"
    last = None
    # Visa rejects dates later than its own (UTC) date; try UTC today then back.
    for back in range(0, 4):
        d = (now_utc - dt.timedelta(days=back)).strftime("%m/%d/%Y")
        r = requests.get("https://www.visa.com.tw/cmsapi/fx/rates",
                         params={"amount": 10000, "fee": 0, "utcConvertedDate": d,
                                 "exchangedate": d, "fromCurr": "TWD", "toCurr": "KRW"},
                         headers=dict(H, Referer=ref), timeout=30)
        last = f"HTTP {r.status_code}"
        if r.status_code != 200:
            continue
        ov = r.json()["originalValues"]
        # The API's naming is inverted: this call returns KRW -> TWD (KRW spend billed in TWD).
        twd_per_krw = float(ov["fxRateVisa"])
        upd = dt.datetime.fromtimestamp(int(ov["lastUpdatedVisaRate"]), dt.timezone.utc)
        return {"ok": True, "twd_per_krw": twd_per_krw, "krw_per_twd": 1 / twd_per_krw,
                "rate_date": d, "rate_time": iso(upd), "url": r.url}
    raise RuntimeError(last)


def mastercard():
    ref = "https://www.mastercard.us/en-us/personal/get-support/convert-currency.html"
    r = requests.get("https://www.mastercard.us/settlement/currencyrate/conversion-rate",
                     params={"fxDate": "0000-00-00", "transCurr": "KRW", "crdhldBillCurr": "TWD",
                             "bankFee": 0, "transAmt": 10000},
                     headers=dict(H, Referer=ref), timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    d = r.json().get("data") or {}
    rate = float(d["conversionRate"])  # TWD per 1 KRW
    return {"ok": True, "twd_per_krw": rate, "krw_per_twd": 1 / rate,
            "rate_date": d.get("fxDate"), "rate_time": d.get("fxDate"), "url": r.url}


def bot():
    url = "https://rate.bot.com.tw/xrt/flcsv/0/day"
    r = requests.get(url, headers={"User-Agent": UA}, timeout=30, allow_redirects=False)
    if r.status_code != 200 or "text/html" in r.headers.get("content-type", ""):
        raise RuntimeError(f"HTTP {r.status_code}（台銀網站阻擋自動讀取）")
    text = r.content.decode("utf-8-sig", "replace")
    t = None
    m = re.search(r"@(\d{12})", r.headers.get("content-disposition", ""))
    if m:
        t = dt.datetime.strptime(m.group(1), "%Y%m%d%H%M").replace(tzinfo=TPE).isoformat()
    for row in csv.reader(io.StringIO(text)):
        if row and row[0].strip() == "KRW":
            # 幣別,匯率,現金,即期,遠期...,匯率,現金,即期...  (buy block then sell block)
            buy_cash = float(row[2])
            idx = row.index("本行賣出")
            sell_cash = float(row[idx + 1])
            return {"ok": True, "cash_sell_twd_per_krw": sell_cash, "cash_buy_twd_per_krw": buy_cash,
                    "krw_per_twd": 1 / sell_cash, "rate_time": t, "url": url}
    raise RuntimeError("CSV 無 KRW")


def mid():
    """Market mid rate (not Visa/Mastercard). Used only as a clearly labelled estimate."""
    url = "https://open.er-api.com/v6/latest/TWD"
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    j = r.json()
    krw_per_twd = float(j["rates"]["KRW"])
    t = dt.datetime.fromtimestamp(int(j["time_last_update_unix"]), dt.timezone.utc)
    return {"ok": True, "twd_per_krw": 1 / krw_per_twd, "krw_per_twd": krw_per_twd,
            "rate_time": iso(t), "url": url, "note": "市場中價（ExchangeRate-API），非 Visa／Mastercard"}


def ref_fawaz():
    """Comparison reference: open-source daily currency API (fawazahmed0), not a card rate."""
    url = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/twd.json"
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    j = r.json()
    k = float(j["twd"]["krw"])
    return {"ok": True, "twd_per_krw": 1 / k, "krw_per_twd": k, "rate_date": j.get("date"),
            "rate_time": j.get("date"), "url": url}


def ref_cf():
    """Comparison reference: CurrencyFreaks open rates (USD base, daily), TWD/KRW cross."""
    url = "https://open-rates.currencyfreaks.com/rates"
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    j = r.json()
    k = float(j["rates"]["KRW"]) / float(j["rates"]["TWD"])
    return {"ok": True, "twd_per_krw": 1 / k, "krw_per_twd": k, "rate_date": j.get("date"),
            "rate_time": j.get("date"), "url": url}


def mega():
    url = ("https://www.megabank.com.tw/api/client/ExchangeRate/GetRateData"
           "?sc_lang=zh-TW&sc_site=bank-zh-tw&dic_lang=zh-TW")
    r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    j = r.json()
    k = next(x for x in j["rates"] if x["currKey"].startswith("KRW"))
    sell = float(k["cash"]["ask"])
    up = k.get("update") or ""
    t = (dt.datetime.strptime(up, "%Y%m%d%H%M%S").replace(tzinfo=TPE).isoformat()
         if len(up) == 14 else j.get("updateTime"))
    return {"ok": True, "cash_sell_twd_per_krw": sell, "cash_buy_twd_per_krw": float(k["cash"]["bid"]),
            "krw_per_twd": 1 / sell, "rate_time": t, "url": url}


def main():
    old = {}
    if os.path.exists(OUT):
        try:
            with open(OUT, encoding="utf-8") as f:
                old = json.load(f).get("sources", {})
        except Exception:
            old = {}
    out = {"fetched_at": iso(now_utc), "sources": {}}
    for name, fn in [("visa", visa), ("mastercard", mastercard), ("bot", bot), ("mega", mega), ("mid", mid), ("ref_fawaz", ref_fawaz), ("ref_cf", ref_cf)]:
        try:
            v = fn()
            v["fetched_at"] = iso(now_utc)
        except Exception as e:  # keep last good value, flagged
            prev = old.get(name) or {}
            has_prev = bool(prev.get("twd_per_krw") or prev.get("cash_sell_twd_per_krw"))
            v = dict(prev) if has_prev else {}
            v["ok"] = False
            v["stale"] = has_prev
            v["error"] = str(e)[:160]
            v["tried_at"] = iso(now_utc)
        out["sources"][name] = v
        print(name, json.dumps(v, ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
