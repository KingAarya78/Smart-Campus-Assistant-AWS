"""Smart Campus Assistant — reconstructed from the Lambda code used in the demonstration."""
import json
import boto3
import uuid
from datetime import datetime, timezone
from botocore.exceptions import ClientError

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('CampusTickets')


def response(status_code, data):
    return {'statusCode': status_code, 'headers': {'Content-Type': 'application/json'}, 'body': json.dumps(data)}


def classify_complaint(description):
    text = description.lower()
    categories = {
        'Electrical': ['light', 'fan', 'electricity', 'power', 'wire'],
        'Plumbing': ['water', 'leak', 'tap', 'pipe', 'toilet'],
        'IT Support': ['wifi', 'wi-fi', 'internet', 'computer', 'network'],
        'Cleanliness': ['garbage', 'dust', 'dirty', 'waste', 'clean'],
        'Infrastructure': ['chair', 'desk', 'door', 'window', 'wall'],
    }
    category = next((name for name, words in categories.items() if any(word in text for word in words)), 'General')
    urgent_words = ['fire', 'sparks', 'danger', 'emergency', 'shock', 'flood', 'urgent']
    priority = 'High' if any(word in text for word in urgent_words) else 'Medium'
    return category, priority


def lambda_handler(event, context):
    try:
        data = event.get('body', event)
        if isinstance(data, str):
            data = json.loads(data)
        if not isinstance(data, dict):
            return response(400, {'message': 'Invalid input'})
        action = data.get('action', 'create')
        if action == 'create':
            description = str(data.get('description', '')).strip()
            location = str(data.get('location', '')).strip()
            if not description or not location:
                return response(400, {'message': 'Description and location are required'})
            category, priority = classify_complaint(description)
            ticket = {'ticket_id': 'TKT-' + uuid.uuid4().hex.upper(), 'description': description,
                      'location': location, 'category': category, 'priority': priority,
                      'status': 'Pending', 'created_at': datetime.now(timezone.utc).isoformat()}
            table.put_item(Item=ticket)
            return response(201, {'message': 'Complaint registered successfully', 'ticket': ticket})
        if action == 'get':
            ticket_id = data.get('ticket_id')
            if not ticket_id:
                return response(400, {'message': 'Ticket ID is required'})
            result = table.get_item(Key={'ticket_id': ticket_id})
            if 'Item' not in result:
                return response(404, {'message': 'Ticket not found'})
            return response(200, result['Item'])
        if action == 'list':
            result = table.scan(Limit=100)
            return response(200, {'tickets': result.get('Items', []), 'has_more': 'LastEvaluatedKey' in result})
        if action == 'update':
            ticket_id, status = data.get('ticket_id'), data.get('status')
            if not ticket_id or status not in ['Pending', 'In Progress', 'Resolved']:
                return response(400, {'message': 'Invalid ticket ID or status'})
            table.update_item(Key={'ticket_id': ticket_id}, UpdateExpression='SET #s = :status',
                              ConditionExpression='attribute_exists(ticket_id)',
                              ExpressionAttributeNames={'#s': 'status'},
                              ExpressionAttributeValues={':status': status})
            return response(200, {'message': 'Ticket status updated successfully'})
        return response(400, {'message': 'Invalid action'})
    except ClientError as error:
        if error.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return response(404, {'message': 'Ticket not found'})
        print(str(error))
        return response(500, {'message': 'Database operation failed'})
    except Exception as error:
        print(str(error))
        return response(500, {'message': 'Internal server error'})
