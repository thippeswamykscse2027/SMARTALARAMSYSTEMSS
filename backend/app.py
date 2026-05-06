import os
import json
import time
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
from flask import Flask, render_template, request, jsonify, url_for
from flask_socketio import SocketIO, emit
import boto3
from botocore.exceptions import NoCredentialsError, ClientError
from config import Config

# Initialize components
app = Flask(
    __name__,
    template_folder=os.path.join('..', 'frontend', 'templates'),
    static_folder=os.path.join('..', 'frontend', 'static')
)
app.config.from_object(Config)
socketio = SocketIO(app, cors_allowed_origins="*")

# AWS Clients
s3_client = None
sns_client = None

def init_aws():
    global s3_client, sns_client
    try:
        # Try to use profile if specified, otherwise default or env variables
        session = boto3.Session(profile_name='smart-alarm') 
        s3_client = session.client('s3')
        sns_client = session.client('sns', region_name=Config.SNS_TOPIC_ARN.split(':')[3] if ':' in Config.SNS_TOPIC_ARN else 'us-east-1')
        print("✓ AWS Clients initialized with profile 'smart-alarm'")
    except Exception as e:
        print(f"⚠ AWS Profile 'smart-alarm' not found. Falling back to environment variables: {e}")
        try:
            s3_client = boto3.client('s3')
            sns_client = boto3.client('sns', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
            print("✓ AWS Clients initialized with environment variables")
        except Exception as e2:
            print(f"✖ AWS Initialization failed: {e2}. Mock mode active.")

init_aws()

# In-memory storage for demonstration (normally would use DB)
readings_history = []
alerts_history = []
stats = {
    'total_readings': 0,
    'anomalies_detected': 0,
    'active_alerts': 0,
    'anomaly_rate': "0%"
}

# Load ML components
model = None
scaler = None

def load_ml_model():
    global model, scaler
    try:
        if os.path.exists(Config.MODEL_FILE) and os.path.exists(Config.SCALER_FILE):
            with open(Config.MODEL_FILE, 'rb') as f:
                model = pickle.load(f)
            with open(Config.SCALER_FILE, 'rb') as f:
                scaler = pickle.load(f)
            print("✓ ML Model loaded successfully")
        else:
            print("⚠ ML Model files not found. Creating a dummy model for demo...")
            from ml_model.train import train_initial_model
            train_initial_model()
            load_ml_model() # Recursive call to load the newly created model
    except Exception as e:
        print(f"Error loading model: {e}")

# Correcting the load logic in implementation
def load_model_correctly():
    global model, scaler
    try:
        with open(Config.MODEL_FILE, 'rb') as f:
            model = pickle.load(f)
        with open(Config.SCALER_FILE, 'rb') as f:
            scaler = pickle.load(f)
    except:
        pass

# API ROUTES
@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    global stats
    try:
        data = request.json
        device_id = data.get('device_id')
        temp = data.get('temperature')
        humid = data.get('humidity')
        press = data.get('pressure')
        
        # Real prediction logic
        if model and scaler:
            input_data = np.array([[temp, humid, press]])
            scaled_input = scaler.transform(input_data)
            score = float(model.decision_function(scaled_input)[0])
            # In Isolation Forest, negative scores are anomalies
            is_anomaly = 1 if score < 0 else 0
        else:
            # Fallback to mock logic
            score = np.random.uniform(-0.1, 0.1)
            is_anomaly = 1 if (temp > 40 or humid > 80 or score < -0.05) else 0
        
        reading = {
            'id': int(time.time() * 1000),
            'device_id': device_id,
            'temperature': temp,
            'humidity': humid,
            'pressure': press,
            'is_anomaly': bool(is_anomaly),
            'score': score,
            'timestamp': datetime.now().isoformat()
        }
        
        readings_history.append(reading)
        stats['total_readings'] += 1
        
        if is_anomaly:
            stats['anomalies_detected'] += 1
            stats['active_alerts'] += 1
            alert = {
                'id': int(time.time() * 1000),
                'title': f"High Reading on {device_id}",
                'message': f"Potential anomaly detected (Value: {temp}°C, Score: {score:.3f}).",
                'severity': 3,
                'timestamp': reading['timestamp'],
                'is_sent': False
            }
            alerts_history.append(alert)
            
            # Send alert via SNS if configured
            if sns_client:
                try:
                    sns_client.publish(
                        TopicArn=Config.SNS_TOPIC_ARN,
                        Message=f"ALARM: {alert['message']} at {alert['timestamp']}",
                        Subject=f"Smart Alarm: {alert['title']}"
                    )
                    alert['is_sent'] = True
                    print(f"✓ SNS Alert sent for {device_id}")
                except Exception as sns_err:
                    print(f"⚠ SNS Publish failed: {sns_err}")

            socketio.emit('anomaly_detected', reading)
            
        stats['anomaly_rate'] = f"{(stats['anomalies_detected'] / stats['total_readings'] * 100):.1f}%"
        
        return jsonify({'success': True, 'prediction': reading})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    global stats, model, scaler
    try:
        data = request.json
        readings_list = data.get('readings', [])
        anomalies_found = 0
        processed = 0
        
        for r_data in readings_list:
            temp = r_data.get('temperature')
            humid = r_data.get('humidity')
            press = r_data.get('pressure')
            device_id = r_data.get('device_id')
            
            if model and scaler:
                input_data = np.array([[temp, humid, press]])
                scaled_input = scaler.transform(input_data)
                score = float(model.decision_function(scaled_input)[0])
                is_anomaly = 1 if score < 0 else 0
            else:
                score = np.random.uniform(-0.1, 0.1)
                is_anomaly = 1 if (temp > 40 or humid > 80 or score < -0.05) else 0
            
            reading = {
                'id': int(time.time() * 1000) + processed,
                'device_id': device_id,
                'temperature': temp,
                'humidity': humid,
                'pressure': press,
                'is_anomaly': bool(is_anomaly),
                'score': score,
                'timestamp': datetime.now().isoformat()
            }
            
            readings_history.append(reading)
            stats['total_readings'] += 1
            processed += 1
            
            if is_anomaly:
                anomalies_found += 1
                stats['anomalies_detected'] += 1
                stats['active_alerts'] += 1
                alert = {
                    'id': int(time.time() * 1000) + processed,
                    'title': f"Batch Anomaly on {device_id}",
                    'message': f"Anomaly detected in batch (Score: {score:.3f}).",
                    'severity': 2,
                    'timestamp': reading['timestamp'],
                    'is_sent': False
                }
                alerts_history.append(alert)
        
        stats['anomaly_rate'] = f"{(stats['anomalies_detected'] / stats['total_readings'] * 100):.1f}%"
        return jsonify({'success': True, 'total': processed, 'anomalies': anomalies_found})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    return jsonify(stats)

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    return jsonify(alerts_history[-10:])

@app.route('/api/readings', methods=['GET'])
def get_readings():
    return jsonify(readings_history[-20:])

@app.route('/api/alerts/<int:alert_id>/acknowledge', methods=['POST'])
def acknowledge_alert(alert_id):
    global stats
    for alert in alerts_history:
        if alert['id'] == alert_id:
            alert['is_sent'] = True
            stats['active_alerts'] = max(0, stats['active_alerts'] - 1)
            break
    socketio.emit('alert_acknowledged')
    return jsonify({'success': True})

@app.route('/api/export', methods=['GET'])
def export_data():
    try:
        filename = f"export_{int(time.time())}.csv"
        df = pd.DataFrame(readings_history)
        
        if s3_client and not df.empty:
            local_path = os.path.join('logs', filename)
            df.to_csv(local_path, index=False)
            s3_client.upload_file(local_path, Config.S3_BUCKET, filename)
            print(f"✓ Data exported to S3: {Config.S3_BUCKET}/{filename}")
            return jsonify({'success': True, 'file': filename, 'destination': 'S3'})
        else:
            return jsonify({'success': True, 'file': filename, 'destination': 'local (AWS not configured)'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@socketio.on('connect')
def handle_connect():
    emit('connection_response', {'data': 'Connected to Smart Alarm Server'})

if __name__ == '__main__':
    # Ensure models exist and load them
    load_ml_model()
    
    # Ensure logs dir exists
    if not os.path.exists('logs'):
        os.makedirs('logs')
        
    print(f"🚀 Starting Smart Alarm Backend on http://localhost:5000")
    socketio.run(app, debug=True, use_reloader=False, port=5000)
