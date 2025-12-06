import boto3
import json

# Initialize IAM client
iam_client = boto3.client('iam')

role_name = "MarketplaceAccessRole"

# Define the trust policy (who can assume this role)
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

# Define the permissions policy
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
        }
    ]
}

try:
    # Create the IAM role
    print(f"Creating IAM role: {role_name}")
    create_role_response = iam_client.create_role(
        RoleName=role_name,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Description="Role for AWS Marketplace access with ViewSubscriptions and Subscribe permissions"
    )
    
    role_arn = create_role_response['Role']['Arn']
    print(f"✓ Role created successfully: {role_arn}")
    
    # Create and attach inline policy
    policy_name = "MarketplaceAccessPolicy"
    print(f"\nAttaching policy: {policy_name}")
    
    iam_client.put_role_policy(
        RoleName=role_name,
        PolicyName=policy_name,
        PolicyDocument=json.dumps(permissions_policy)
    )
    
    print(f"✓ Policy attached successfully")
    
    print(f"\n{'='*60}")
    print(f"Role ARN: {role_arn}")
    print(f"Role Name: {role_name}")
    print(f"Permissions: aws-marketplace:ViewSubscriptions, aws-marketplace:Subscribe")
    print(f"{'='*60}")
    
except iam_client.exceptions.EntityAlreadyExistsException:
    print(f"Role '{role_name}' already exists")
    role_arn = iam_client.get_role(RoleName=role_name)['Role']['Arn']
    print(f"Existing Role ARN: {role_arn}")
    
    # Update the policy if role exists
    print(f"\nUpdating policy on existing role...")
    iam_client.put_role_policy(
        RoleName=role_name,
        PolicyName="MarketplaceAccessPolicy",
        PolicyDocument=json.dumps(permissions_policy)
    )
    print("✓ Policy updated successfully")
    
except Exception as e:
    print(f"Error creating role: {e}")
