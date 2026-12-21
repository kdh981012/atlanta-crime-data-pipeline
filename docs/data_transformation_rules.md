### Data Transformation Rules
- Written Date: 2026-12-21
- Document Version: 1.0
- Design Status: Completed
- Implementation Status: In Progress

### 1. Data Transformation Rules 전체 목록
| Rule ID	| Transformation Rule	| 대상 컬럼| Implementation Status | 
| --- | --- | --- | --- | 
| TRN-01	| Epoch Milliseconds → Timestamp | ReportDate	| Completed | 
| TRN-02	| UTC → America/New_York	| ReportDate	| Completed | 
| TRN-03	| 컬럼명 snake_case 표준화	| 전체 컬럼	| Completed | 
| TRN-04	| Identifier 데이터 타입 표준화	| OBJECTID, IncidentNumber 등	| Pending | 
| TRN-05	| Nullable Integer 변환	| Vic_Count	| Pending | 
| TRN-06	| Nullable Integer 변환	| Zone_int	| Pending | 
| TRN-07	| Boolean 변환	| FireArmInvolved	| Pending | 
| TRN-08	| 문자열 앞뒤 공백 제거 (Trim)	| 문자열 컬럼	| Pending | 
| TRN-09	| 날짜 기반 파생 컬럼 생성	| report_year, report_month, report_day	| Pending | 
| TRN-10	| 처리 시간 컬럼 추가	| processing_timestamp	| Pending | 
| TRN-11	| Curated Layer 제외 검토	| ChargeId_First	| Pending | 
| TRN-12	| Curated Layer 제외 검토	| CriminalGangActivityInvolved	| Pending | 
| TRN-13	| CSV → Parquet 변환	| 전체 데이터셋	| Pending | 
| TRN-14	| Parquet Partitioning	| report_year, report_month 등	| Pending | 