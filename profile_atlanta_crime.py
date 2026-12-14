import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

# Dataset overview
print("Row Count:", len(df))
print("Column Count:", len(df.columns))

# Data Types
print(df.dtypes)
