import pandas as pd

from zoneinfo import ZoneInfo

atlanta_tz = ZoneInfo("America/New_York")

# TRN-01, TRN-02
def transform_dates(df):
    # TRN-01: Epoch Milliseconds → Timestamp
    df["ReportDate"] = pd.to_datetime(
        df["ReportDate"],
        unit="ms",
        utc=True,
        errors="coerce"
    )
    # TRN-02: UTC → America/New_York
    df["ReportDate"] = df["ReportDate"].dt.tz_convert(atlanta_tz)

    return df

# TRN-03 
def rename_columns(df):
    column_mapping = {
        "OBJECTID": "object_id",
        'ChargeId_First': "charge_id_first",
        "IncidentNumber": "incident_number",
        "ReportNumber": "report_number",
        "FireArmInvolved": "firearm_involved",
        "ReportDate": "report_date",
        "OccurredFromDate": "occurred_from_date",
        "OccurredToDate": "occurred_to_date",
        "Day_of_the_week": "day_of_the_week",
        "Day_Number": "day_number",
        "Part": "part",
        "Crime_Against": "crime_against",
        "NibrsUcrCode": "nibrs_ucr_code",
        "NIBRS_Offense": "nibrs_offense",
        "Vic_Count": "vic_count",
        "StreetAddress": "street_address",
        "LocationType": "location_type",
        "Longitude": "longitude",
        "Latitude": "latitude",
        "IsBiasMotivationInvolved": "is_bias_motivation_involved",
        "event_watch": "event_watch",
        "Zone": "zone",
        "Zone_int": "zone_int",
        "BEAT": "beat",
        "BEAT_Text": "beat_text",
        "DISTRICT": "district",
        "NPU": "npu",
        "NhoodName": "n_hood_name",
        "CriminalGangActivityInvolved": "criminal_gang_activity_involved",
        "GAFamilyViolenceIndicator": "ga_family_violence_indicator",
        "NIBRS_Bucket": "nibrs_bucket",
    }

    df = df.rename(columns=column_mapping)
    return df

# TRN-04, TRN-05, TRN-06
def convert_data_types(df):

    # TRN-04: Identifier Type Standardization

    # TRN-05: Nullable Integer - vic_count

    # TRN-06: Nullable Integer - zone_int   
    return df
    
# Main
if __name__ == "__main__":

    # 1. Raw Data 불러오기
    df = pd.read_csv("atlanta_crime.csv")

    # 2. TRN-01, TRN-02 변환 전 확인
    print("Before TRN-01, TRN-02 Transformation")
    print(df["ReportDate"].head())
    print(df["ReportDate"].dtype)   

    # 3. TRN-01, TRN-02 실행
    df = transform_dates(df)

    # 4. TRN-01, TRN-02 변환 후 확인
    print("\nAfter TRN-01, TRN-02 Transformation")
    print(df["ReportDate"].head())
    print(df["ReportDate"].dtype)

    # 5. TRN-01, TRN-02 Validation
    print("\n=== TRN-01, TRN-02 Validation ===")
    print("Total Records:", len(df))
    print("NaT Count:", df["ReportDate"].isna().sum())
    print("Data Type:", df["ReportDate"].dtype)
    print("Min Date:", df["ReportDate"].min())
    print("Max Date:", df["ReportDate"].max())

    # 6. TRN-03 변환 전 확인
    print("\nBefore TRN-03 Transformation")
    print(df.columns.tolist())
    before_rows = len(df)
    before_columns = len(df.columns)

    # 7. TRN-03 실행
    df = rename_columns(df)
    
    # 8. TRN-03 변환 후 확인
    print("\nAfter TRN-03 Transformation")
    print(df.columns.tolist())

    # 9. TRN-03 Validation
    print("\n=== TRN-03 Validation ===")
    print("Total Records:", len(df))
    print("Total Columns:", len(df.columns))
    print("Duplicate Columns:", df.columns.duplicated().sum())

    print("Row Count Preserved:", before_rows == len(df))
    print("Column Count Preserved:", before_columns == len(df.columns))

    # 10. TRN-04 변환 전 확인
    print("\nBefore TRN-04 Transformation")
    print(df.dtypes)

    print(df[[
        "object_id",
        "incident_number",
        "report_number",
        "nibrs_ucr_code",
        "beat",
        "beat_text",
        "district",
        "npu"
    ]].head(10).to_string())

    print(df[[
        "incident_number",
        "report_number",
        "nibrs_ucr_code",
        "beat",
        "beat_text",
        "district",
        "npu"
    ]].isna().sum())