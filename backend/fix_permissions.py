import boto3
import json

iam = boto3.client('iam')

policy_document = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock-agentcore:InvokeAgentRuntime"
            ],
            "Resource": "*"
        }
    ]
}

print("Adding AgentCore permissions to Lambda role...")
iam.put_role_policy(
    RoleName='chatbot-backend-lambda-role',
    PolicyName='AgentCorePolicy',
    PolicyDocument=json.dumps(policy_document)
)

print("✓ Permissions updated successfully!")
print("\nThe Lambda function can now invoke AgentCore.")
print("Try sending a message in the chatbot again.")
