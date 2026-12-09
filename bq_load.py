"""data/daegu_daily.csv 전체를 BigQuery 테이블로 덮어쓰기 (선택 기능)

환경변수
  BQ_TABLE   예: dse-marketing.weather.daegu_daily
  GOOGLE_APPLICATION_CREDENTIALS  서비스계정 키 파일 경로 (로컬은 gcloud 로그인도 가능)
"""
import csv
import os

from google.cloud import bigquery

table = os.environ["BQ_TABLE"]
project = table.split(".")[0]

rows = []
with open(os.path.join("data", "daegu_daily.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        n = lambda k: float(r[k]) if r[k] not in ("", None) else None
        rows.append({
            "stn_id": int(r["지점"]), "stn_nm": r["지점명"], "date": r["일시"],
            "t_avg": n("평균기온(°C)"), "t_min": n("최저기온(°C)"), "t_max": n("최고기온(°C)"),
            "rain_mm": n("일강수량(mm)"), "rh_avg": n("평균 상대습도(%)"),
        })

schema = [
    bigquery.SchemaField("stn_id", "INT64"), bigquery.SchemaField("stn_nm", "STRING"),
    bigquery.SchemaField("date", "DATE"), bigquery.SchemaField("t_avg", "FLOAT64"),
    bigquery.SchemaField("t_min", "FLOAT64"), bigquery.SchemaField("t_max", "FLOAT64"),
    bigquery.SchemaField("rain_mm", "FLOAT64"), bigquery.SchemaField("rh_avg", "FLOAT64"),
]
client = bigquery.Client(project=project)
job = client.load_table_from_json(rows, table, job_config=bigquery.LoadJobConfig(
    schema=schema, write_disposition="WRITE_TRUNCATE"))
job.result()
print(f"BigQuery {table}: {len(rows)}행 적재")
