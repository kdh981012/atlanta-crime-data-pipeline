### Data Quality Rules
- Written Date: 2026-12-21
- Document Version: 1.0
- Status: Completed
- Implementation Status: Pending

### 1. Data Profiling Summary

| 항목 | 결과 |
| --- | --- | 
| Total Records | 5794 |
| Total Columns | 31 |
| Unique OBJECTID | 5794 |
| Unique IncidentNumber | 5258 |
| Missing Cells | 17854 (9.9%) |
| Full Row Duplicates | 0 |
| Duplicates Excluding OBJECTID | 2 |
| Completely NULL Columns | 2 |
| Mapping Consistency Issues | 0 |

### 2. Data Quality Severity

| Severity | 처리 방식 |
| --- | --- | 
| Critical | Pipeline 실패 처리 및 알림 |
| Warning | 데이터 유지, 오류 기록 및 알림 |
| Monitoring | 통계 및 발생 추이 기록 |
| Allowed | 정상적으로 허용되는 데이터 |

### 3. Data Quality Rules

### 3.1 Schema Validation

| Rule ID | Validation Rule | Severity |
| --- | --- | --- | 
| SCH-01 | 필수 컬럼 존재 여부 | Critical |
| SCH-02 | 필수 컬럼의 Data Type 검증 | Critical |
| SCH-03 | Source Schema 변경 감지 | Warning |
| SCH-04 | 수집 데이터가 0건인지 확인 | Monitoring |

### 3.2 Completeness

|Rule ID |	Column / Condition |	Severity |
| --- | --- | --- |
|CMP-01	| OBJECTID IS NOT NULL	| Critical |
|CMP-02	| IncidentNumber IS NOT NULL	| Critical  |
|CMP-03	| ReportDate IS NOT NULL	| Critical |
|CMP-04	| OccurredFromDate IS NOT NULL	| Warning |
|CMP-05	| OccurredToDate IS NOT NULL	| Warning |
|CMP-06	| NIBRS_Offense IS NOT NULL	| Warning |
|CMP-07	| NIBRS_Bucket IS NOT NULL	| Warning |
|CMP-08	| Zone IS NOT NULL	| Warning |
|CMP-09	| NhoodName IS NULL AND Zone = Airport	| Allowed |
|CMP-10	| NhoodName IS NULL AND Zone ≠ Airport	| Warning |
|CMP-11	| Vic_Count IS NULL AND Crime_Against = Person	| Warning |
|CMP-12	| Vic_Count IS NULL AND Crime_Against IN (Property, Society)	| Allowed |
|CMP-13	| StreetAddress IS NULL| 	Monitoring 
|CMP-14	| NPU IS NULL	| Monitoring |

### 3.2A Conditional Completeness

|Condition	| Missing Records	| Missing Rate |
| --- | --- | --- |
|Vic_Count — Person	| 14 / 1,076 |	1.30% |
|Vic_Count — Property	| 2,742 / 2,742	| 100% |
|Vic_Count — Society	| 1,976 / 1,976	| 100% |
|NhoodName — Airport	| 265 / 265	| 100% |

### 3.3 Uniqueness

|Rule ID	| Validation Rule	| Severity| 
| --- | --- | --- |
|UNQ-01	|OBJECTID must be unique within a snapshot	|Critical| 
|UNQ-02	|IncidentNumber 중복	|Allowed|
|UNQ-03	|IncidentNumber + NIBRS_Offense 중복	|Monitoring|
|UNQ-04	|OBJECTID를 제외한 전체 컬럼 중복|	Warning|

Data Grain 정의
- Record Identifier: OBJECTID
- Incident Identifier: IncidentNumber
- 하나의 Incident는 여러 Offense Record를 포함할 수 있음.
- Record Count와 Incident Count를 구분하여 집계.
- OBJECTID가 API 갱신 이후에도 영구적으로 유지되는지는 추가 확인 필요.

### 3.4 Validity & Range

|Rule ID	| Column	| Validation Rule	| Severity|
| --- | --- | --- | --- |
|VAL-01	|ReportDate	|미래 날짜가 아니어야 함	|Critical|
|VAL-02	|Date Columns	|유효한 Timestamp로 변환 가능	|Critical|
|VAL-03	|FireArmInvolved	|yes, no	|Warning|
|VAL-04	|Zone	|Zone 1~6, Airport	|Warning|
|VAL-05	|Day_of_the_week	|Sunday~Saturday	|Warning|
|VAL-06	|Day_Number	|1~7	|Warning|
|VAL-07	|Crime_Against	|Person, Property, Society	|Warning|
|VAL-08	|event_watch	|Morning, Day, Evening Watch	|Warning|
|VAL-09	|Vic_Count	|NULL 또는 음수가 아닌 정수	|Warning|
|VAL-10	|Latitude	|-90 ~ 90	|Warning|
|VAL-11	|Longitude|	-180 ~ 180	|Warning|
|VAL-12	|LocationType	|OTHER_UNKNOWN 발생 비율	|Monitoring|

### 3.5 Temporal Consistency

|Rule ID	|Validation Rule|	발견 건수|	Severity|
| --- | --- | --- | --- |
|CON-01	|OccurredFromDate ≤ OccurredToDate|	2|	Warning|
|CON-02	|OccurredToDate ≤ ReportDate	|959	|Monitoring|
|CON-03	|OccurredFromDate ≤ ReportDate	|234	|Warning|

범죄가 진행되는 도중에 신고할 수 있으므로 CON-02는 데이터 오류로 판단하지 않고 모니터링 대상으로 지정.

### 3.6 Mapping Consistency

|Rule ID	|Source Column	|Target Column|	Severity|
| --- | --- | --- | --- |
|MAP-01|	Day_Number|	Day_of_the_week	|Warning|
|MAP-02	|Zone|	Zone_int|	Warning|
|MAP-03	|BEAT	|BEAT_Text|	Warning|
|MAP-04	|NibrsUcrCode	|NIBRS_Offense|Warning|
|MAP-05	|NIBRS_Offense	|NIBRS_Bucket	|Warning|
|MAP-06	|NIBRS_Offense	|Crime_Against	|Warning|

### 3.7 Distribution Monitoring

|Rule ID	|Monitoring Target	|Severity|
| --- | --- | --- | 
|DST-01	|Daily Record Count	|Monitoring|
|DST-02	|Daily Distinct Incident Count	|Monitoring|
|DST-03	|Missing Value Rate by Column	|Monitoring|
|DST-04	|Crime Distribution by Zone	|Monitoring|
|DST-05	|Crime Distribution by NIBRS_Bucket|	Monitoring|
|DST-06	|FireArmInvolved Distribution	|Monitoring|
|DST-07	|신규 Category 발생 여부	|Monitoring|

이 항목들은 데이터 오류 검증보다는 장기적인 Data Drift 및 Source 변경 감지 목적

### 4. Data Transformation Rules

Profiling에서 발견한 내용을 실제 ETL에 반영하는 규칙

| Rule ID	| Transformation | 
| --- | --- | 
| TRN-01	| Epoch Milliseconds → Timestamp| 
| TRN-02	| UTC → America/New_York 시간대 변환| 
| TRN-03	| Column Name → snake_case| 
| TRN-04	| OBJECTID, IncidentNumber 등 Identifier 타입 표준화| 
| TRN-05	| Vic_Count → Nullable Integer| 
| TRN-06	| Zone_int → Nullable Integer| 
| TRN-07	| FireArmInvolved → Boolean| 
| TRN-08	| 문자열 앞뒤 공백 제거| 
| TRN-09	| Report Year, Month, Day 파생 컬럼 생성 | 
| TRN-10	| Processing Timestamp 추가 | 
| TRN-11	| ChargeId_First 컬럼 Curated Layer에서 제외 검토 | 
| TRN-12	| CriminalGangActivityInvolved 컬럼 Curated Layer에서 제외 검토  | 
| TRN-13	| CSV → Parquet | 
| TRN-14	| Parquet Partitioning | 

### 5. Data Handling Policy

- Raw Layer의 원본 데이터는 수정하거나 삭제하지 않는다.
- Critical Rule 위반 시 Curated Layer 적재를 중단하고 알림을 발생시킨다.
- Warning Rule 위반 시 데이터를 유지하고 위반 내역을 기록한다.
- Monitoring Rule은 데이터 품질 및 분포 변화 추적에 활용한다.
- 명확한 근거 없이 NULL 값을 임의로 대체하지 않는다.
- IncidentNumber 중복만으로 데이터를 제거하지 않는다.
- 현재 정의된 규칙은 초기 Data Profiling 결과를 기반으로 하며, Source Schema 및 Business Rule 변경에 따라 업데이트할 수 있다.
- Mapping Consistency는 현재 데이터에서 관찰된 관계를 기반으로 하며, 공식 Source Mapping 정의와의 일치 여부는 별도 검증이 필요하다.