import pandas as pd

# Load raw data
df = pd.read_csv("atlanta_crime.csv")

#######################
# Profile Consistency
#######################

print("")
# 범죄 발생 시간과 종료 시간 비교 
print("Occured From Date vs Occurred To Date")
invalid_date = df[df["OccurredFromDate"] > df["OccurredToDate"]]

print(invalid_date[
    ["IncidentNumber", "OccurredFromDate",
     "OccurredToDate", "ReportDate"]
].to_string(index=False), "\n")


invalid_date = invalid_date.copy()

invalid_date["Difference_Minutes"] = (
    invalid_date["OccurredFromDate"]
    - invalid_date["OccurredToDate"]
) / 60000

print(invalid_date[
    ["IncidentNumber", "Difference_Minutes"]
], "\n")

print("")

# 발생 종료 시간과 신고 시간 비교
print("Report Date vs Occurred To Date")
invalid_report_date = df[df["OccurredToDate"] > df["ReportDate"]]

print(invalid_report_date[
    ["IncidentNumber", "OccurredFromDate",
     "OccurredToDate", "ReportDate"]
].to_string(index=False), "\n")


invalid_report_date = invalid_report_date.copy()

invalid_report_date["Difference_Minutes"] = (
    invalid_report_date["OccurredToDate"] 
    - invalid_report_date["ReportDate"]
) / 60000

print(invalid_report_date[
    ["IncidentNumber", "Difference_Minutes"]
], "\n")