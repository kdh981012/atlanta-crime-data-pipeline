### Source Analysis
- Analysis Date: 2026-12-14
- Document Version: 1.0
- Status: Completed

| Task | 확인할 내용 |
| --- | --- | 
| 1. Open Data API 확인 | 데이터 출처, API Endpoint |
| 2. API Metadata 및 Schema	| 전체 컬럼, 타입, PK 후보, API 기능 |
| 3. Business Meaning | 각 컬럼의 업무적 의미 |
| 4. Data Refresh Cycle	| 원천 데이터 갱신 주기 |
| 5. API Limit & Pagination	| 최대 조회 건수, 페이징 방식 |
| 6. Date Definition | 신고일과 실제 사건 발생일의 차이 |
| 7. Source Analysis Conclusion | 조사 결과가 실제 파이프라인 설계에 어떤 영향을 미치는지 |

### 1. Open Data API 확인

**Source System Information**
- **Data Source**: Atlanta Public Crime Records
- **Platform**: ArcGIS REST Services
- **Service**: OpenDataWebsite_Crime_view
- **Layer ID**: 0
- **HTTP Method**: GET  
- **Response Format**: JSON
- **Ingestion Type**: Pull-based Batch Ingestion
- **Layer URL**: https://services3.arcgis.com/Et5Qfajgiyosiw4d/ArcGIS/rest/services/OpenDataWebsite_Crime_view/FeatureServer/0
- **Metadata Endpoint**: /FeatureServer/0?f=pjson
- **Query Endpoint**: /FeatureServer/0/query

### 2. API Metadata 및 Schema

**Metadata**
| Property | Value |
| --- | --- | 
|Layer Name |	AxonCrimeData_XYTable |
|Layer Type |	Feature Layer |
|Is View |	True |
|전체 컬럼 수 |	31 |
|Object ID Field |	OBJECTID |
|Unique Index |	OBJECTID |
|Global ID Field |	없음 |
|Geometry Type |	Point |
|Spatial Reference |	WGS 84 (4326) |
|Source Timezone |	UTC |
|Preferred Timezone |	America/New_York |
|Max Record Count |	2,000 |
|Supports Pagination |	True |
|Supports Order By |	True |
|Supports Distinct |	True |
|Supports Statistics |	True |
|Supported Operations |	Query, Extract |

OBJECTID 라는 시스템 관리 고유 식별자 존재
Data Profiling 에서 IncidentNumber 와 OBJECTID 를 비교하고, 장기간 재수집할 때도 OBJECTID 가 안정적으로 유지되는지 확인 필요 

### 3. Business Meaning 

**Source Data Dictionary**
| Column | Type | Description | 수집 |
| --- | --- | --- | --- |
| Identification | | | |
| OBJECTID | OID | 시스템 관리 레코드 식별자 | |
| ChargeId_First | Integer | Charge 관련 식별자 |  | 
| IncidentNumber | String(12) | 사건 번호 | yes | 
| ReportNumber | String(12) | 신고서 번호 |  | 
| Date & Time | | | |
| ReportDate | Date | 신고 일시 | yes | 
| OccurredFromDate | Date | 사건 발생 시작 일시 |  | 
| OccurredToDate | Date | 사건 발생 종료 일시 |  | 
| Day_of_the_week | String(30) | 요일 | yes |
| Day_Number | Integer | 요일 숫자 코드 |  | 
| event_watch | String(13) | 경찰 근무 시간대 관련 분류 |  |  
| Crime Classification | | | |
| Part|  String(8) | 범죄 분류 Part| | 
| Crime_Against| String(255) | 범죄 대상 분류| | 
| NibrsUcrCode | String(8) | 범죄 분류 코드 | | 
| NIBRS_Offense| String(255) | 세부 범죄 유형 | yes | 	
| NIBRS_Bucket | String(256) | 범죄 유형 그룹| yes | 
| Location | | | |
| StreetAddress	 | String(257) | 사건 관련 주소 | yes |
| LocationType | String(512) | 장소 유형| |
| Longitude | Double | 경도 | |
| Latitude| Double| 위도 | |
| Zone | String(15) | 경찰 관할 구역 |	 yes | 
| Zone_int| Integer | 경찰 관할 구역 숫자 코드 | |
| BEAT | String(6) | 경찰 순찰 구역 | |
| BEAT_Text | String(512) | 순찰 구역 텍스트 | |
| DISTRICT | Integer| District 구역 번호| |
| NPU | String(3) | Neighborhood Planning Unit | |
| NhoodName| String(50) | Neighborhood 이름 | 	yes |
| Crime Characteristics | | | |
| FireArmInvolved | String(3) | 총기 관련 여부 | yes |	
| Vic_Count | Integer | 피해자 수| |
| IsBiasMotivationInvolved | String(8) | 편견 동기 관련 여부 | |
| CriminalGangActivityInvolved | String(256)| 범죄 조직 활동 관련 여부 | |
| GAFamilyViolenceIndicator| String(256) | 가정폭력 관련 여부 | |

- 일부 컬럼의 Business Meaning은 Source Metadata 및 컬럼명을 기반으로 작성되었으며, 정확한 업무적 정의와 데이터 패턴은 Data Profiling 단계에서 추가 검증 

### 4. Data Refresh Cycle

https://opendata.atlantapd.org/

- **Source Data Refresh Frequency**: Every 1 hour
- **Historical Record Update**: Yes
- **Record Deletion**: Yes
- **Crime Reclassification**: Yes
- **Delayed Publication**: Yes

기존 신고 기록이 재분류되거나 중복으로 인해 삭제될 수 있음
유효한 위치 좌표가 없는 신고 기록은 수정될 때까지 공개 데이터에서 제외될 수 있음

원본 데이터가 Append-only 가 아니라 변경 및 삭제가 가능한 Mutable Dataset 
따라서 Incremental Load 설계에서 아래 사항 고려되어야함
- Lookback Window: 최근 일정 기간의 데이터를 반복 수집
- Upsert: 기존 레코드가 변경되면 갱신
- Reconciliation: 원본과 저장 데이터의 정기적인 비교 및 삭제 반영
- Late-arriving Data: 뒤늦게 공개된 신고 기록 처리

### 5. API Limit & Pagination

**API Limit**
| Property | Value |
| --- | --- | 
| maxRecordCount | 2,000 |
| standardMaxRecordCount | 16,000 |
|  standardMaxRecordCountNoGeometry | 32,000 |
| maxIdsCount | 1,000,000 |
| supportsPagination | True |
| supportsOrderBy | True |

일반 Query의 maxRecordCount 값은 2,000으로, 최대 2,000행을 기준으로 Pagination을 설계

**Pagination Parameters**
| Parameter | Description |
| --- | --- | 
| resultRecordCount | 한 번의 API 호출에서 가져올 행 수 |
| resultOffset | 조회 시작 위치 |
| orderByFields | 데이터 정렬 기준 |
| returnCountOnly | 조건에 해당하는 전체 행 수 조회 |
|  returnIdsOnly | Object ID 목록 조회 |
| exceededTransferLimit | 추가 조회 필요 여부를 나타내는 응답 속성 |

**Design Considerations**
- 동일한 ReportDate를 가진 레코드의 정렬 순서를 고정하기 위해 OBJECTID를 보조 정렬 기준으로 사용
- Pagination 수행 중 원본 데이터가 변경되면 데이터 누락 또는 중복이 발생할 수 있음
- API 전체 조회 건수와 실제 수집 건수를 비교하여 데이터 수집의 완전성을 검증
- Pagination 방식별 안정성은 Local Testing 단계에서 검증 

### 6. Date Definition

**Date Column Definition**
| Column | Description |
| --- | --- | 
| ReportDate | 신고 일시 |
| OccurredFromDate | 사건 발생 시작 일시 |
| OccurredToDate | 사건 발생 종료 일시 |

**Timezone**
- Source Timezone: UTC
- Preferred Timezone: America/New_York

**Design Considerations**
- API 조회 시 UTC 기준으로 날짜 범위를 지정
- 분석 시 America/New_York 기준으로 날짜를 변환 
- Daylight Saving Time (DST)을 고려하여 동적으로 시간대를 변환 
- ReportDate와 실제 사건 발생일을 구분하여 분석 
- ReportDate 기반 Watermark만으로는 과거 데이터의 변경 및 지연 유입을 완전히 감지할 수 없으므로 Lookback Window 및 Reconciliation을 고려 
- 분석 목적에 따라 기준 컬럼 다르게 사용

| 분석 목적 | 기준 컬럼 |
| --- | --- | 
|일별 범죄 신고 건수 |	ReportDate |
|실제 범죄 발생 추이 |	OccurredFromDate 등 |
|신고까지 걸린 시간	| ReportDate와 발생일 비교 |
|사건 발생 기간	| OccurredFromDate ~ OccurredToDate |
|현재 증분 수집 기준 후보|	ReportDate |

### 7. Source Analysis Conclusion

| Finding | Impact | Design Decision |
| --- | --- | --- | 
| OBJECTID 고유 식별자 존재 | 레코드 식별 가능 | Unique Key 후보로 선정 후 Data Profiling 에서 검증 |
| Mutable Dataset | 과거 데이터 변경 및 삭제 가능 | Lookback Window, Upsert, Reconciliation 고려 |
| Hourly Refresh | 데이터가 매시간 갱신됨 | 비즈니스 요구사항에 따라 Batch Schedule 결정 |
| API Record Limit | 단일 API 호출로 전체 데이터 수집 불가 | Pagination 적용 |
| Multiple Date Columns | 분석 기준에 따라 집계 결과가 달라짐 | 신고일과 발생일을 구분하여 관리 |
| UTC Timezone | 현지 날짜 기준 집계 시 날짜 차이 발생 가능 | America/New_York 변환 및 DST 처리 |
| Invalid Date 발견 | 잘못된 날짜가 분석 결과에 영향을 줄 수 있음 | Data Profiling 및 Data Quality Rule 정의 |
| Source Schema 변경 가능성 | 기존 ETL 로직에 영향을 줄 수 있음 | Schema Change Detection 적용 검토 |
| IncidentNumber 중복 가능성 |	Row Count와 실제 사건 수가 다를 수 있음	| Data Grain 및 Business Key 검증 |
| OBJECTID 장기 안정성 미확인 |	재수집 시 동일 레코드 식별에 영향을 줄 수 있음 |	반복 수집을 통한 Key Stability 검증 |