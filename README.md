# Atlanta Crime Data Pipeline

[English](#english) · [한국어](#korean)

## English

This project will build a scheduled AWS batch pipeline that turns public Atlanta crime records into a dataset for SQL analysis. The data comes from Atlanta's public ArcGIS crime records API. The first analysis will summarize reported records by police zone, offense category, and report month.

### Pipeline Design

| Stage | Tools | Planned implementation |
| --- | --- | --- |
| 1. Ingestion | Python, AWS Lambda, Amazon EventBridge Scheduler | Fetch records for a specified report date range. Paginate through the API results and log the requested range and records received. |
| 2. Raw storage | Amazon S3 | Store extracted records as CSV before business transformations. Organize files by processing date and use a consistent object key for reruns of the same batch. Publish the raw file only after all pages have been fetched successfully. |
| 3. Transformation | AWS Glue, Parquet | Standardize column names and types, parse report dates, and normalize categorical values. Write validated records as Parquet in a separate S3 location partitioned by report month. |
| 4. Data quality | AWS Glue, Amazon CloudWatch Logs | Check required columns, missing incident numbers, invalid report dates, and duplicate record keys. Log input, accepted, and rejected row counts. Verify the source record key before applying deduplication and stop publication when a required column is missing. |
| 5. Querying | AWS Glue Data Catalog, Amazon Athena | Register the curated dataset and query trends by police zone, offense category, and month. Report record counts and distinct incident counts separately where applicable. |

### Implementation Checklist

- [ ] Fetch a bounded date range from the ArcGIS API, save it to S3, and verify the raw row count in Athena.
- [ ] Define the record key and validate the transformation with sample records.
- [ ] Publish the curated Parquet dataset and save example Athena queries.
- [ ] Schedule ingestion and use AWS Step Functions to run transformation after successful ingestion.
- [ ] Verify that retrying a batch or rerunning a backfill produces consistent results without appending duplicate records.

---

<a id="korean"></a>

## 한국어

애틀랜타의 공개 범죄 신고 기록을 SQL로 분석할 수 있도록 정기 실행되는 AWS 배치 파이프라인을 구축하는 프로젝트다. 데이터는 애틀랜타의 공개 ArcGIS 범죄 기록 API에서 가져온다. 첫 분석에서는 경찰 관할 구역, 범죄 유형, 신고 월별로 신고 기록 건수를 집계한다.

### 파이프라인 설계

| 단계 | 사용 기술 | 구현 계획 |
| --- | --- | --- |
| 1. 수집 | Python, AWS Lambda, Amazon EventBridge Scheduler | 지정된 신고일 범위의 기록을 가져온다. API 페이지를 순회하며 요청한 날짜 범위와 수집한 행 수를 로그에 남긴다. |
| 2. 원본 저장 | Amazon S3 | 업무 규칙을 적용하기 전의 추출 데이터를 CSV로 저장한다. 처리 날짜별로 파일을 정리하고, 같은 배치를 다시 실행할 때는 동일한 객체 키를 사용한다. 모든 페이지를 성공적으로 수집한 뒤 원본 파일을 저장한다. |
| 3. 변환 | AWS Glue, Parquet | 컬럼 이름과 데이터 타입을 표준화하고 신고일을 날짜 형식으로 변환한다. 범주형 값을 정리한 뒤, 검증을 통과한 행을 별도 S3 경로에 신고 월별로 파티셔닝해 Parquet으로 저장한다. |
| 4. 품질 검사 | AWS Glue, Amazon CloudWatch Logs | 필수 컬럼 누락, 사건 번호 누락, 잘못된 신고 날짜, 레코드 키 중복을 검사한다. 입력·통과·제외 행 수를 로그에 남긴다. 중복 제거 전에 원본 레코드를 식별하는 키를 확인하고, 필수 컬럼이 누락된 배치는 분석용 데이터를 게시하지 않는다. |
| 5. 조회 | AWS Glue Data Catalog, Amazon Athena | 분석용 데이터를 카탈로그에 등록하고 경찰 관할 구역, 범죄 유형, 월별 추이를 SQL로 조회한다. 필요한 경우 신고 기록 행 수와 고유 사건 수를 각각 집계한다. |

### 구현 체크리스트

- [ ] ArcGIS API에서 지정한 날짜 범위의 데이터를 수집해 S3에 저장하고 Athena에서 원본 행 수를 확인한다.
- [ ] 레코드의 고유 키를 정의하고 샘플 데이터로 변환과 품질 검사를 검증한다.
- [ ] 분석용 Parquet 데이터셋을 만들고 Athena 예제 쿼리를 저장한다.
- [ ] 수집을 예약하고, AWS Step Functions로 수집 성공 후 변환이 시작되도록 연결한다.
- [ ] 같은 배치를 재시도하거나 과거 데이터를 다시 적재해도 중복 행 없이 일관된 결과가 나오는지 확인한다.
