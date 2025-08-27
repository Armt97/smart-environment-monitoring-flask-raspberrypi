# Smart Environment Monitoring System

IoT system using Raspberry Pi + Sense HAT for data collection and a Flask dashboard for real-time visualization, thresholds/alerts, and AWS integration (API Gateway/Lambda/DynamoDB).

## Run Locally
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask --app flask_app.py run
```


## Environment Variables
Copy `.env.example` to `.env` and set:
- SECRET_KEY
- AWS_REGION
- DYNAMODB_TABLE
- IOT_TOPIC
- API_GATEWAY_URL
```
