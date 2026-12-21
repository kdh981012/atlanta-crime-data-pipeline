# Library
import requests 
import pandas as pd 

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import json
from pathlib import Path

import time # Retry 전 대기 시간 적용
import random # Jitter 적용

# Configuration 
url = "https://services3.arcgis.com/Et5Qfajgiyosiw4d/ArcGIS/rest/services/OpenDataWebsite_Crime_view/FeatureServer/0/query"
# 5.1 Data Ingestion Dynamic Parameter
atlanta_tz = ZoneInfo("America/New_York") # Atlanta 현지 시간대 설정
# 5.2 API Pagination 
page_size = 2000 # API 호출 1회당 요청할 최대 레코드 수 
timeout = 10 # API 연결 및 응답 대기 제한 시간 (초)
# 5.3 OBJECTID & Record Key Validation 
record_key = "OBJECTID" # 원본 케로드 식별 및 중복 검증 기준 컬럼 
# 5.4 Watermark 
base_dir = Path(__file__).resolve().parent # 현재 Python 스크립트가 위치한 디렉토리
watermark_file = base_dir / "watermark.json" # 마지막 성공 수집 종료 시점 저장 파일
output_dir = base_dir / "raw" # 수집한 원본 csv 파일 저장 경로
# 5.5 Lookback 
lookback_days = 30
#5.6 Retry 
max_retries = 3 # 최초 호출 실패 후 최대 재시도 횟수
initial_delay = 1 # 최초 재시도 대기 시간 (초)
retry_status_codes = {429, 500, 502, 503, 504} # 재시도할 HTTP 오류
non_retry_status_codes = {400, 401, 403, 404} # 즉시 실패 처리할 HTTP 오류

# 5.1 Date Ingestion Dynamic Parameter
def get_date_range(target_date=None):
     # Default: Yesterday in Atlanta timezone
    if target_date is None:
        target_date = datetime.now(atlanta_tz).date() - timedelta(days=1)
    else:
        target_date = datetime.strptime(target_date, "%Y-%m-%d").date()

    # Local date range
    start_local = datetime.combine(
        target_date,
        datetime.min.time(),
        tzinfo=atlanta_tz
    )

    end_local = datetime.combine(
        target_date + timedelta(days=1),
        datetime.min.time(),
        tzinfo=atlanta_tz
    )

    # Convert local timezone to UTC
    start_utc = start_local.astimezone(timezone.utc)
    end_utc = end_local.astimezone(timezone.utc)

    return start_utc, end_utc   

# 5.2 API Pagination
def fetch_atlanta_crime(start_utc, end_utc):  
    offset = 0
    all_records = []

    params = {
        "where": ( # 오늘 날짜 데이터 가져옴
            f"ReportDate >= TIMESTAMP '{start_utc:%Y-%m-%d %H:%M:%S}' "
            f"AND ReportDate < TIMESTAMP '{end_utc:%Y-%m-%d %H:%M:%S}'"
        ),
        "outFields": "*", # 가져올 컬럼
        "returnGeometry": "false",
        "resultRecordCount": page_size,
        "resultOffset": offset,
        "orderByFields": "ReportDate DESC, OBJECTID DESC",  # 최신순으로 정렬
        "f": "json" # 형식
    }
    
    while True:

        params["resultOffset"] = offset

        # 5.6 API Request with Retry
        response = request_with_retry(params)

        if response is None:
            return None
        
        data = response.json()

        # ArcGIS reponse Error
        if "error" in data: # 응답은 왔는데 안에 에러 담겨 있는 경우
            print(f"Response Error: {data['error']}")
            return None
        
        # Extract Records
        features = data["features"]
        records = [f["attributes"] for f in features]
        
        # Pagination Information 
        print("Offset:", offset)
        print("exceededTransferLimit:", data.get("exceededTransferLimit"))
        print("Rows:", len(data["features"]))

        # Append Records
        all_records.extend(records)

        # Check whether more pages exist
        if not data.get("exceededTransferLimit", False):
            break

        offset += page_size

    return pd.DataFrame(all_records)

# 5.3 OBJECTID & Record Key Validation 
def validate_record_key(df):
    # Check column existence
    if record_key not in df.columns:
        raise ValueError("Record Key column missing")

    # Check NULL values
    if df[record_key].isna().any():
        raise ValueError("NULL Record Key detected")

    # Check duplicate values
    if df[record_key].duplicated().any():
        raise ValueError("Duplicate Record Key detected")

    print("Reocrd Key validation passed")

# 5.4 Incremental Ingestion & Watermark 
def load_watermark():
    # First execution 
    if not watermark_file.exists():
        return None

    # Load previous watermark 
    with open(watermark_file, "r") as f:
        data = json.load(f)

    return datetime.fromisoformat(
        data["last_successful_end_utc"]
    )

def save_watermark(end_utc):
    data = {
        "last_successful_end_utc": end_utc.isoformat()
    }

    with open(watermark_file, "w") as f:
        json.dump(data, f, indent=4)

    print("Watermark saved: ", end_utc)

# 5.6 Retry & Expotential Backoff
def request_with_retry(params):
    for attempt in range(max_retries + 1):
        try:
            response = requests.get(
                url,
                params=params,
                timeout=timeout
            )

            # Success
            if response.status_code == 200:
                return response

            # Non-Retryable HTTP Error
            elif response.status_code in non_retry_status_codes:
                print(f"Non-Retryable HTTP Error: {response.status_code}")
                return None

            # Retryable HTTP Error
            elif response.status_code in retry_status_codes:
                print(f"Retryable HTTP Error: {response.status_code}")

            # Other HTTP Error
            else:
                print(f"Unexpected HTTP Error: {response.status_code}")
                return None

        except requests.exceptions.ConnectionError:
            print("Network Connection Fail")
        except requests.exceptions.Timeout:
            print("Timeout")


        # Maximum Retry Check 
        if attempt == max_retries:
            print("Maximum retires exceeded")
            return None

        # Exponential Backoff & Jitter
        delay = initial_delay * (2 ** attempt)
        jitter = random.uniform(0, 1) # 무작위 대기 시간 
        wait_time = delay + jitter

        print(f"Retry {attempt + 1}/{max_retries} in {wait_time: .2f} seconds")
        time.sleep(wait_time)


# Main 
def main():
    # 5.1 Data Ingestion Dynamic Parameter
    start_utc, end_utc = get_date_range()

    # 5.4 Load Watermark 
    last_watermark = load_watermark()
    print("Loaded Watermark:", last_watermark)

    if last_watermark is not None:
        start_utc = last_watermark

    # Check ingestion date range
    if start_utc >= end_utc:
        print("No new date range to ingest")
        return

    # 5.5 Loockback Window
    if last_watermark is not None:
        start_local = last_watermark.astimezone(atlanta_tz) # Watermark 기반 Lookback Window 적용
        start_local = start_local - timedelta(days=lookback_days) # Timezone 및 DST 고려
        start_utc = start_local.astimezone(timezone.utc) # Timezone 및 DST 고려

    print("Start UTC: ", start_utc)
    print("End UTC: ", end_utc)

    # 5.2 API Pagination 
    df = fetch_atlanta_crime(start_utc, end_utc)

    # Check ingestion result
    if df is None:
        print("Failed to ingest data")
        return 
    elif df.empty:
        print("No ingested data")    
        save_watermark(end_utc)
        return

    # 5.3 OBJECTID & Record Key Validation 
    validate_record_key(df)

    print("Reported records: ", len(df))
    print("Unique Incident Numbers: ", df["IncidentNumber"].nunique())

    # Save ingestion result
    output_dir.mkdir(parents=True, exist_ok=True)

    batch_file = output_dir / (
        f"atlanta_crime_{start_utc:%Y%m%dT%H%M%S}"
        f"_{end_utc:%Y%m%dT%H%M%S}.csv"
    )

    df.to_csv(batch_file, index=False)
    print(f"{batch_file} Saved")

    # 5.4 Save Watermark 
    save_watermark(end_utc)

if __name__ == "__main__":
    main()