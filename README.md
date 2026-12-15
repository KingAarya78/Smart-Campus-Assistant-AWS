# Smart Campus Assistant

**Symbiosis AWS Module | ZEAL Institutes, Pune**

An educational cloud-based campus complaint reporting and tracking prototype. Students can submit a campus issue with a location; Python assigns a category and priority using keywords, generates a unique ticket ID, and stores the complaint in DynamoDB. A local dashboard supports listing, tracking and updating tickets.

## Architecture

```mermaid
flowchart TD
    A[Local browser dashboard] --> B[Python localhost server]
    B -->|IAM-signed HTTPS POST| C[Amazon API Gateway HTTP API]
    C --> D[AWS Lambda - Python]
    D --> E[Amazon DynamoDB]
    D --> F[CloudWatch Logs]
```

| Technology | Role |
| --- | --- |
| API Gateway | HTTP API, POST /tickets, payload version 2.0 |
| IAM | Authentication and execution permissions |
| Lambda | Complaint processing and database operations |
| DynamoDB | CampusTickets table, string partition key ticket_id |
| CloudWatch | Lambda execution logging |
| Python, Boto3, Botocore | Local server and AWS request signing |
| HTML, CSS, JavaScript | Local dashboard |

## Demonstrated and pending tests

Verified in the original environment: Lambda complaint creation (201), DynamoDB record persistence, authenticated API listing (200), and dashboard loading existing AWS data. Individual ticket lookup, frontend complaint creation and status updates are implemented but their live tests have not been confirmed. The repository copy has not been tested against live AWS; its endpoint is intentionally supplied at runtime. The Lambda source is reconstructed from the code used during the tutorial, not independently exported from the deployed function.

## Set up the AWS backend

1. Select a region (original demonstration: Sydney, `ap-southeast-2`). Create an on-demand DynamoDB table `CampusTickets`, partition key `ticket_id` (String), no sort key.
2. Create a Python Lambda function `CampusAssistantBackend`. Use `lambda_function.py` as the source, handler `lambda_function.lambda_handler`.
3. Assign a dedicated Lambda execution role allowing CloudWatch logging and `dynamodb:PutItem`, `dynamodb:GetItem`, `dynamodb:Scan`, `dynamodb:UpdateItem` restricted to the table ARN. The original demo used a broader managed role; a restricted role is recommended for reproduction.
4. Create an API Gateway HTTP API `CampusAssistantAPI`. Integrate Lambda with payload format 2.0. Create `POST /tickets`, attach built-in IAM authorization, and deploy to `$default`. Ensure API Gateway has permission to invoke Lambda. Do not deploy an unauthenticated route.
5. For the demo caller, grant `execute-api:Invoke` only on the relevant API route. The local proxy uses server-side HTTPS so cross-origin browser access is not required. The original API additionally had localhost CORS configured.

## Run locally (Windows PowerShell)

Install Python and AWS CLI v2. Open a PowerShell terminal in the repository folder.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
aws login --region ap-southeast-2
aws configure set region ap-southeast-2
aws sts get-caller-identity
$env:AWS_REGION = 'ap-southeast-2'
$env:CAMPUS_API_URL = 'https://YOUR-API-ID.execute-api.ap-southeast-2.amazonaws.com/tickets'
python app.py
```

Replace the placeholder with your own deployed endpoint. If browser-based `aws login` is not supported for your account, use your organization's approved AWS CLI authentication method. Open http://127.0.0.1:8000. Press Ctrl+C to stop the local server. Credentials are obtained through the SDK, never stored in the source code. The reviewer needs their own authorized AWS identity and deployed backend; the repository alone does not grant access to the original AWS account.

## Demo

Submit a fictional complaint such as `There is a broken light in the classroom.` with location `D Building, 2nd Floor`. Expected category: Electrical; priority: Medium; status: Pending. Use its ticket ID to track it, then test changing the status to In Progress and Resolved. Check DynamoDB and refresh the dashboard.

## Limitations and future enhancements

This is a localhost-only educational MVP with rule-based categorization (not generative AI). The dashboard is an operator demo, not separate student/admin accounts. Listing is capped at the first DynamoDB scan page (up to 100 evaluated items). Use fictional data only. Gemini AI, WhatsApp, Make.com, LeminAI, S3, EC2, RDS, Rekognition and Polly are proposed enhancements, not implemented features.

## Costs and cleanup

AWS requests, data storage and logs can incur charges. Check Billing and Cost Management. After the assessment, when no longer needed, delete the API, Lambda, DynamoDB table (this deletes ticket data) and its log group; remove dedicated project IAM permissions if appropriate. Do not delete shared roles or unrelated resources. Log out of local AWS CLI sessions when finished.
