import boto3
import json

# Initialize IAM client
iam_client = boto3.client('iam')

role_name = "MarketplaceAccessRole"

# Updated trust policy with bedrock-agentcore
trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": [
                    "bedrock.amazonaws.com",
                    "bedrock-agentcore.amazonaws.com"
                ]
            },
            "Action": "sts:AssumeRole"
        }
    ]
}

# Complete permissions policy
permissions_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "aws-marketplace:ViewSubscriptions",
                "aws-marketplace:Subscribe"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "ecr:GetAuthorizationToken",
                "ecr:BatchGetImage",
                "ecr:GetDownloadUrlForLayer"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream"
            ],
            "Resource": "*"
        }
    ]
}

try:
    print(f"Updating trust policy for role: {role_name}")
    
    iam_client.update_assume_role_policy(
        RoleName=role_name,
        PolicyDocument=json.dumps(trust_policy)
    )
    
    print(f"✓ Trust policy updated successfully")
    print(f"\nThe role can now be assumed by:")
    print("  - bedrock.amazonaws.com")
    print("  - bedrock-agentcore.amazonaws.com")
    
    # Update permissions policy with ECR and Bedrock access
    print(f"\nUpdating permissions policy with ECR and Bedrock access...")
    iam_client.put_role_policy(
        RoleName=role_name,
        PolicyName="MarketplaceECRBedrockAccessPolicy",
        PolicyDocument=json.dumps(permissions_policy)
    )
    
    print(f"✓ Permissions policy updated successfully")
    print(f"\nPermissions added:")
    print("  - aws-marketplace:ViewSubscriptions")
    print("  - aws-marketplace:Subscribe")
    print("  - ecr:GetAuthorizationToken")
    print("  - ecr:BatchGetImage")
    print("  - ecr:GetDownloadUrlForLayer")
    print("  - bedrock:InvokeModel")
    print("  - bedrock:InvokeModelWithResponseStream")
    
    role_arn = iam_client.get_role(RoleName=role_name)['Role']['Arn']
    print(f"\nRole ARN: {role_arn}")
    
except Exception as e:
    print(f"Error updating role: {e}")
