import boto3
import zipfile
import os
import json
import time

# Configuration
STACK_NAME = "chatbot-backend"
REGION = "us-east-1"
AGENT_ARN = "arn:aws:bedrock-agentcore:us-east-1:911260824006:runtime/strands_claude_streaming-lTaOCn44lt"

# Initialize clients
lambda_client = boto3.client('lambda', region_name=REGION)
apigatewayv2_client = boto3.client('apigatewayv2', region_name=REGION)
iam_client = boto3.client('iam')

print("Starting deployment...")

# Step 1: Create Lambda execution role
print("\n1. Creating IAM role for Lambda...")
role_name = f"{STACK_NAME}-lambda-role"

trust_policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"Service": "lambda.amazonaws.com"},
        "Action": "sts:AssumeRole"
    }]
}

try:
    role_response = iam_client.create_role(
        RoleName=role_name,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Description="Lambda execution role for chatbot"
    )
    role_arn = role_response['Role']['Arn']
    print(f"✓ Created role: {role_arn}")
    
    # Wait for role to be available
    time.sleep(10)
except iam_client.exceptions.EntityAlreadyExistsException:
    role_arn = iam_client.get_role(RoleName=role_name)['Role']['Arn']
    print(f"✓ Using existing role: {role_arn}")

# Attach policies
print("2. Attaching policies to role...")
policies = [
    "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
]

for policy_arn in policies:
    try:
        iam_client.attach_role_policy(RoleName=role_name, PolicyArn=policy_arn)
        print(f"✓ Attached policy: {policy_arn}")
    except:
        print(f"  Policy already attached: {policy_arn}")

# Create inline policy for Bedrock and API Gateway
inline_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "execute-api:ManageConnections",
                "execute-api:Invoke"
            ],
            "Resource": "*"
        }
    ]
}

try:
    iam_client.put_role_policy(
        RoleName=role_name,
        PolicyName="BedrockAndApiGatewayPolicy",
        PolicyDocument=json.dumps(inline_policy)
    )
    print("✓ Added inline policy for Bedrock and API Gateway")
except Exception as e:
    print(f"  Policy already exists or error: {e}")

# Step 2: Create Lambda deployment package
print("\n3. Creating Lambda deployment package...")
zip_file = "lambda_function.zip"

with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
    zipf.write('backend/lambda_handler.py', 'lambda_handler.py')

print(f"✓ Created {zip_file}")

# Step 3: Create or update Lambda function
print("\n4. Creating Lambda function...")
function_name = f"{STACK_NAME}-function"

with open(zip_file, 'rb') as f:
    zip_content = f.read()

try:
    lambda_response = lambda_client.create_function(
        FunctionName=function_name,
        Runtime='python3.12',
        Role=role_arn,
        Handler='lambda_handler.lambda_handler',
        Code={'ZipFile': zip_content},
        Timeout=900,
        MemorySize=512,
        Environment={
            'Variables': {
                'AGENT_ARN': AGENT_ARN
            }
        }
    )
    function_arn = lambda_response['FunctionArn']
    print(f"✓ Created Lambda function: {function_arn}")
except lambda_client.exceptions.ResourceConflictException:
    print("  Function exists, updating...")
    lambda_client.update_function_code(
        FunctionName=function_name,
        ZipFile=zip_content
    )
    lambda_client.update_function_configuration(
        FunctionName=function_name,
        Environment={
            'Variables': {
                'AGENT_ARN': AGENT_ARN
            }
        }
    )
    function_arn = lambda_client.get_function(FunctionName=function_name)['Configuration']['FunctionArn']
    print(f"✓ Updated Lambda function: {function_arn}")

# Clean up zip file
os.remove(zip_file)

# Wait for Lambda to be ready
time.sleep(5)

# Step 4: Create WebSocket API
print("\n5. Creating WebSocket API...")
api_name = f"{STACK_NAME}-websocket-api"

try:
    api_response = apigatewayv2_client.create_api(
        Name=api_name,
        ProtocolType='WEBSOCKET',
        RouteSelectionExpression='$request.body.action'
    )
    api_id = api_response['ApiId']
    print(f"✓ Created WebSocket API: {api_id}")
except Exception as e:
    # Find existing API
    apis = apigatewayv2_client.get_apis()
    api_id = None
    for api in apis['Items']:
        if api['Name'] == api_name:
            api_id = api['ApiId']
            break
    if api_id:
        print(f"✓ Using existing API: {api_id}")
    else:
        raise e

# Step 5: Create Lambda integration
print("\n6. Creating Lambda integration...")
integration_uri = f"arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/{function_arn}/invocations"

integration_response = apigatewayv2_client.create_integration(
    ApiId=api_id,
    IntegrationType='AWS_PROXY',
    IntegrationUri=integration_uri,
    PayloadFormatVersion='1.0'
)
integration_id = integration_response['IntegrationId']
print(f"✓ Created integration: {integration_id}")

# Step 6: Create routes
print("\n7. Creating routes...")
routes = ['$connect', '$disconnect', '$default']

for route_key in routes:
    try:
        apigatewayv2_client.create_route(
            ApiId=api_id,
            RouteKey=route_key,
            Target=f"integrations/{integration_id}"
        )
        print(f"✓ Created route: {route_key}")
    except:
        print(f"  Route already exists: {route_key}")

# Step 7: Add Lambda permission
print("\n8. Adding Lambda permission for API Gateway...")
statement_id = f"{STACK_NAME}-apigateway-invoke"

try:
    lambda_client.add_permission(
        FunctionName=function_name,
        StatementId=statement_id,
        Action='lambda:InvokeFunction',
        Principal='apigateway.amazonaws.com',
        SourceArn=f"arn:aws:execute-api:{REGION}:{boto3.client('sts').get_caller_identity()['Account']}:{api_id}/*"
    )
    print("✓ Added Lambda permission")
except lambda_client.exceptions.ResourceConflictException:
    print("  Permission already exists")

# Step 8: Create deployment and stage
print("\n9. Creating deployment and stage...")
deployment_response = apigatewayv2_client.create_deployment(
    ApiId=api_id
)
deployment_id = deployment_response['DeploymentId']

try:
    apigatewayv2_client.create_stage(
        ApiId=api_id,
        StageName='prod',
        DeploymentId=deployment_id
    )
    print("✓ Created stage: prod")
except:
    apigatewayv2_client.update_stage(
        ApiId=api_id,
        StageName='prod',
        DeploymentId=deployment_id
    )
    print("✓ Updated stage: prod")

# Get WebSocket URL
websocket_url = f"wss://{api_id}.execute-api.{REGION}.amazonaws.com/prod"

print("\n" + "="*60)
print("✅ DEPLOYMENT COMPLETE!")
print("="*60)
print(f"\nWebSocket URL: {websocket_url}")
print(f"\nSave this URL for your frontend .env file:")
print(f"VITE_WEBSOCKET_URL={websocket_url}")
print("\n" + "="*60)
