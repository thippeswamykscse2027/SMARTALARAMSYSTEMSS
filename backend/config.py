import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-123'
    S3_BUCKET = os.environ.get('S3_BUCKET') or 'smart-alarm-iot-data'
    SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN') or 'arn:aws:sns:us-east-1:123456789012:SmartAlarm'
    LOG_FILE = os.path.join('logs', 'app.log')
    DATA_FILE = os.path.join('ml_model', 'iot_data.csv')
    MODEL_FILE = os.path.join('ml_model', 'model.pkl')
    SCALER_FILE = os.path.join('ml_model', 'scaler.pkl')
