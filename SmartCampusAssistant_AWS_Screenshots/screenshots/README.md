# AWS implementation evidence

Original screenshots captured during development on 14–15 December 2026. Screenshots have been cropped and some identifiers obscured for public sharing; no execution results were fabricated or changed.

| File | Evidence |
|---|---|
| 01_DynamoDB_Table_Active.png | CampusTickets table created and active, on-demand capacity. |
| 02_Lambda_Function_Created.png | CampusAssistantBackend function created. |
| 03_Lambda_Complaint_Created_201.png | Successful complaint registration, HTTP-style status 201. |
| 04_Lambda_Execution_Logs.png | Lambda invocation report and resource usage. |
| 05_DynamoDB_Stored_Complaint.png | One sample complaint persisted in DynamoDB. |
| 06_API_Gateway_Deployment.png | API deployed to the default stage with IAM authorization. |
| 07_IAM_Authorization.png | IAM authorizer attached to POST /tickets. |
| 08_Authenticated_API_Test_200.png | Signed API request successfully listed the stored ticket. |
| 09_Working_Frontend_AWS_Connected.png | Local dashboard connected to AWS and displaying one pending ticket. |

These screenshots demonstrate the tested creation/listing workflow. They do not establish that frontend complaint creation, individual ticket lookup, or status updates were tested successfully. Gemini AI, EC2, WhatsApp and S3 hosting are not part of this demonstrated MVP.
