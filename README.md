# Smart Alarm IoT System

Real-time IoT Anomaly Detection System using Machine Learning with AWS S3 & SNS integration.

## Project Structure

```
smart-alarm-iot/
├── backend/                    # Backend (Python/Flask)
│   ├── app.py                  # Main Flask application
│   ├── config.py               # Configuration settings
│   ├── configure_aws.py        # AWS profile setup utility
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Environment variables
│   ├── ml_model/               # Machine Learning
│   │   ├── train.py            # Model training script
│   │   ├── model.pkl           # Trained Isolation Forest model
│   │   ├── scaler.pkl          # StandardScaler
│   │   └── iot_data.csv        # Training dataset
│   └── logs/                   # Export & log files
│
├── frontend/                   # Frontend (HTML/CSS/JS)
│   ├── templates/
│   │   └── dashboard.html      # Main dashboard page
│   └── static/
│       ├── css/
│       │   └── style.css       # Stylesheet
│       ├── js/
│       │   ├── main.js         # Main application logic
│       │   └── chart.js        # Chart configuration
│       └── images/
│           └── favicon.ico     # Favicon
│
├── .gitignore
└── README.md
```

## How to Run

```bash
# 1. Navigate to backend
cd backend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python app.py
```

The app will start at **http://localhost:5000**

## Features

- **Single & Batch Prediction** — Submit sensor readings (temperature, humidity, pressure) for anomaly detection
- **ML-Powered Detection** — Isolation Forest model for real-time anomaly scoring
- **Real-time Alerts** — WebSocket-powered live alert notifications
- **AWS Integration** — SNS for alerts, S3 for data export
- **Interactive Dashboard** — Stats, charts, readings table, and alert management
"# SMARTALARAMSYSTEMSS" 
"# SMARTALARAMSYSTEMSS" 
