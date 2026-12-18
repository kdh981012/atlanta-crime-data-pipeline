import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

#######################
# Profile Uniqueness
#######################

# 컬럼별 유니크한 컬럼 개수
print("\nUnique Value Count per Column")
print(df.nunique(),"\n")

# 컬럼별 고유한 값 컬럼 %
print("nUnique Value % per Column")
print((df.nunique()/len(df)*100).round(2),"\n")

# 전체 행이 동일한 중복 데이터 개수
print("Full Row Duplicate Count (전체 행 기준)")
print(df.duplicated().sum(),"\n")

# IncidentNumber 기준 중복 데이터 개수 총합
# 중복 False 제외
print("Duplicate IncidentNumber Row Count (사건 번호 기준)")
print(df["IncidentNumber"].duplicated().sum(),"\n")

# 중복 그룹이 모든 행을 중복을 판단
print("Rows with Duplicate IncidentNumbers")
print(df[df["IncidentNumber"].duplicated(keep=False)], "\n")

# 중복이 발생한 고유 IncidentNumber 개수
print("Duplicate IncidentNumber Group Count")
print(df["IncidentNumber"].duplicated(keep=False).sum() - df["IncidentNumber"].duplicated().sum(), "\n")

# IncidentNumber + NIBRS_Offense 조합의 중복 개수
print("Rows with Duplicate Composite Keys")
print(df[df.duplicated(
    subset=["IncidentNumber", "NIBRS_Offense"],
    keep=False
)].to_string())

# OBJECTID를 제외한 전체 컬럼 기준 중복 검사
print("Duplicate Row Count Excluding OBJECTID")
print(df.drop(columns=["OBJECTID"]).duplicated().sum())