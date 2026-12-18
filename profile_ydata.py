import pandas as pd
from ydata_profiling import ProfileReport

df = pd.read_csv("atlanta_crime.csv")

profile = ProfileReport(
    df,
    title="Atlanta Crime Data Profiling Report",
    explorative=True
)

profile.to_file("profiling_report.html")