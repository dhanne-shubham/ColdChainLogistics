const API_URL = 'https://qvi6w16iad.execute-api.us-east-1.amazonaws.com/Prod/api/dashboard/data'; // AWS Live Backend

async function fetchDashboardData() {
    try {
        const response = await fetch(API_URL);
        if (!response.ok) throw new Error('Network response was not ok');
        const data = await response.json();
        updateTelemetry(data.telemetry);
        updateAlerts(data.alerts);
    } catch (error) {
        console.error('Error fetching dashboard data:', error);
    }
}

function updateTelemetry(telemetry) {
    const grid = document.getElementById('telemetry-grid');
    grid.innerHTML = '';

    if (!telemetry || telemetry.length === 0) {
        grid.innerHTML = '<p style="color: #94a3b8">Waiting for sensor data...</p>';
        return;
    }

    telemetry.forEach(item => {
        const card = document.createElement('div');
        card.className = 'card';
        
        // Target is 2 to 8 Celsius
        let targetTempBadge = item.temperature > 8.0 || item.temperature < 2.0 
            ? 'color: #ef4444' : 'color: #38bdf8';

        let dateStr = new Date(item.timestamp * 1000).toLocaleTimeString();

        card.innerHTML = `
            <div class="card-header">
                <span class="truck-id">${item.truck_id}</span>
                <span class="status-badge" style="${item.temperature > 8.0 || item.temperature < 2.0 ? 'background: rgba(239, 68, 68, 0.1); color: #ef4444' : ''}">Active</span>
            </div>
            
            <div class="metric">
                <span class="metric-label">Avg Temperature</span>
                <span class="metric-value" style="${targetTempBadge}">${item.temperature.toFixed(2)} °C</span>
            </div>
            <div class="metric">
                <span class="metric-label">Avg Humidity</span>
                <span class="metric-value">${item.humidity.toFixed(2)} %</span>
            </div>
            <div class="metric">
                <span class="metric-label">Location (Lat/Lng)</span>
                <span class="metric-value" style="font-size: 1rem;">${item.lat.toFixed(4)}, ${item.lng.toFixed(4)}</span>
            </div>
            <div class="metric" style="margin-top: 1.5rem; margin-bottom: 0;">
                <span class="metric-label">Last Updated</span>
                <span class="metric-value" style="font-size: 0.875rem;">${dateStr}</span>
            </div>
        `;
        grid.appendChild(card);
    });
}

function updateAlerts(alerts) {
    const container = document.getElementById('alerts-container');
    container.innerHTML = '';

    if (!alerts || alerts.length === 0) {
        container.innerHTML = '<p style="color: #94a3b8">No recent alerts.</p>';
        return;
    }

    alerts.forEach(alert => {
        const el = document.createElement('div');
        el.className = 'alert-item';
        
        let dateStr = new Date(alert.timestamp * 1000).toLocaleTimeString();

        el.innerHTML = `
            <div>
                <div class="alert-reason">${alert.reason}</div>
            </div>
            <div class="alert-meta">
                ${alert.truck_id} &bull; ${dateStr}
            </div>
        `;
        container.appendChild(el);
    });
}

// Fetch data initially and every 3 seconds
fetchDashboardData();
setInterval(fetchDashboardData, 3000);
