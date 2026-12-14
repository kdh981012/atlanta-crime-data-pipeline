# 라이브러리
import requests # 인터넷에 데이터 요청
import pandas as pd # 테이블 데이터 다루는 도구

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

atlanta_tz = ZoneInfo("America/New_York")

def fetch_atlanta_crime():
   # API URL 
    url = "https://services3.arcgis.com/Et5Qfajgiyosiw4d/ArcGIS/rest/services/OpenDataWebsite_Crime_view/FeatureServer/0/query"

    # 날짜 및 Timezone
    today = datetime.now(atlanta_tz).date()

    yesterday = today - timedelta(days=1)

    start_local = datetime.combine(
        yesterday, datetime.min.time(), tzinfo=atlanta_tz
    )

    end_local = datetime.combine(
        today, datetime.min.time(), tzinfo=atlanta_tz
    )

    start_utc = start_local.astimezone(timezone.utc)
    end_utc = end_local.astimezone(timezone.utc)

    # API Pagination (한 번에 50줄만)
    page_size = 50
    offset = 0
    all_records = []

    # API Parameters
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
    
    try:
        while True:

            params["resultOffset"] = offset
            response = requests.get(url, params=params, timeout=10) # API 호출 - GET 요청으로 데이터 가져옴/ 위 params 같이 보내기/ 10초 안에 응답 없으면 포기

            if response.status_code != 200: # HTTP 에러 (서버가 응답 실패)
                print(f"API 에러: {response.status_code}")
                return None
            
            data = response.json()
            
            if "error" in data: # 응답은 왔는데 안에 에러 담겨 있는 경우
                print(f"응답 에러: {data['error']}")
                return None
            
            # ArcGIS 는 data['features'] 안에 데이터가 있어서 파싱
            features = data["features"]
            records = [f["attributes"] for f in features]
            
            data = response.json()

            print("Offset:", offset)
            print("exceededTransferLimit:", data.get("exceededTransferLimit"))
            print("Rows:", len(data["features"]))

            features = data["features"]
            records = [f["attributes"] for f in features]

            all_records.extend(records)

            if not data.get("exceededTransferLimit", False):
                break

            offset += page_size

        return pd.DataFrame(all_records) # DataFrame 변환

    except requests.exceptions.ConnectionError:
        print("네트워크 연결 실패")
        return None
    except requests.exceptions.Timeout:
        print("요청 시간 초과")
        return None

# 데이터 가져오기
df = fetch_atlanta_crime()

if df is not None:
    print("신고 기록 행 수:", len(df))
    print("고유 사건 번호 수:", df["IncidentNumber"].nunique())
    
    # 5. CSV 저장
    df.to_csv("atlanta_crime.csv", index=False)
    print("atlanta_crime.csv 저장 완료!")