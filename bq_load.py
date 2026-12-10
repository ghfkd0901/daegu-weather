"""data/daegu_daily.csv → BigQuery pbi_ref_weather_daily 덮어쓰기

Power BI 마트·판매량 분석이 쓰는 테이블과 같은 모양으로 올린다.
  컬럼: date(DATE), avg_temp, max_temp, min_temp (FLOAT64)
  범위: START(2020-01-01) 이후 — Power BI 날짜 테이블 시작과 동일
        (data_uploader/build_local_mart.py 의 START 와 맞춰 둘 것)

환경변수
  BQ_TABLE   예: dse-marketing.sales.pbi_ref_weather_daily
  GOOGLE_APPLICATION_CREDENTIALS  서비스계정 키 파일 경로 (로컬은 gcloud 로그인도 가능)
"""
import csv
import os

from google.cloud import bigquery

START = "2020-01-01"
table = os.environ["BQ_TABLE"]
project = table.split(".")[0]


def num(v):
    return float(v) if v not in ("", None) else None


rows = {}
with open(os.path.join("data", "daegu_daily.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        d = r["일시"]
        if d < START:
            continue
        rows[d] = {"date": d, "avg_temp": num(r["평균기온(°C)"]),
                   "max_temp": num(r["최고기온(°C)"]), "min_temp": num(r["최저기온(°C)"])}
rows = [rows[d] for d in sorted(rows) if rows[d]["avg_temp"] is not None]

schema = [
    bigquery.SchemaField("date", "DATE"), bigquery.SchemaField("avg_temp", "FLOAT64"),
    bigquery.SchemaField("max_temp", "FLOAT64"), bigquery.SchemaField("min_temp", "FLOAT64"),
]
client = bigquery.Client(project=project)
job = client.load_table_from_json(rows, table, job_config=bigquery.LoadJobConfig(
    schema=schema, write_disposition="WRITE_TRUNCATE"))
job.result()
print(f"BigQuery {table}: {len(rows)}행 적재 ({rows[0]['date']} ~ {rows[-1]['date']})")
