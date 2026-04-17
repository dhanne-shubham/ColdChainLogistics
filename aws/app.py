import json
import os
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
sqs = boto3.client('sqs')

TELEMETRY_TABLE = os.environ.get('TELEMETRY_TABLE', 'ColdChainTelemetry')
ALERTS_TABLE = os.environ.get('ALERTS_TABLE', 'ColdChainAlerts')
QUEUE_URL = os.environ.get('QUEUE_URL')

def handler(event, context):
    print("Received event:", json.dumps(event))
    
    # 1. API Gateway Invocation (Ingest and GET endpoints)
    if 'httpMethod' in event:
        path = event.get('path', '')
        
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'OPTIONS,POST,GET',
            'Access-Control-Allow-Headers': 'Content-Type'
        }
        
        if event['httpMethod'] == 'OPTIONS':
            return {'statusCode': 200, 'headers': headers, 'body': ''}
            
        if event['httpMethod'] == 'POST' and '/api/ingest' in path:
            body = json.loads(event.get('body', '{}'))
            records = body.get('records', [])
            
            if records:
                sqs.send_message(
                    QueueUrl=QUEUE_URL,
                    MessageBody=json.dumps(records)
                )
                
            return {
                'statusCode': 202,
                'headers': headers,
                'body': json.dumps({'status': 'Queued in AWS SQS'})
            }
            
        elif event['httpMethod'] == 'GET' and '/api/dashboard/data' in path:
            telemetry_table = dynamodb.Table(TELEMETRY_TABLE)
            alerts_table = dynamodb.Table(ALERTS_TABLE)
            
            t_resp = telemetry_table.scan()
            
            latest_telemetry = {}
            for item in t_resp.get('Items', []):
                t_id = item['truck_id']
                if t_id not in latest_telemetry or item['timestamp'] > latest_telemetry[t_id]['timestamp']:
                    lat_telemetry = {k: float(v) if isinstance(v, Decimal) else v for k, v in item.items()}
                    latest_telemetry[t_id] = lat_telemetry
            
            a_resp = alerts_table.scan()
            alerts = sorted(a_resp.get('Items', []), key=lambda x: x['timestamp'], reverse=True)[:10]
            alerts = [{k: float(v) if isinstance(v, Decimal) else v for k, v in item.items()} for item in alerts]
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({
                    'telemetry': list(latest_telemetry.values()),
                    'alerts': alerts
                })
            }
            
    # 2. SQS Invocation (Process records asynchronously)
    elif 'Records' in event:
        telemetry_table = dynamodb.Table(TELEMETRY_TABLE)
        alerts_table = dynamodb.Table(ALERTS_TABLE)
        
        for record in event['Records']:
            body = record.get('body')
            items = json.loads(body)
            
            for item in items:
                if item.get("type", "") == "batch_update":
                    telemetry_table.put_item(Item={
                        'truck_id': item.get("truck_id"),
                        'timestamp': Decimal(str(item.get("timestamp"))),
                        'temperature': Decimal(str(item.get("avg_temperature"))),
                        'humidity': Decimal(str(item.get("avg_humidity"))),
                        'lat': Decimal(str(item.get("latest_gps", {}).get("lat", 0))),
                        'lng': Decimal(str(item.get("latest_gps", {}).get("lng", 0)))
                    })
                elif item.get("type", "") == "alert":
                    alerts_table.put_item(Item={
                        'truck_id': item.get("truck_id"),
                        'timestamp': Decimal(str(item.get("timestamp"))),
                        'reason': item.get("reason"),
                        'raw_data': str(item.get("raw_data"))
                    })
        return {'statusCode': 200}
