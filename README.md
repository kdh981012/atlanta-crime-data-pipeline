# Atlanta Crime Data Pipeline

[English](#english) · [한국어](#korean)

## English

This project will build a scheduled AWS batch pipeline that turns public Atlanta crime records into a dataset for SQL analysis. The data comes from Atlanta's public ArcGIS crime records API. The first analysis will summarize reported records by police zone, offense category, and report month.

### Pipeline Design

| Stage | Tools | Planned implementation |
| --- | --- | --- |
| 0. Orchestration | AWS Step Functions, Amazon EventBridge Scheduler | Define a state machine that runs ingestion → transformation → data quality checks → catalog update. Add retries with exponential backoff and failure branches to each step. |
| 1. Ingestion | Python, AWS Lambda, Amazon EventBridge Scheduler | Fetch records for a specified report date range. Paginate through the API results and log the requested range and records received. |
| 2. Raw storage | Amazon S3 | Store extracted records as CSV before business transformations. Organize files by processing date and use a consistent object key for reruns of the same batch. Publish the raw file only after all pages have been fetched successfully. |
| 3. Transformation | AWS Glue, Parquet | Standardize column names and types, parse report dates, and normalize categorical values. Write validated records as Parquet in a separate S3 location partitioned by report month. |
| 4. Data quality | AWS Glue, Amazon CloudWatch Logs | Check required columns, missing incident numbers, invalid report dates, and duplicate record keys. Log input, accepted, and rejected row counts. Verify the source record key before applying deduplication and stop publication when a required column is missing. |
| 5. Querying | AWS Glue Data Catalog, Amazon Athena | Register the curated dataset and query trends by police zone, offense category, and month. Report record counts and distinct incident counts separately where applicable. |
| 6. Monitoring and alerts | Amazon CloudWatch Alarms, Amazon SNS | Send an email through SNS when ingestion fails, a data quality check fails, or the rejected-row ratio exceeds a threshold. Record run duration and processed row counts as CloudWatch metrics. |
| 7. Visualization | Amazon QuickSight | Connect the Athena dataset and build a dashboard showing trends by police zone, offense category, and month. |

### Design Decisions

- **Incremental Ingestion**: Use ReportDate as the incremental ingestion column and maintain a watermark representing the end timestamp (UTC) of the last successful ingestion window. Advance the watermark only after successful ingestion, record key validation, and raw data storage, or after a valid empty response. Store the watermark in a local JSON file during development and migrate it to S3 or SSM Parameter Store for AWS deployment.
- **Lookback Window**: Apply a configurable 30-day lookback window to capture late-arriving records and historical updates. Since the source API does not expose a reliable last-modified timestamp, changes outside the lookback window cannot be automatically detected. The initial window size is based on the current data volume and can be adjusted as source behavior is better understood.
- **Historical Backfill**: Support manual re-ingestion of specified historical date ranges to recover missing records or capture updates outside the lookback window. Backfill operations should not modify the daily ingestion watermark.
- **Deduplication and Idempotency**: Use OBJECTID as the source record key and preserve the extracted records in the raw storage layer. Resolve overlapping records during transformation by retaining the latest ingested version of each record. Ensure that batch retries and overlapping ingestion windows do not introduce duplicate records into the curated dataset.
- **Schema Change Handling**: Detect upstream column changes with a Glue Crawler or Schema Registry and send an alert, so the pipeline does not break silently.
- **Quarantine Storage**: Do not discard rows that fail data quality checks. Write them to a separate S3 path (quarantine) together with the rejection reason.
- **Partition Design**: Document why the pipeline partitions by report month, and compare Athena scan volume before and after the Parquet conversion.
### Security and Operations

- **IaC**: Define the entire infrastructure with AWS CDK or CloudFormation.
- **Security**: Use least-privilege IAM roles per service, S3 bucket encryption (SSE-KMS), and Block Public Access.
- **Cost management**: Set up AWS Budgets alerts and an S3 Lifecycle policy that moves raw CSV files to Glacier after a defined period.
- **CI/CD**: Automate Lambda and Glue script tests with GitHub Actions.

### Implementation Checklist

- [ ] Fetch a bounded date range from the ArcGIS API, save it to S3, and verify the raw row count in Athena.
- [ ] Define the record key and validate the transformation with sample records.
- [ ] Publish the curated Parquet dataset and save example Athena queries.
- [ ] Schedule ingestion and use AWS Step Functions to run transformation after successful ingestion.
- [ ] Verify that retrying a batch or rerunning a backfill produces consistent results without appending duplicate records.
- [x] Implement incremental ingestion and verify watermark persistence, duplicate execution prevention, missed-window recovery, failure handling, and valid empty responses.
- [ ] Implement a configurable lookback window to capture late-arriving and updated records.
- [ ] Verify that overlapping ingestion windows do not introduce duplicate records into the curated dataset.
- [ ] Support historical backfill without modifying the daily ingestion watermark.
- [ ] Feed deliberately bad data through the pipeline and verify that the quality check fails, rows land in quarantine, and an SNS alert is sent.
- [ ] Verify that a single `cdk deploy` recreates the entire environment.
- [ ] Include an architecture diagram and the Athena scan-volume comparison in the README.
- [ ] Include a QuickSight dashboard screenshot in the README.
---

<a id="korean"></a>

## 한국어

애틀랜타의 공개 범죄 신고 기록을 SQL로 분석할 수 있도록 정기 실행되는 AWS 배치 파이프라인을 구축하는 프로젝트다. 데이터는 애틀랜타의 공개 ArcGIS 범죄 기록 API에서 가져온다. 첫 분석에서는 경찰 관할 구역, 범죄 유형, 신고 월별로 신고 기록 건수를 집계한다.

### 파이프라인 설계

| 단계 | 사용 기술 | 구현 계획 |
| --- | --- | --- |
| 0. 오케스트레이션 | AWS Step Functions, Amazon EventBridge Scheduler | 수집 → 변환 → 품질 검사 → 카탈로그 갱신 순서로 상태 머신을 구성한다. 각 단계에 재시도(지수 백오프)와 실패 시 분기 처리를 둔다. |
| 1. 수집 | Python, AWS Lambda, Amazon EventBridge Scheduler | 지정된 신고일 범위의 기록을 가져온다. API 페이지를 순회하며 요청한 날짜 범위와 수집한 행 수를 로그에 남긴다. |
| 2. 원본 저장 | Amazon S3 | 업무 규칙을 적용하기 전의 추출 데이터를 CSV로 저장한다. 처리 날짜별로 파일을 정리하고, 같은 배치를 다시 실행할 때는 동일한 객체 키를 사용한다. 모든 페이지를 성공적으로 수집한 뒤 원본 파일을 저장한다. |
| 3. 변환 | AWS Glue, Parquet | 컬럼 이름과 데이터 타입을 표준화하고 신고일을 날짜 형식으로 변환한다. 범주형 값을 정리한 뒤, 검증을 통과한 행을 별도 S3 경로에 신고 월별로 파티셔닝해 Parquet으로 저장한다. |
| 4. 품질 검사 | AWS Glue, Amazon CloudWatch Logs | 필수 컬럼 누락, 사건 번호 누락, 잘못된 신고 날짜, 레코드 키 중복을 검사한다. 입력·통과·제외 행 수를 로그에 남긴다. 중복 제거 전에 원본 레코드를 식별하는 키를 확인하고, 필수 컬럼이 누락된 배치는 분석용 데이터를 게시하지 않는다. |
| 5. 조회 | AWS Glue Data Catalog, Amazon Athena | 분석용 데이터를 카탈로그에 등록하고 경찰 관할 구역, 범죄 유형, 월별 추이를 SQL로 조회한다. 필요한 경우 신고 기록 행 수와 고유 사건 수를 각각 집계한다. |
| 6. 모니터링·알림 | Amazon CloudWatch Alarms, Amazon SNS | 수집 실패, 품질 검사 실패, 제외 행 비율 임계치 초과 시 SNS로 이메일을 발송한다. 실행 시간과 처리 행 수를 CloudWatch 메트릭으로 기록한다. |
| 7. 시각화 | Amazon QuickSight | Athena 데이터셋을 연결해 관할 구역별·범죄 유형별·월별 추이 대시보드를 만든다. |

### 설계 결정

- **증분 수집 (Incremental Ingestion)**: ReportDate를 증분 수집 기준 컬럼으로 사용하고, 마지막으로 성공한 수집 범위의 종료 시점(UTC)을 워터마크로 관리한다. 데이터 수집, 레코드 키 검증 및 원본 데이터 저장이 성공했거나 정상적인 0건 응답을 받은 경우에만 워터마크를 갱신한다. 개발 환경에서는 로컬 JSON 파일에 저장하고, AWS 배포 시 S3 또는 SSM Parameter Store로 이전한다.
- **과거 데이터 재조회 (Lookback Window)**: 지연 등록 및 과거 데이터 수정에 대응하기 위해 설정 가능한 30일의 Lookback Window를 적용한다. 원본 API에서 신뢰할 수 있는 최종 수정 시점 컬럼을 제공하지 않으므로, Lookback Window 범위 밖에서 발생한 변경 사항은 자동으로 감지할 수 없다. 초기 기간은 현재 데이터 수집량을 기준으로 설정하며, 향후 원본 데이터의 변경 특성에 따라 조정할 수 있다.
- **과거 데이터 재수집 (Historical Backfill)**: 누락된 데이터를 복구하거나 Lookback Window 범위 밖의 변경 사항을 반영하기 위해 특정 과거 날짜 범위를 지정하여 수동으로 재수집할 수 있도록 한다. Backfill 실행은 일일 증분 수집 워터마크에 영향을 주지 않도록 설계한다.
- **중복 제거 및 멱등성 (Deduplication & Idempotency)**: OBJECTID를 원본 레코드 식별 키로 사용하고, 수집한 데이터는 원본 저장 계층에 보존한다. 변환 단계에서 동일한 레코드의 가장 최근 수집 버전을 유지하여 중복을 제거한다. 배치 재시도 및 수집 기간 중복에도 최종 분석용 데이터셋에 중복 레코드가 발생하지 않도록 한다.
- **스키마 변경 대응**: API 컬럼이 바뀌어도 파이프라인이 깨지지 않도록 Glue Crawler 또는 Schema Registry로 변경을 감지하고 알림을 보낸다.
- **격리 저장**: 품질 검사에서 제외된 행은 버리지 않고 별도 S3 경로(quarantine)에 이유와 함께 저장한다.
- **파티션 설계**: 신고 월 파티션을 쓰는 이유와 Athena 스캔량 절감 효과를 Parquet 전환 전후로 비교해 기록한다.

### 보안·운영

- **IaC**: 전체 인프라를 AWS CDK 또는 CloudFormation으로 정의한다.
- **보안**: 서비스별 최소 권한 IAM Role, S3 버킷 암호화(SSE-KMS), 퍼블릭 액세스 차단을 적용한다.
- **비용 관리**: AWS Budgets 알림과 S3 Lifecycle 정책(원본 CSV를 일정 기간 후 Glacier로 이동)을 설정한다.
- **CI/CD**: Lambda와 Glue 스크립트 테스트를 GitHub Actions로 자동화한다.

### 구현 체크리스트

- [ ] ArcGIS API에서 지정한 날짜 범위의 데이터를 수집해 S3에 저장하고 Athena에서 원본 행 수를 확인한다.
- [ ] 레코드의 고유 키를 정의하고 샘플 데이터로 변환과 품질 검사를 검증한다.
- [ ] 분석용 Parquet 데이터셋을 만들고 Athena 예제 쿼리를 저장한다.
- [ ] 수집을 예약하고, AWS Step Functions로 수집 성공 후 변환이 시작되도록 연결한다.
- [ ] 같은 배치를 재시도하거나 과거 데이터를 다시 적재해도 중복 행 없이 일관된 결과가 나오는지 확인한다.
- [x] 증분 수집을 구현하고 워터마크 저장, 중복 실행 방지, 미수집 기간 복구, 수집 실패 처리 및 정상적인 0건 응답 처리를 검증한다.
- [ ] 지연 등록 및 수정 데이터에 대응하기 위해 설정 가능한 Lookback Window를 구현한다.
- [ ] 수집 기간이 중복되어도 최종 분석용 데이터셋에 중복 레코드가 발생하지 않는지 검증한다.
- [ ] 일일 증분 수집 워터마크에 영향을 주지 않는 과거 데이터 Backfill 기능을 구현한다.
- [ ] 의도적으로 잘못된 데이터를 넣어 품질 검사 실패 → quarantine 저장 → SNS 알림까지 동작하는지 확인한다.
- [ ] `cdk deploy` 한 번으로 전체 환경이 재현되는지 확인한다.
- [ ] 아키텍처 다이어그램과 Athena 스캔량 비교 결과를 README에 포함한다.
- [ ] QuickSight 대시보드 스크린샷을 README에 포함한다.