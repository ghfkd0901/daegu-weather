"""대구(ASOS 143) 일별기온 수집기

- 기상청 ASOS 일자료 API(공공데이터포털)로 data/daegu_daily.csv 마지막 날짜 다음날부터
  어제(한국시간)까지 빈 구간만 받아서 이어 붙입니다.
- CSV가 없으면 START_DATE(기본 1996-01-01)부터 전부 받습니다.
- 컬럼은 기상자료개방포털에서 내려받는 CSV와 같은 이름을 씁니다(기존 코드 재사용 가능).

환경변수
  KMA_API_KEY  공공데이터포털 인증키(Decoding 키 권장, Encoding 키도 동작)
  STN_ID       관측지점 번호 (기본 143 = 대구)
  START_DATE   CSV가 없을 때 처음 받을 날짜 (기본 1996-01-01)
"""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API_URL = "https://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList"
CSV_PATH = os.path.join("data", "daegu_daily.csv")
META_PATH = os.path.join("data", "meta.json")

# (CSV 컬럼명, API 필드명)
FIELDS = [
    ("지점", "stnId"),
    ("지점명", "stnNm"),
    ("일시", "tm"),
    ("평균기온(°C)", "avgTa"),
    ("최저기온(°C)", "minTa"),
    ("최고기온(°C)", "maxTa"),
    ("일강수량(mm)", "sumRn"),
    ("평균 상대습도(%)", "avgRhm"),
]
COLS = [c for c, _ in FIELDS]
KST = dt.timezone(dt.timedelta(hours=9))


def api_key():
    key = os.environ.get("KMA_API_KEY", "").strip()
    if not key:
        sys.exit("KMA_API_KEY 환경변수가 없습니다.")
    # Encoding 키를 넣어도 이중 인코딩되지 않도록 한 번 풀어줌
    return urllib.parse.unquote(key)


def fetch(start: dt.date, end: dt.date, stn: str):
    """start~end 구간을 페이지 단위로 모두 받아 dict 리스트로 반환"""
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({
            "serviceKey": api_key(), "pageNo": page, "numOfRows": 999,
            "dataType": "JSON", "dataCd": "ASOS", "dateCd": "DAY",
            "startDt": start.strftime("%Y%m%d"), "endDt": end.strftime("%Y%m%d"),
            "stnIds": stn,
        })
        for attempt in range(3):
            try:
                with urllib.request.urlopen(f"{API_URL}?{q}", timeout=60) as r:
                    text = r.read().decode("utf-8")
                break
            except Exception as e:  # 네트워크 일시 오류 재시도
                if attempt == 2:
                    raise
                print(f"  재시도({attempt + 1}) {e}")
                time.sleep(5)
        try:
            res = json.loads(text)["response"]
        except (ValueError, KeyError):
            # 키 오류 등은 XML로 옴
            sys.exit(f"API 응답 오류:\n{text[:500]}")
        code = res["header"]["resultCode"]
        if code == "03":  # NO_DATA
            return rows
        if code != "00":
            sys.exit(f"API 오류 {code}: {res['header'].get('resultMsg')}")
        body = res["body"]
        items = body["items"]["item"] if body.get("items") else []
        if isinstance(items, dict):
            items = [items]
        rows += items
        if page * 999 >= int(body.get("totalCount", 0)):
            return rows
        page += 1


def load_csv():
    if not os.path.exists(CSV_PATH):
        return []
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save_csv(rows):
    os.makedirs("data", exist_ok=True)
    with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)


def main():
    stn = os.environ.get("STN_ID", "143")
    yesterday = dt.datetime.now(KST).date() - dt.timedelta(days=1)

    existing = load_csv()
    by_date = {r["일시"]: r for r in existing}
    if existing:
        start = dt.date.fromisoformat(max(by_date)) + dt.timedelta(days=1)
    else:
        start = dt.date.fromisoformat(os.environ.get("START_DATE", "1996-01-01"))

    if start > yesterday:
        print(f"이미 최신입니다 (마지막 {start - dt.timedelta(days=1)}).")
        added = 0
    else:
        print(f"수집 구간: {start} ~ {yesterday}")
        added, cur = 0, start
        while cur <= yesterday:  # 1년 단위로 끊어서 요청
            end = min(dt.date(cur.year, 12, 31), yesterday)
            items = fetch(cur, end, stn)
            for it in items:
                row = {c: (it.get(k) or "").strip() for c, k in FIELDS}
                if row["일시"] and row["일시"] not in by_date:
                    by_date[row["일시"]] = row
                    added += 1
            print(f"  {cur} ~ {end}: {len(items)}건")
            cur = end + dt.timedelta(days=1)
        save_csv([by_date[d] for d in sorted(by_date)])

    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump({
            "updated_at": dt.datetime.now(KST).isoformat(timespec="seconds"),
            "last_date": max(by_date) if by_date else None,
            "rows": len(by_date),
            "added": added,
            "station": stn,
        }, f, ensure_ascii=False, indent=2)
    print(f"추가 {added}건, 전체 {len(by_date)}건, 마지막 날짜 {max(by_date) if by_date else '-'}")


if __name__ == "__main__":
    main()
