# Serverless Chatbot Deployment Guide
## Lambda + API Gateway WebSocket + React Frontend

---

## Architecture Overview

```
User Browser (React)
    ↓
CloudFront (CDN) → S3 (Static Hosting)
    ↓
API Gateway (WebSocket)
    ↓
Lambda Function (Python)
    ↓
Bedrock AgentCore Runtime
```

**Note:** This is a simplified architecture without DynamoDB. The connectionId is automatically provided by API Gateway in the Lambda event, making connection tracking unnecessary for simple 1-to-1 chat.

---

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured
- Node.js 18+ installed
- Python 3.12+ installed
- AWS SAM CLI installed
- AgentCore agent already deployed (agent ARN available)

---

## Phase 1: Backend Setup (Lambda + API Gateway WebSocket)

### Step 1: Create Project Structure
- Create backend directory
- Create Lambda function handler file
- Create SAM template file
- Create requirements.txt for Lambda dependencies

### Step 2: Configure Lambda Function
- Set up Lambda handler for WebSocket events ($connect, $disconnect, $default)
- Configure environment variables (AGENT_ARN, REGION)
- Set up IAM role with permissions for AgentCore and API Gateway Management API

### Step 3: Deploy Backend with SAM
- Run SAM build
- Run SAM deploy with guided mode
- Note the WebSocket API endpoint URL
- Verify Lambda function is created
- Test WebSocket connection

### Step 4: Configure Permissions
- Configure Lambda execution role
- Add AgentCore invoke permissions (bedrock:InvokeModel, bedrock:InvokeModelWithResponseStream)
- Add API Gateway Management API permissions (execute-api:ManageConnections, execute-api:Invoke)

---

## Phase 2: Frontend Setup (React + Vite)

### Step 1: Create React Project
- Initialize Vite project with React template
- Install dependencies (WebSocket client library)
- Install Tailwind CSS
- Set up project structure

### Step 2: Create Components
- Create ChatContainer component
- Create ChatMessage component
- Create ChatInput component
- Create WebSocket hook for connection management

### Step 3: Configure WebSocket Client
- Set up WebSocket connection to API Gateway
- Handle connection, disconnection, and errors
- Implement message sending and receiving
- Add reconnection logic

### Step 4: Build UI
- Design chat interface
- Add message history display
- Add input field with send button
- Add loading states and error handling
- Add typing indicators

### Step 5: Configure Environment Variables
- Create .env file for WebSocket URL
- Add API Gateway WebSocket endpoint
- Configure for production build

---

## Phase 3: Frontend Deployment (S3 + CloudFront)

### Step 1: Build React App
- Run production build
- Verify build output in dist folder
- Test build locally

### Step 2: Create S3 Bucket
- Create S3 bucket for static hosting
- Enable static website hosting
- Configure bucket policy for public read access
- Upload build files to S3

### Step 3: Create CloudFront Distribution
- Create CloudFront distribution pointing to S3
- Configure default root object (index.html)
- Set up error pages (404 → index.html for SPA routing)
- Enable HTTPS
- Note CloudFront domain name

### Step 4: Configure DNS (Optional)
- Create Route 53 hosted zone
- Request ACM certificate
- Add CNAME record pointing to CloudFront
- Update CloudFront with custom domain

---

## Phase 4: Testing and Validation

### Step 1: Test Backend
- Test WebSocket connection using wscat
- Send test messages
- Verify Lambda logs in CloudWatch
- Check API Gateway metrics for connections

### Step 2: Test Frontend
- Open CloudFront URL in browser
- Test WebSocket connection
- Send messages to agent
- Verify streaming responses
- Test error handling and reconnection

### Step 3: End-to-End Testing
- Test complete user flow
- Verify message delivery
- Check response streaming
- Test multiple concurrent users
- Monitor CloudWatch logs



## Deployment Commands Summary

### Backend Deployment
1. `sam build`
2. `sam deploy --guided`
3. Note WebSocket API endpoint

### Frontend Deployment
1. `npm run build`
2. `aws s3 sync dist/ s3://your-bucket-name`
3. `aws cloudfront create-invalidation --distribution-id XXX --paths "/*"`

## Troubleshooting

### WebSocket Connection Issues
- Check API Gateway endpoint URL
- Verify CORS configuration
- Check Lambda execution role permissions
- Review CloudWatch logs

### Lambda Timeout Issues
- Increase Lambda timeout (max 15 minutes)
- Optimize AgentCore response handling
- Check network connectivity

### Frontend Not Loading
- Verify S3 bucket policy
- Check CloudFront distribution status
- Clear browser cache
- Verify build files uploaded correctly

---

## Useful AWS CLI Commands

### Check Lambda logs
```
aws logs tail /aws/lambda/your-function-name --follow
```

### Test WebSocket locally
```
wscat -c wss://your-api-id.execute-api.region.amazonaws.com/prod
```

### Invalidate CloudFront cache
```
aws cloudfront create-invalidation --distribution-id XXX --paths "/*"
```

### Check API Gateway connections
```
aws apigatewayv2 get-connections --api-id your-api-id
```

---

## Resources and Documentation

- AWS Lambda: https://docs.aws.amazon.com/lambda/
- API Gateway WebSocket: https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-websocket-api.html
- AWS SAM: https://docs.aws.amazon.com/serverless-application-model/
- React: https://react.dev/
- Vite: https://vitejs.dev/
- Tailwind CSS: https://tailwindcss.com/

---

## Support and Maintenance

### Regular Maintenance Tasks
- Review CloudWatch logs weekly
- Monitor costs monthly
- Update Lambda runtime when needed
- Update frontend dependencies
- Review security best practices

### Backup Strategy
- Enable S3 versioning
- Store SAM templates in version control
- Document configuration changes
