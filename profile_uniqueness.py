import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

#######################
# Profile Uniqueness
#######################

# 컬럼별 유니크한 컬럼 개수
print("\nUnqiue Value Count per Column")
print(df.nunique(),"\n")

# 컬럼별 고유한 값 컬럼 %
print("Unqiue Value % per Column")
print((df.nunique()/len(df)*100).round(2),"\n")

# 전체 행이 동일한 중복 데이터 개수
print("Duplicated Value Count per Column")
print(df.duplicated().sum(),"\n")

# IncidentNumber 기준 중복 데이터 개수
print("Duplicated Value Count per Column")
print(df["IncidentNumber"].duplicated().sum(),"\n")


print(df[df["IncidentNumber"].duplicated(keep=False)])