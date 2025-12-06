# Backend - Lambda + API Gateway WebSocket

## Prerequisites
- AWS SAM CLI installed
- AWS CLI configured
- AgentCore agent deployed (agent ARN)

## Deployment Steps

### 1. Build
```bash
cd backend
sam build
```

### 2. Deploy
```bash
sam deploy --guided
```

During guided deployment, provide:
- Stack name: `chatbot-backend`
- AWS Region: `us-east-1` (or your preferred region)
- Parameter AgentArn: `your-agentcore-agent-arn`
- Confirm changes: `Y`
- Allow SAM CLI IAM role creation: `Y`
- Save arguments to configuration file: `Y`

### 3. Get WebSocket URL
After deployment, note the `WebSocketURL` from the outputs:
```
wss://xxxxx.execute-api.us-east-1.amazonaws.com/prod
```

## Testing

### Test with wscat
```bash
# Install wscat
npm install -g wscat

# Connect to WebSocket
wscat -c wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod

# Send message
{"message": "Hello, what's the weather?"}
```

## Monitoring

### View Lambda logs
```bash
sam logs -n ChatFunction --stack-name chatbot-backend --tail
```

### CloudWatch Logs
```bash
aws logs tail /aws/lambda/chatbot-backend-ChatFunction-xxxxx --follow
```

## Update Deployment

After making changes:
```bash
sam build
sam deploy
```

## Clean Up

To delete all resources:
```bash
sam delete --stack-name chatbot-backend
```
