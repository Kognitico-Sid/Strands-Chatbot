import boto3
import os
import mimetypes
from pathlib import Path

# Configuration
BUCKET_NAME = "chatbot-frontend-" + boto3.client('sts').get_caller_identity()['Account']
REGION = "us-east-1"

# Initialize clients
s3_client = boto3.client('s3', region_name=REGION)
cloudfront_client = boto3.client('cloudfront', region_name=REGION)

print("Starting frontend deployment...")

# Step 1: Create S3 bucket
print("\n1. Creating S3 bucket...")
try:
    s3_client.create_bucket(Bucket=BUCKET_NAME)
    print(f"✓ Created bucket: {BUCKET_NAME}")
except s3_client.exceptions.BucketAlreadyOwnedByYou:
    print(f"✓ Using existing bucket: {BUCKET_NAME}")
except Exception as e:
    print(f"Error creating bucket: {e}")

# Step 2: Configure bucket for static website hosting
print("\n2. Configuring static website hosting...")
s3_client.put_bucket_website(
    Bucket=BUCKET_NAME,
    WebsiteConfiguration={
        'IndexDocument': {'Suffix': 'index.html'},
        'ErrorDocument': {'Key': 'index.html'}
    }
)
print("✓ Static website hosting enabled")

# Step 3: Disable Block Public Access
print("\n3. Configuring bucket access...")
try:
    s3_client.delete_public_access_block(Bucket=BUCKET_NAME)
    print("✓ Public access configured")
except Exception as e:
    print(f"  Note: {e}")

# Set bucket policy for public read
import json
bucket_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": f"arn:aws:s3:::{BUCKET_NAME}/*"
        }
    ]
}

try:
    s3_client.put_bucket_policy(
        Bucket=BUCKET_NAME,
        Policy=json.dumps(bucket_policy)
    )
    print("✓ Bucket policy set")
except Exception as e:
    print(f"  Note: Bucket policy not set - {e}")

# Step 4: Upload files from dist folder
print("\n4. Uploading files to S3...")
dist_path = Path("frontend/dist")
uploaded_files = 0

for file_path in dist_path.rglob("*"):
    if file_path.is_file():
        # Get relative path
        relative_path = file_path.relative_to(dist_path)
        s3_key = str(relative_path).replace("\\", "/")
        
        # Determine content type
        content_type, _ = mimetypes.guess_type(str(file_path))
        if content_type is None:
            content_type = 'application/octet-stream'
        
        # Upload file
        s3_client.upload_file(
            str(file_path),
            BUCKET_NAME,
            s3_key,
            ExtraArgs={'ContentType': content_type}
        )
        uploaded_files += 1
        print(f"  ✓ Uploaded: {s3_key}")

print(f"\n✓ Uploaded {uploaded_files} files")

# Step 5: Get website URL
website_url = f"http://{BUCKET_NAME}.s3-website-{REGION}.amazonaws.com"

print("\n" + "="*60)
print("✅ FRONTEND DEPLOYMENT COMPLETE!")
print("="*60)
print(f"\nWebsite URL: {website_url}")
print("\nYou can now access your chatbot at the URL above!")
print("\nOptional: Create CloudFront distribution for HTTPS")
print("="*60)
