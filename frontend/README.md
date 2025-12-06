# Frontend - React + Vite

## Setup

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Configure Environment
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your WebSocket URL
VITE_WEBSOCKET_URL=wss://your-api-id.execute-api.us-east-1.amazonaws.com/prod
```

### 3. Run Development Server
```bash
npm run dev
```

Open http://localhost:3000

## Build for Production

```bash
npm run build
```

Build output will be in `dist/` folder.

## Deploy to S3 + CloudFront

### 1. Create S3 Bucket
```bash
aws s3 mb s3://your-chatbot-frontend
aws s3 website s3://your-chatbot-frontend --index-document index.html --error-document index.html
```

### 2. Upload Build Files
```bash
npm run build
aws s3 sync dist/ s3://your-chatbot-frontend --delete
```

### 3. Create CloudFront Distribution
```bash
aws cloudfront create-distribution \
  --origin-domain-name your-chatbot-frontend.s3.amazonaws.com \
  --default-root-object index.html
```

### 4. Update on Changes
```bash
npm run build
aws s3 sync dist/ s3://your-chatbot-frontend --delete
aws cloudfront create-invalidation --distribution-id YOUR_DIST_ID --paths "/*"
```

## Features

- Real-time WebSocket communication
- Streaming responses with visual feedback
- Auto-reconnection on disconnect
- Responsive design
- Error handling
- Loading states
