import boto3

# AWS SSO Profile을 사용하여 Session 생성
session = boto3.Session(
    profile_name="atlanta-crime-dev",
    region_name="us-east-1"
)

# STS Client 생성
sts = session.client("sts")

# AWS 인증 정보 확인
response = sts.get_caller_identity()

print("AWS Connection Successful!")
print("Account:", response["Account"])
print("ARN:", response["Arn"])