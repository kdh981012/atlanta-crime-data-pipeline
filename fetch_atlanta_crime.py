# Library
import requests 
import pandas as pd 

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import json
from pathlib import Path

import time # Retry 전 대기 시간 적용
import random # Jitter 적용

import logging # 로그 기록 및 관리 
import traceback # 오류 발생 경로 기록

# Configuration 
url = "https://services3.arcgis.com/Et5Qfajgiyosiw4d/ArcGIS/rest/services/OpenDataWebsite_Crime_view/FeatureServer/0/query"
# 5.1 Data Ingestion Dynamic Parameter
atlanta_tz = ZoneInfo("America/New_York") # Atlanta 현지 시간대 설정
# 5.2 API Pagination 
page_size = 2000 # API 호출 1회당 요청할 최대 레코드 수 
timeout = 10 # API 연결 및 응답 대기 제한 시간 (초)
# 5.3 OBJECTID & Record Key Validation 
record_key = "OBJECTID" # 원본 레코드 식별 및 중복 검증 기준 컬럼 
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
# 5.7 Structured Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s"
)
logger = logging.getLogger(__name__)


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

        # ArcGIS Response Error
        if "error" in data: # 응답은 왔는데 안에 에러 담겨 있는 경우
            log_event(
                logging.ERROR,
                "arcgis_response_error",
                error=data["error"]
            )
            return None
        
        # Extract Records
        features = data["features"]
        records = [f["attributes"] for f in features]
        
        # Pagination Information
        log_event(
            logging.INFO,
            "pagination_completed",
            offset=offset,
            row_count=len(data["features"]),
            exceeded_transfer_limit=data.get("exceededTransferLimit", False)
        )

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

    log_event(
        logging.INFO,
        "record_key_validation_passed",
        record_key=record_key,
        row_count=len(df)
    )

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

    log_event(
        logging.INFO,
        "watermark_saved",
        end_utc=end_utc
    )

# 5.6 Retry & Exponential Backoff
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
                log_event(
                    logging.ERROR,
                    "non_retryable_http_error",
                    status_code=response.status_code
                )
                return None

            # Retryable HTTP Error
            elif response.status_code in retry_status_codes:
                log_event(
                    logging.WARNING,
                    "retryable_http_error",
                    status_code=response.status_code
                )

            # Other HTTP Error
            else:
                log_event(
                    logging.ERROR,
                    "unexpected_http_error",
                    status_code=response.status_code
                )
                return None

        except requests.exceptions.ConnectionError:
            log_event(logging.WARNING, "network_connection_failed")

        except requests.exceptions.Timeout:
            log_event(logging.WARNING, "request_timeout")


        # Maximum Retry Check 
        if attempt == max_retries:
            log_event(
                logging.ERROR,
                "maximum_retries_exceeded",
                max_retries=max_retries,
                offset=params.get("resultOffset")
            )
            return None

        # Exponential Backoff & Jitter
        delay = initial_delay * (2 ** attempt)
        jitter = random.uniform(0, 1) # 무작위 대기 시간 
        wait_time = delay + jitter

        log_event(
            logging.WARNING,
            "api_retry",
            attempt=attempt + 1,
            max_retries=max_retries,
            wait_seconds=round(wait_time, 2),
            offset=params.get("resultOffset")
        )
        time.sleep(wait_time)

# 5.7 Structured Logging
def log_event(level, event, **kwargs):
    log_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": logging.getLevelName(level),
        "event": event,
        **kwargs
    }

    logger.log(level, json.dumps(log_data, default=str))

# Main 
def main():
    # 5.1 Data Ingestion Dynamic Parameter
    start_utc, end_utc = get_date_range()

    # 5.4 Load Watermark 
    last_watermark = load_watermark()
    log_event(
        logging.INFO,
        "watermark_loaded",
        last_watermark=last_watermark
    )

    if last_watermark is not None:
        start_utc = last_watermark

    # Check ingestion date range
    if start_utc >= end_utc:
        log_event(logging.INFO, "no_new_date_range")
        return

    # 5.5 Lookback Window
    if last_watermark is not None:
        start_local = last_watermark.astimezone(atlanta_tz) # Watermark 기반 Lookback Window 적용
        start_local = start_local - timedelta(days=lookback_days) # Timezone 및 DST 고려
        start_utc = start_local.astimezone(timezone.utc) # Timezone 및 DST 고려

    log_event(
        logging.INFO,
        "ingestion_started",
        start_utc=start_utc,
        end_utc=end_utc
    )

    # 5.8 Fetch Expected Record Count
    expected_count = fetch_record_count(start_utc, end_utc)

    if expected_count is None:
        log_event(
            logging.ERROR,
            "record_count_fetch_failed"
        )
        return 
    
    # 5.2 API Pagination 
    df = fetch_atlanta_crime(start_utc, end_utc)

    # Check ingestion result
    if df is None:
        log_event(logging.ERROR, "ingestion_failed")
        return

    # 5.8 Record Count Validation
    validate_record_count(expected_count, len(df))

    # Check empty result
    if df.empty:
        log_event(
            logging.INFO,
            "no_ingested_data",
            row_count=0
        )
        save_watermark(end_utc)
        return

    # 5.3 OBJECTID & Record Key Validation
    validate_record_key(df)

    # 5.3 OBJECTID & Record Key Validation 
    validate_record_key(df)

    log_event(
        logging.INFO,
        "ingestion_completed",
        row_count=len(df),
        unique_incident_count=df["IncidentNumber"].nunique()
    )

    # Save ingestion result
    output_dir.mkdir(parents=True, exist_ok=True)

    batch_file = output_dir / (
        f"atlanta_crime_{start_utc:%Y%m%dT%H%M%S}"
        f"_{end_utc:%Y%m%dT%H%M%S}.csv"
    )

    df.to_csv(batch_file, index=False)

    log_event(
        logging.INFO,
        "raw_csv_saved",
        file_path=batch_file
    )

    # 5.4 Save Watermark 
    save_watermark(end_utc)

# 5.8 Ingestion Validation 
def fetch_record_count(start_utc, end_utc):
    params = {
        "where": (
            f"ReportDate >= TIMESTAMP '{start_utc:%Y-%m-%d %H:%M:%S}' "
            f"AND ReportDate < TIMESTAMP '{end_utc:%Y-%m-%d %H:%M:%S}' "
        ), 
        "returnCountOnly": "true", 
        "f": "json"
    }
    response = request_with_retry(params)

    if response is None:
        return None
    data = response.json()

    if "error" in data:
        log_event(
            logging.ERROR, 
            "arcgis_count_response_error", 
            error=data["error"]
        )
        return None 

    expected_count = data["count"]

    log_event(
        logging.INFO, 
        "expected_record_count", 
        expected_count=expected_count
    )
    return expected_count

# 5.8 Record Count Validation 
def validate_record_count(expected_count, actual_count):
    if expected_count != actual_count:
        log_event(
            logging.ERROR,
            "record_count_mismatch",
            expected_count=expected_count,
            actual_count=actual_count,
            difference=expected_count - actual_count
        )

        raise ValueError("Record Count mismatch detected")

    log_event(
        logging.INFO,
        "record_count_validation_passed",
        expected_count=expected_count,
        actual_count=actual_count
    )

if __name__ == "__main__":
    # 5.7 Execution Time
    start_time = time.perf_counter()

    try:
        main()

    except Exception as e:
        log_event(
            logging.ERROR,
            "unexpected_ingestion_error",
            error_type=type(e).__name__,
            error_message=str(e),
            traceback=traceback.format_exc()
        )
        raise

    finally:
        execution_time = time.perf_counter() - start_time

        log_event(
            logging.INFO,
            "execution_completed",
            duration_seconds=round(execution_time, 2)
        )