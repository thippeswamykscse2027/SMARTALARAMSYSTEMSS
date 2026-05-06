// static/js/main.js

const socket = io();

// DOM Elements
const predictBtn = document.getElementById('predictBtn');
const batchBtn = document.getElementById('batchBtn');
const refreshBtn = document.getElementById('refreshBtn');
const clearBtn = document.getElementById('clearBtn');
const exportBtn = document.getElementById('exportBtn');

const deviceSelect = document.getElementById('deviceSelect');
const tempInput = document.getElementById('tempInput');
const humidInput = document.getElementById('humidInput');
const pressInput = document.getElementById('pressInput');
const csvInput = document.getElementById('csvInput');

const statsElements = {
    totalReadings: document.getElementById('totalReadings'),
    anomalies: document.getElementById('anomaliesCount'),
    activeAlerts: document.getElementById('activeAlerts'),
    anomalyRate: document.getElementById('anomalyRate')
};

const alertsList = document.getElementById('alertsList');
const readingsTable = document.getElementById('readingsTable').querySelector('tbody');
const notification = document.getElementById('notification');

let anomalyChart = null;

// ==================== INITIALIZATION ====================

document.addEventListener('DOMContentLoaded', () => {
    console.log('✓ App loaded');
    loadStats();
    loadAlerts();
    loadReadings();
    initChart();

    // Auto-refresh every 5 seconds
    setInterval(loadStats, 5000);
    setInterval(loadReadings, 5000);
    setInterval(loadAlerts, 5000);
});

// ==================== EVENT LISTENERS ====================

predictBtn.addEventListener('click', () => {
    const device = deviceSelect.value;
    const temp = parseFloat(tempInput.value);
    const humid = parseFloat(humidInput.value);
    const press = parseFloat(pressInput.value);

    if (isNaN(temp) || isNaN(humid) || isNaN(press)) {
        showNotification('Please enter valid numbers', 'error');
        return;
    }

    predictSingle(device, temp, humid, press);
});

batchBtn.addEventListener('click', () => {
    const csv = csvInput.value.trim();
    if (!csv) {
        showNotification('Please enter CSV data', 'error');
        return;
    }
    predictBatch(csv);
});

refreshBtn.addEventListener('click', () => {
    loadStats();
    loadAlerts();
    loadReadings();
    showNotification('Data refreshed', 'success');
});

clearBtn.addEventListener('click', () => {
    if (confirm('Clear all data?')) {
        localStorage.clear();
        location.reload();
    }
});

exportBtn.addEventListener('click', () => {
    exportToS3();
});

// ==================== API FUNCTIONS ====================

async function predictSingle(device, temp, humid, press) {
    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                device_id: device,
                temperature: temp,
                humidity: humid,
                pressure: press
            })
        });

        const data = await response.json();

        if (data.success) {
            const { is_anomaly, score } = data.prediction;
            const msg = is_anomaly ?
                `🚨 ANOMALY DETECTED! Score: ${score.toFixed(3)}` :
                `✓ Normal reading. Score: ${score.toFixed(3)}`;

            showNotification(msg, is_anomaly ? 'error' : 'success');

            loadStats();
            loadAlerts();
            loadReadings();

            // Clear inputs
            tempInput.value = '';
            humidInput.value = '';
            pressInput.value = '';
        } else {
            showNotification('Prediction failed: ' + data.error, 'error');
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function predictBatch(csv) {
    try {
        const lines = csv.split('\n').filter(l => l.trim());
        const readings = lines.map(line => {
            const [device_id, temperature, humidity, pressure] = line.split(',');
            return {
                device_id: device_id.trim(),
                temperature: parseFloat(temperature),
                humidity: parseFloat(humidity),
                pressure: parseFloat(pressure)
            };
        });

        const response = await fetch('/api/batch-predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ readings })
        });

        const data = await response.json();

        if (data.success) {
            showNotification(
                `✓ Batch processed: ${data.total} readings, ${data.anomalies} anomalies`,
                'success'
            );

            csvInput.value = '';
            loadStats();
            loadAlerts();
            loadReadings();
        } else {
            showNotification('Batch failed: ' + data.error, 'error');
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        statsElements.totalReadings.textContent = data.total_readings;
        statsElements.anomalies.textContent = data.anomalies_detected;
        statsElements.activeAlerts.textContent = data.active_alerts;
        statsElements.anomalyRate.textContent = data.anomaly_rate;

        // Update chart
        if (anomalyChart) {
            anomalyChart.data.datasets[0].data = [
                data.anomalies_detected,
                data.total_readings - data.anomalies_detected
            ];
            anomalyChart.update();
        }
    } catch (error) {
        console.error('Stats error:', error);
    }
}

async function loadAlerts() {
    try {
        const response = await fetch('/api/alerts?limit=10');
        const data = await response.json();

        if (data.length === 0) {
            alertsList.innerHTML = '<p class="empty-state">No alerts</p>';
            return;
        }

        alertsList.innerHTML = data.reverse().map(alert => `
            <div class="alert-item ${alert.severity === 3 ? 'critical' : ''}">
                <div class="alert-content">
                    <p class="alert-title">🚨 ${alert.title}</p>
                    <p class="alert-message">${alert.message}</p>
                    <span class="alert-time">${new Date(alert.timestamp).toLocaleString()}</span>
                </div>
                ${!alert.is_sent ? `
                    <button class="alert-btn" onclick="acknowledgeAlert(${alert.id})">
                        Acknowledge
                    </button>
                ` : '<span style="font-size: 0.85rem; color: #999;">✓ Sent</span>'}
            </div>
        `).join('');
    } catch (error) {
        console.error('Alerts error:', error);
    }
}

async function loadReadings() {
    try {
        const response = await fetch('/api/readings?limit=20');
        const data = await response.json();

        readingsTable.innerHTML = data.reverse().slice(0, 10).map(r => `
            <tr class="${r.is_anomaly ? 'anomaly-row' : 'normal-row'}">
                <td><strong>${r.device_id}</strong></td>
                <td>${r.temperature.toFixed(1)}°C</td>
                <td>${r.is_anomaly ? '🚨 Anomaly' : '✓ Normal'}</td>
                <td>${r.score.toFixed(3)}</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Readings error:', error);
    }
}

async function acknowledgeAlert(alertId) {
    try {
        const response = await fetch(`/api/alerts/${alertId}/acknowledge`, {
            method: 'POST'
        });

        if (response.ok) {
            showNotification('Alert acknowledged', 'success');
            loadAlerts();
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function exportToS3() {
    try {
        const response = await fetch('/api/export');
        const data = await response.json();

        if (data.success) {
            showNotification(`✓ Exported to S3: ${data.file}`, 'success');
        }
    } catch (error) {
        showNotification('Export failed: ' + error.message, 'error');
    }
}

// ==================== CHART ====================

function initChart() {
    const ctx = document.getElementById('anomalyChart').getContext('2d');
    anomalyChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Anomalies', 'Normal'],
            datasets: [{
                data: [0, 0],
                backgroundColor: ['#ff6b6b', '#51cf66'],
                borderColor: '#fff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

// ==================== NOTIFICATIONS ====================

function showNotification(message, type = 'info') {
    notification.textContent = message;
    notification.className = `notification ${type} show`;

    setTimeout(() => {
        notification.classList.remove('show');
    }, 4000);
}

// ==================== WEBSOCKET ====================

socket.on('connect', () => {
    console.log('✓ WebSocket connected');
    document.getElementById('connectionStatus').textContent = '🟢 Connected';
});

socket.on('disconnect', () => {
    console.log('❌ WebSocket disconnected');
    document.getElementById('connectionStatus').textContent = '🔴 Disconnected';
});

socket.on('anomaly_detected', (data) => {
    console.log('🚨 Anomaly detected:', data);
    loadStats();
    loadAlerts();
    loadReadings();
    showNotification(`🚨 Anomaly on ${data.device_id}!`, 'error');
});

socket.on('alert_acknowledged', () => {
    loadAlerts();
});

socket.on('connection_response', (data) => {
    console.log('Server:', data);
});
