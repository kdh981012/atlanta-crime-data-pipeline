import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

##################
# Profile Schema
##################

# 데이터셋 오버뷰
print("\nDataset Overview")
print("Row Count:", len(df))
print("Column Count:", len(df.columns))
# 전체 행 및 컬럼 수
print("(Row, Col): ", df.shape, "\n")

# 컬럼명
#print("Column Names: ", df.columns)
print("Column Names")
for i, col in enumerate(df.columns, start=1):
    print(f"{i}. {col}")
print("\n")

# 데이터 타입
print("Data Types")
print(df.dtypes, "\n")

# 데이터 구조 및 Non-Null Count
print("Data Structure")
df.info()
print("")

# 샘플 데이터
print("Sample Data")
print(df.head())