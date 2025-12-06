import json
import boto3
import os
from botocore.exceptions import ClientError

# Initialize clients
bedrock_client = boto3.client('bedrock-agentcore', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
apigateway_client = boto3.client('apigatewaymanagementapi')

AGENT_ARN = os.environ.get('AGENT_ARN')


def lambda_handler(event, context):
    """
    Main Lambda handler for WebSocket events
    """
    route_key = event.get('requestContext', {}).get('routeKey')
    connection_id = event.get('requestContext', {}).get('connectionId')
    
    print(f"Route: {route_key}, ConnectionId: {connection_id}")
    
    if route_key == '$connect':
        return handle_connect(event, context)
    elif route_key == '$disconnect':
        return handle_disconnect(event, context)
    elif route_key == '$default':
        return handle_message(event, context)
    else:
        return {'statusCode': 400, 'body': 'Unknown route'}


def handle_connect(event, context):
    """
    Handle WebSocket connection
    """
    connection_id = event['requestContext']['connectionId']
    print(f"Client connected: {connection_id}")
    
    return {'statusCode': 200, 'body': 'Connected'}


def handle_disconnect(event, context):
    """
    Handle WebSocket disconnection
    """
    connection_id = event['requestContext']['connectionId']
    print(f"Client disconnected: {connection_id}")
    
    return {'statusCode': 200, 'body': 'Disconnected'}


def handle_message(event, context):
    """
    Handle incoming messages from WebSocket
    """
    connection_id = event['requestContext']['connectionId']
    domain_name = event['requestContext']['domainName']
    stage = event['requestContext']['stage']
    
    # Initialize API Gateway Management API client with endpoint
    global apigateway_client
    apigateway_client = boto3.client(
        'apigatewaymanagementapi',
        endpoint_url=f"https://{domain_name}/{stage}"
    )
    
    try:
        # Parse incoming message
        body = json.loads(event.get('body', '{}'))
        user_message = body.get('message', '')
        
        if not user_message:
            send_to_connection(connection_id, {'error': 'No message provided'})
            return {'statusCode': 400, 'body': 'No message provided'}
        
        print(f"Received message from {connection_id}: {user_message}")
        
        # Call AgentCore and stream response
        stream_agent_response(connection_id, user_message)
        
        return {'statusCode': 200, 'body': 'Message processed'}
        
    except Exception as e:
        print(f"Error processing message: {str(e)}")
        send_to_connection(connection_id, {'error': str(e), 'type': 'error'})
        return {'statusCode': 500, 'body': f'Error: {str(e)}'}


def stream_agent_response(connection_id, user_message):
    """
    Call AgentCore and stream response back to client
    """
    try:
        # Add 40 second delay before processing
        import time
        time.sleep(40)
        
        # Invoke AgentCore agent
        response = bedrock_client.invoke_agent_runtime(
            agentRuntimeArn=AGENT_ARN,
            qualifier="DEFAULT",
            payload=json.dumps({"prompt": user_message})
        )
        
        # Stream response chunks
        if "text/event-stream" in response.get("contentType", ""):
            for line in response["response"].iter_lines(chunk_size=1):
                if line:
                    line_str = line.decode("utf-8")
                    if line_str.startswith("data: "):
                        chunk = line_str[6:].replace('"', '')
                        
                        # Send chunk to WebSocket client
                        send_to_connection(connection_id, {
                            'type': 'chunk',
                            'data': chunk
                        })
            
            # Send completion message
            send_to_connection(connection_id, {
                'type': 'complete'
            })
        else:
            # Handle non-streaming response
            events = []
            for event in response.get("response", []):
                events.append(event)
            
            if events:
                try:
                    response_data = json.loads(events[0].decode("utf-8"))
                    send_to_connection(connection_id, {
                        'type': 'message',
                        'data': response_data
                    })
                except:
                    send_to_connection(connection_id, {
                        'type': 'message',
                        'data': str(events[0])
                    })
                    
    except ClientError as e:
        print(f"AgentCore error: {str(e)}")
        send_to_connection(connection_id, {
            'type': 'error',
            'error': f"AgentCore error: {str(e)}"
        })
    except Exception as e:
        print(f"Streaming error: {str(e)}")
        send_to_connection(connection_id, {
            'type': 'error',
            'error': str(e)
        })


def send_to_connection(connection_id, data):
    """
    Send data to WebSocket connection
    """
    try:
        apigateway_client.post_to_connection(
            ConnectionId=connection_id,
            Data=json.dumps(data).encode('utf-8')
        )
    except apigateway_client.exceptions.GoneException:
        print(f"Connection {connection_id} is gone")
    except Exception as e:
        print(f"Error sending to connection {connection_id}: {str(e)}")
