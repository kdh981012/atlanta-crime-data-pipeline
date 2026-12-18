import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

#######################
# Profile Distribution
#######################

# Zone 구역별 범죄 기본 분포 
# SELECT ZONE, COUNT(*) FROM ATL_CRIME WHERE ZONE IS NOT NULL GROUP BY ZONE ORDER BY COUNT(*) DESC;
print("\nRecord Count by Zone")
print(df["Zone"].value_counts()) # 빈도 내림차순
# print(df.groupby("Zone").size()) # 그룹 이름 오름차순


# Zone 구역별 범죄 분포 NULL 포함
# SELECT ZONE, COUNT(*) FROM ATL_CRIME GROUP BY ZONE ORDER BY COUNT(*) DESC;
print("\nRecord Count by Zone Including NULL")
print(df["Zone"].value_counts(dropna=False))

# Zone 구역별 범죄 분포 그룹 NULL 포함 + 그룹 이름 오름차순
# SELECT ZONE, COUNT(*) FROM ATL_CRIME GROUP BY ZONE ORDER BY ZONE ASC;
print("\nRecord Count Sorted by Zone")
print(df["Zone"].value_counts(dropna=False).sort_index())


# Zone 구역별 범죄 비율 분포 
# SELECT ZONE, COUNT(*) / SUM(COUNT(*)) OVER() AS RATIO FROM ATL_CRIME WHERE ZONE IS NOT NULL GROUP BY ZONE ORDER BY COUNT(*) DESC;
print("\nRecord Distribution % by Zone")
print((df["Zone"].value_counts(normalize=True)*100).round(2))

# Zone 구역별 범죄 기본 분포 
# SELECT ZONE, NIBRS_Bucket, COUNT(*) FROM ATL_CRIME WHERE ZONE IS NOT NULL AND NIBRS_Bucket IS NOT NULL GROUP BY ZONE, NIBRS_Bucket ORDER BY COUNT(*) DESC;
print("\nRecord Count by Zone and NIBRS Bucket")
print(df.groupby(["Zone", "NIBRS_Bucket"]).size().sort_values(ascending=False))

print("")
# Uniqueness 에서 하나의 IncidentNumber 에 여러 행이 존재한다는 것을 발견; 그래서 아래 두 집계 의미가 다름
print("Record Count by Zone")
print(df.groupby("Zone").size(), "\n") # 구역별 기록 행 수
print("Distinct Incident Count by Zone")
print(df.groupby("Zone")["IncidentNumber"].nunique()) # 구역별 고유 사건수

print("")

# Distribution Analysis using for loop
print("Distribution Analysis using for loop")
distribution_columns = [
    "Zone",
    "NIBRS_Offense",
    "NIBRS_Bucket",
    "NhoodName",
    "FireArmInvolved",
    "Day_of_the_week",
    "event_watch",
    "LocationType",
    "Crime_Against"
]

for col in distribution_columns:
    count = df[col].value_counts(dropna=False)
    rate = (df[col].value_counts(normalize=True, dropna=False)*100).round(2)

    result = pd.DataFrame({
        "Count": count,
        "Rate": rate
    })

    print(f"\nDistribution by {col}")
    print(result)


# NhoodName 의 NULL 비율이 상대적으로 높음 : 특정 Zone 에 NhoodName NULL 이 집중되어있는지? -> Yes
print("\nMissing Neighborhood Count by Zone")
print(
    (df.groupby("Zone", dropna=False)["NhoodName"]
    .apply(lambda x: x.isna().mean()) * 100).round(2)
)

print("")

#### 날짜별 분포 분석 ####

# Epoch Timestamp 변환 
report_date = pd.to_datetime(
    df["ReportDate"],
    unit="ms",
    utc=True,
    errors="coerce"
).dt.tz_convert("America/New_York")

print(report_date.head())

# 날짜별 범죄 분포
print("\nRecord Count by Report Date")
print(report_date.dt.date.value_counts(dropna=False).sort_index(), "") 

# 월별 범죄 분포
print("\nRecord Count by Report Month")
print(report_date.dt.strftime("%Y-%m").value_counts(dropna=False).sort_index()) 

# 년별 범죄 분포
print("\nRecord Count by Report Year")
print(report_date.dt.year.value_counts(dropna=False).sort_index()) 

print("")

numerical_columns = [
    "Vic_Count",
    "Longitude",
    "Latitude"
]

# 피해자 수별 분포
print("\nRecord Count by Victim Count")
print(df["Vic_Count"].value_counts(dropna=False).sort_index())
# Vic_Count 에서 높은 비율의 NULL (81.67%) 

print("\nMissing Victim Count by Crime Against")

print(
    df[df["Vic_Count"].isna()]["Crime_Against"]
    .value_counts(dropna=False)
)

print("\nNon-Missing Victim Count by Crime Against")

print(
    df[df["Vic_Count"].notna()]["Crime_Against"]
    .value_counts(dropna=False)
)