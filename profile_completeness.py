import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

#######################
# Profile Completeness
#######################

# 컬럼별 Null 개수
print("\nNull Count per Column")
print(df.isna().sum())

# 컬럼별 Non-Null 개수
print("\nNon-Null Count per Column")
print(df.notna().sum())

# 컬럼별 Null %
print("\nMissing % per Column")
print((df.isna().mean() * 100).round(2))

# 컬럼별 Non-Null %
print("\nCompleteness % per Column")
print((df.notna().mean() * 100).round(2))