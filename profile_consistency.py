import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

#######################
# Profile Consistency
#######################

# 발생 시작 시간과 신고 시간 비교
print("\nReport Date vs Occurred From Date")

invalid_report_from_date = df[
    df["OccurredFromDate"] > df["ReportDate"]
].copy()

invalid_report_from_date["Difference_Minutes"] = (
    invalid_report_from_date["OccurredFromDate"]
    - invalid_report_from_date["ReportDate"]
) / 60000

print("Count:", len(invalid_report_from_date))

print(invalid_report_from_date[
    ["IncidentNumber", "OccurredFromDate",
     "ReportDate", "Difference_Minutes"]
].to_string(index=False))

# Mapping Consistency
mapping_columns = [
    ("Day_Number", "Day_of_the_week"),
    ("Zone", "Zone_int"),
    ("BEAT", "BEAT_Text"),
    ("NibrsUcrCode", "NIBRS_Offense"),
    ("NIBRS_Offense", "NIBRS_Bucket"),
    ("NIBRS_Offense", "Crime_Against")
]

for col1, col2 in mapping_columns:

    print(f"\n{col1} vs {col2}")

    mapping_count = df.groupby(col1, dropna=False)[col2].nunique(dropna=False)

    print(mapping_count)

    print("\nMultiple Mappings:")
    print(mapping_count[mapping_count > 1])

    print("\nMapping Details:")
    print(df.groupby([col1, col2], dropna=False).size())
    