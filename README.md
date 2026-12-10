# daegu_weather — 대구 일별기온 자동 수집 웹앱

기상청 ASOS 일자료 API로 대구(143) 일별기온을 매일 받아 `data/daegu_daily.csv`에 쌓고,
GitHub Pages(`index.html`)로 보여줍니다.

```
daegu_weather\
├─ collect.py                  ← 수집기 (빈 날짜만 이어 받음, 표준 라이브러리만 사용)
├─ bq_load.py                  ← (선택) BigQuery 적재
├─ index.html                  ← 웹 화면 (GitHub Pages)
├─ data\daegu_daily.csv        ← 쌓이는 데이터 (기상자료개방포털 CSV와 같은 컬럼명, UTF-8)
├─ data\meta.json              ← 마지막 갱신 정보
├─ .github\workflows\collect.yml  ← 매일 11:23, 17:23(한국시간) 자동 실행
├─ 01_수집_로컬실행.bat
└─ 02_웹앱_로컬보기.bat
```

## 처음 설정 (한 번만)

0. **워크플로 파일 옮기기**: 맨 위 `collect.yml`을 `.github\workflows\collect.yml`로 옮기기 (원격으로는 .github 폴더에 쓸 수 없어서 밖에 둠)
1. **API 활용신청**: 공공데이터포털에서 「기상청_지상(종관, ASOS) 일자료 조회서비스」 활용신청.
   기존 공공데이터포털 인증키를 그대로 씁니다.
2. **GitHub 저장소 만들기**: 이 폴더를 새 저장소(예: `ghfkd0901/daegu-weather`)로 push.
3. **시크릿 등록**: 저장소 Settings → Secrets and variables → Actions → `KMA_API_KEY`에 인증키(Decoding 키) 입력.
4. **Pages 켜기**: Settings → Pages → Branch `main` / `(root)`.
5. **첫 실행**: Actions 탭 → 「대구 일별기온 수집」 → Run workflow.
   CSV가 없으면 1996-01-01부터 전부 받습니다(1~2분).

이후엔 매일 자동으로 전날 기온이 추가되고 커밋됩니다. 매일 커밋이 생기니 60일 비활성으로 스케줄이 꺼지는 문제도 없습니다.

## 선택: BigQuery에도 쌓기

- 시크릿 `GCP_SA_KEY`: 서비스계정 키 JSON 전체
- 변수(Variables) `BQ_TABLE`: `dse-marketing.sales.pbi_ref_weather_daily`
  (Power BI 마트·판매량 분석이 쓰는 테이블. 2020-01-01 이후를 date·avg_temp·max_temp·min_temp 로 매일 덮어씀.
   data_uploader 의 월간 업로드는 더 이상 기온을 올리지 않음)

둘 다 있으면 매 실행 때 CSV 전체로 테이블을 덮어씁니다(약 1.1만 행이라 비용 거의 없음).

## 로컬에서

- `01_수집_로컬실행.bat`: 로컬에서 수집 (환경변수 `KMA_API_KEY` 필요. bat 안에 직접 적어도 됨 — 단, 그 bat은 커밋하지 말 것)
- `02_웹앱_로컬보기.bat`: http://localhost:8000 에서 화면 확인

## 다른 지점 추가하려면

`STN_ID` 환경변수로 지점을 바꿀 수 있습니다(예: 포항 138, 안동 136). 여러 지점을 동시에 쌓고 싶으면 말씀 주세요.
