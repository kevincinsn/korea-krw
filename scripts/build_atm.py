"""Turn the raw OSM collection (atm_poi.json) into the app's data/atm.json.

Usage: python build_atm.py <atm_poi.json> <out atm.json>
"""
import json
import re
import sys

SRC, OUT = sys.argv[1], sys.argv[2]

# id, day group, Chinese name, OSM place key (as collected), fixed coords when geocoding is wrong, note
PLACES = [
    ("pus", "12/24 抵達・12/28 返台", "金海國際機場 國際線", "김해국제공항 국제선", None,
     "入境大廳有 BNK 釜山銀行、新韓銀行 Global ATM（24 小時），落地先領第一筆。"),
    ("hotel", "住宿（4 晚）", "龜浦棕點飯店 Brown Dot Gupo", "브라운도트호텔 구포", None,
     "往南步行約 6～7 分到龜浦站一帶；往北約 8～9 分到德川站圓環（KB、BNK、新韓）。"),
    ("bulguksa", "Day1 12/24 慶州", "佛國寺", "불국사", None, "景區內幾乎沒有銀行 ATM，進慶州市區前先備現金。"),
    ("woljeong", "Day1 12/24 慶州", "月精橋", "월정교", None, ""),
    ("cheomseong", "Day1 12/24 慶州", "瞻星台", "첨성대", (35.83472, 129.21902), ""),
    ("hwangni", "Day1 12/24 慶州", "皇理團路", "황리단길", None, ""),
    ("eworld", "Day2 12/25 大邱", "E-World 樂園（83 塔）", "이월드 대구", None, "12/25 聖誕節銀行臨櫃休息，ATM 照常。"),
    ("cheongna", "Day2 12/25 大邱", "青蘿丘陵（近代胡同）", "청라언덕 대구", None, ""),
    ("dongseong", "Day2 12/25 大邱", "東城路商圈", "동성로 대구", None, ""),
    ("mipo", "Day3 12/26 釜山海線", "尾浦站（海雲台藍線公園）", "미포정거장 해운대블루라인파크", None, ""),
    ("cheongsapo", "Day3 12/26 釜山海線", "青沙浦踏石展望台", "청사포 다릿돌전망대", None, ""),
    ("yonggung", "Day3 12/26 釜山海線", "海東龍宮寺", "해동용궁사", None, "寺區周邊 ATM 少，攤販多收現金。"),
    ("lotte", "Day3 12/26 釜山海線", "樂天 Premium Outlet 東釜山", "롯데프리미엄아울렛 동부산점", None, "刷卡＋退稅主戰場，結帳選韓元。"),
    ("gamcheon", "Day4 12/27 釜山市區", "甘川文化村", "감천문화마을", None, ""),
    ("history", "Day4 12/27 釜山市區", "釜山近現代歷史館", "부산근현대역사관", None, ""),
    ("yongdusan", "Day4 12/27 釜山市區", "龍頭山公園", "용두산공원", None, ""),
    ("gukje", "Day4 12/27 釜山市區", "國際市場", "국제시장 부산", None, "現金需求最高的一天，南浦洞一帶銀行 ATM 集中。"),
    ("biff", "Day4 12/27 釜山市區", "BIFF 廣場", "BIFF광장", None, ""),
    ("jangnim", "Day5 12/28", "長林浦口", "장림포구", None, "郊區 ATM 少，前一天先領好。"),
    ("haenyeo", "Day5 12/28", "影島海女村（中里）", "영도 해녀촌 (중리)", None, "海女村多收現金。"),
    ("gaya", "Day5 12/28", "金海伽倻主題公園", "김해가야테마파크", None, ""),
]

DROP = r"취업정보|^한국은행$|파산자"
# Airport ATMs that OpenStreetMap lacks. Placed at the terminal building; the note says where inside.
CURATED = {
    "pus": [
        {"t": "atm", "bank": "BNK", "zh": "BNK 釜山銀行 Global ATM（入境大廳）", "ko": "BNK부산은행 김해공항 국제선",
         "lat": 35.17335, "lon": 128.94600, "osm": "curated/pus-bnk-arr",
         "note": "國際線 1 樓入境大廳（交接資料：3～4 號門旁），24 小時，繁中介面；現場以指標為準"},
        {"t": "atm", "bank": "BNK", "zh": "BNK 釜山銀行 Global ATM（出境大廳）", "ko": "BNK부산은행 김해공항 국제선 출국장",
         "lat": 35.17345, "lon": 128.94570, "osm": "curated/pus-bnk-dep",
         "note": "國際線 2 樓出境大廳，回程前可補領；現場以指標為準"},
    ],
}

# Traditional Chinese (Taiwan usage) for every Korean name in the data. Names not
# listed here stay in Korean and are marked as the original name in the app.
ZH_NAMES = {
    "BNK부산은행 김해공항 국제선": "BNK釜山銀行 金海機場國際線",
    "BNK부산은행 김해공항 국제선 출국장": "BNK釜山銀行 金海機場國際線出境大廳",
    "CU 남산그린점": "CU 南山Green店",
    "GS25 신창점": "GS25 新昌店",
    "DGB대구은행 대신동지점": "iM銀行（原大邱銀行） 大新洞分行",
    "대구은행": "iM銀行（原大邱銀行）",
    "iM뱅크": "iM銀行（原大邱銀行）",
    "IBK기업은행": "IBK企業銀行",
    "중소기업은행": "IBK企業銀行",
    "KB국민은행": "KB國民銀行",
    "NH농협은행": "NH農協銀行",
    "SC제일은행": "渣打第一銀行",
    "신한은행": "新韓銀行",
    "우리은행": "友利銀行",
    "하나은행": "韓亞銀行",
    "한국씨티은행": "韓國花旗銀行",
    "경주지점": "慶州分行",
    "고려상호저축은행": "高麗相互儲蓄銀行",
    "부산 HK저축은행": "釜山 HK儲蓄銀行",
    "부산솔로몬상호저축은행": "釜山Solomon相互儲蓄銀行",
    "우리상호저축은행": "友利相互儲蓄銀行",
    "유니온상호저축은행": "Union相互儲蓄銀行",
    "흥국상호저축은행": "興國相互儲蓄銀行",
    "남산 새마을금고 본점": "南山新村金庫 總行",
    "북성새마을금고": "北城新村金庫",
    "북성신협 남산천지점": "北城信協 南山川分行",
    "대구경북능금농협": "大邱慶北蘋果農協",
    "한국양계농협 달구벌지점": "韓國養雞農協 達句伐分行",
    "동부산농협": "東釜山農協",
    "서부산농협": "西釜山農協",
    "로얄환전": "Royal換錢所",
    "우리환전소 남포점": "友利換錢所 南浦店",
    "중앙환전": "中央換錢所",
    "세븐일레븐": "7-ELEVEN",
    "이마트24": "emart24",
    "釜山換銭": "釜山換錢所",
    "ヨンシン両替": "換錢所（日文招牌）",
    "money exchange": "換錢所",
    "KDB": "KDB產業銀行",
}
HANGUL = re.compile(r"[가-힣]")


def name_zh(item):
    """Set zh (Chinese) and ko (original name, used for copy/search)."""
    orig = item.get("ko") or item.get("name")
    if not orig:
        return
    item["ko"] = orig
    if orig in ZH_NAMES:
        item["zh"] = ZH_NAMES[orig]
    elif HANGUL.search(orig) and not item.get("zh"):
        item["raw"] = 1  # untranslated: app shows the Korean with a note


BANK_RULES = [
    ("SAV", r"저축은행"),
    ("NHL", r"(?<!NH)농협(?!은행)|능금농협|양계농협"),
    ("KB", r"국민|KB|kookmin"),
    ("SH", r"신한|shinhan"),
    ("WR", r"우리은행|woori"),
    ("HN", r"하나|hana|KEB"),
    ("BNK", r"부산은행|busan ?bank|BNK ?부산|^BNK$"),
    ("KN", r"경남은행|kyongnam|gyeongnam"),
    ("IM", r"대구은행|iM ?뱅크|iM ?bank|DGB|daegu ?bank"),
    ("IBK", r"기업은행|IBK"),
    ("NH", r"농협|NH|nonghyup"),
    ("POST", r"우체국|post ?office|korea ?post"),
    ("SC", r"SC ?제일|standard ?chartered"),
    ("CITI", r"씨티|citi"),
    ("SU", r"수협|suhyup"),
    ("MG", r"새마을|MG ?금고|saema-?eul"),
    ("CU", r"신협|credit ?union"),
    ("KDB", r"산업은행|KDB"),
]
CVS_RULES = [("GS25", r"GS ?25"), ("CU", r"^CU$|씨유|CU\b"), ("7-Eleven", r"세븐 ?일레븐|세븐|7-?eleven"),
             ("emart24", r"이마트 ?24|emart ?24"), ("MINISTOP", r"미니스톱|ministop")]
CVS_ZH = {"GS25": "GS25", "CU": "CU", "7-Eleven": "7-ELEVEN", "emart24": "emart24", "MINISTOP": "MINISTOP"}


def text_of(p):
    return " ".join(str(p.get(k) or "") for k in ("brand", "operator", "name", "name:ko", "name:en"))


def bank_of(p):
    t = text_of(p)
    for key, rx in BANK_RULES:
        if re.search(rx, t, re.I):
            return key
    return "OTHER"


def cvs_of(p):
    t = text_of(p)
    for key, rx in CVS_RULES:
        if re.search(rx, t, re.I):
            return key
    return None


def main():
    raw = json.load(open(SRC, encoding="utf-8"))
    by = {p["place"]: p for p in raw["places"]}
    out = {"generated": raw.get("generated"), "radius_m": raw.get("radius_m", 800), "places": []}
    import math

    def dist(a, b, c, d):
        R = 6371000
        p1, p2 = math.radians(a), math.radians(c)
        h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
        return round(2 * R * math.asin(math.sqrt(h)))

    for pid, day, zh, key, fix, note in PLACES:
        src = by.get(key) or {}
        lat, lon = (fix if fix else (src.get("lat"), src.get("lon")))
        if lat is None:
            print("MISSING", key)
            continue
        pois, seen = [], set()
        for p in src.get("poi", []):
            d = dist(lat, lon, p["lat"], p["lon"])
            if d > 800:
                continue
            typ = p["type"]
            if typ in ("bank", "atm") and re.search(DROP, (p.get("name") or "").strip()):
                continue
            item = {"lat": round(p["lat"], 6), "lon": round(p["lon"], 6), "d": d, "osm": p.get("osm"),
                    "name": (p.get("name") or "").strip("# ") or None, "ko": p.get("name:ko"), "en": p.get("name:en")}
            if typ == "bank":
                item.update(t="bank", bank=bank_of(p))
            elif typ == "atm":
                item.update(t="atm", bank=bank_of(p))
            elif typ == "bureau_de_change":
                item.update(t="fx")
            else:
                c = cvs_of(p)
                if not c:
                    continue  # small independent shops: no reliable ATM
                nm = (p.get("name") or "").strip()
                rx = dict(CVS_RULES)[c]
                # keep a branch name (e.g. "GS25 황남점"), drop a bare repeat of the brand
                suffix = re.sub(rx, "", nm, flags=re.I).strip(" -") if nm else ""
                item.update(t="cvs", chain=c, zh=CVS_ZH[c] + (" " + suffix if suffix else ""))
            if re.search(r"환전기|무인환전|exchange machine|kiosk", text_of(p), re.I):
                item["t"] = "fx"
            if item["t"] != "cvs" or HANGUL.search(item.get("name") or "") or item.get("ko"):
                name_zh(item)
            k = (item["t"], round(item["lat"], 4), round(item["lon"], 4))
            if k in seen:
                continue
            seen.add(k)
            pois.append(item)
        for c in CURATED.get(pid, []):
            pois.append(dict(c, d=dist(lat, lon, c["lat"], c["lon"])))
        pois.sort(key=lambda x: x["d"])
        out["places"].append({"id": pid, "day": day, "zh": zh, "ko": key, "lat": lat, "lon": lon,
                              "note": note, "pois": pois})
        print(pid, len(pois))
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
