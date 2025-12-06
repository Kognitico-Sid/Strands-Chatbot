# Quick Start Guide

## Prerequisites
- AWS Account configured
- AWS SAM CLI installed
- Node.js 18+ installed
- AgentCore agent deployed (get the ARN)

---

## Step 1: Deploy Backend

```bash
cd backend

# Build
sam build

# Deploy (follow prompts)
sam deploy --guided
```

**During deployment, provide:**
- Stack name: `chatbot-backend`
- AWS Region: `us-east-1`
- Parameter AgentArn: `<your-agentcore-agent-arn>`
- Confirm changes: `Y`
- Allow SAM CLI IAM role creation: `Y`

**Save the WebSocket URL from outputs:**
```
WebSocketURL: wss://xxxxx.execute-api.us-east-1.amazonaws.com/prod
```

---

## Step 2: Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env
```

**Edit `.env` and add your WebSocket URL:**
```
VITE_WEBSOCKET_URL=wss://xxxxx.execute-api.us-east-1.amazonaws.com/prod
```

---

## Step 3: Run Locally

```bash
# In frontend directory
npm run dev
```

Open http://localhost:3000 and start chatting!

---

## Step 4: Deploy Frontend to AWS (Optional)

### Create S3 Bucket
```bash
aws s3 mb s3://my-chatbot-frontend
```

### Build and Upload
```bash
npm run build
aws s3 sync dist/ s3://my-chatbot-frontend --acl public-read
```

### Enable Static Website Hosting
```bash
aws s3 website s3://my-chatbot-frontend \
  --index-document index.html \
  --error-document index.html
```

### Get Website URL
```
http://my-chatbot-frontend.s3-website-us-east-1.amazonaws.com
```

---

## Testing

### Test Backend with wscat
```bash
npm install -g wscat
wscat -c wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod

# Send message
{"message": "Hello!"}
```

### View Lambda Logs
```bash
sam logs -n ChatFunction --stack-name chatbot-backend --tail
```

---

## Troubleshooting

### WebSocket Connection Failed
- Check WebSocket URL in `.env`
- Verify backend is deployed
- Check Lambda logs for errors

### No Response from Agent
- Verify AgentArn is correct
- Check Lambda has AgentCore permissions
- Review CloudWatch logs

### CORS Issues
- WebSocket doesn't use CORS
- If using HTTP API, add CORS configuration

---

## Clean Up

### Delete Backend
```bash
cd backend
sam delete --stack-name chatbot-backend
```

### Delete Frontend
```bash
aws s3 rb s3://my-chatbot-frontend --force
```

---

## Next Steps

1. Add authentication (Cognito)
2. Add conversation history
3. Customize UI styling
4. Add CloudFront for HTTPS
5. Set up custom domain
6. Add monitoring and alerts

---

## Costs

**Estimated monthly costs:**
- Lambda: $0-5 (free tier)
- API Gateway WebSocket: $1-3
- S3: $0.50-1
- CloudFront (optional): $1-5
- **Total: ~$3-10/month**

---

## Support

For issues or questions:
1. Check CloudWatch logs
2. Review DEPLOYMENT_GUIDE.md
3. Check backend/README.md and frontend/README.md
