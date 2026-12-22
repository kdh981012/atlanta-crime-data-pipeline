import boto3

session = boto3.Session(
    profile_name="atlanta-crime-dev",
    region_name="us-east-1"
)

s3 = session.client("s3")

BUCKET_NAME = "atlanta-crime-data-pipeline-dev"

file_path = "atlanta_crime.csv"
object_key = "raw/test/atlanta_crime.csv"

s3.upload_file(
    file_path,
    BUCKET_NAME,
    object_key
)

print("S3 Upload Successful!")
print(f"s3://{BUCKET_NAME}/{object_key}")