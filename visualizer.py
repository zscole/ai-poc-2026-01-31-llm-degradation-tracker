#!/usr/bin/env python3
"""
Simple web visualization for LLM degradation tracking
"""

import json
from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>LLM Degradation Tracker</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a1a; color: white; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 40px; }
        .status { padding: 20px; border-radius: 8px; margin-bottom: 30px; }
        .stable { background: #1a5c1a; border-left: 4px solid #4caf50; }
        .degraded { background: #5c1a1a; border-left: 4px solid #f44336; }
        .chart-container { background: #2a2a2a; padding: 20px; border-radius: 8px; margin-bottom: 30px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .metric { background: #2a2a2a; padding: 20px; border-radius: 8px; text-align: center; }
        .metric-value { font-size: 2em; font-weight: bold; }
        .metric-label { color: #aaa; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>LLM Performance Degradation Tracker</h1>
            <p>Real-time monitoring of model performance with statistical significance testing</p>
        </div>

        <div class="status {{ 'degraded' if data.current_status.degradation_detected else 'stable' }}">
            <h3>Current Status: {{ '⚠️ Degradation Detected' if data.current_status.degradation_detected else '✅ Performance Stable' }}</h3>
            <p>Last updated: {{ data.last_updated }}</p>
        </div>

        <div class="metrics">
            <div class="metric">
                <div class="metric-value">{{ "%.1f"|format(data.baseline_pass_rate) }}%</div>
                <div class="metric-label">Baseline Pass Rate</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "%.1f"|format(data.current_status.daily_pass_rate) }}%</div>
                <div class="metric-label">Current Daily Rate</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ data.current_status.runs_count }}</div>
                <div class="metric-label">Daily Evaluations</div>
            </div>
        </div>

        <div class="chart-container">
            <h3>Performance Trend</h3>
            <canvas id="trendChart" width="400" height="200"></canvas>
        </div>

        <div class="chart-container">
            <h3>Historical Data</h3>
            <table style="width: 100%; border-collapse: collapse;">
                <tr style="border-bottom: 1px solid #444;">
                    <th style="text-align: left; padding: 10px;">Date</th>
                    <th style="text-align: right; padding: 10px;">Pass Rate</th>
                    <th style="text-align: right; padding: 10px;">Confidence Interval</th>
                    <th style="text-align: right; padding: 10px;">Evaluations</th>
                </tr>
                {% for result in data.all_results %}
                <tr style="border-bottom: 1px solid #333;">
                    <td style="padding: 10px;">{{ result.date }}</td>
                    <td style="text-align: right; padding: 10px;">{{ "%.1f"|format(result.pass_rate) }}%</td>
                    <td style="text-align: right; padding: 10px;">[{{ "%.1f"|format(result.ci_lower) }}%, {{ "%.1f"|format(result.ci_upper) }}%]</td>
                    <td style="text-align: right; padding: 10px;">{{ result.passed }}/{{ result.runs }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
    </div>

    <script>
        const ctx = document.getElementById('trendChart').getContext('2d');
        const data = {{ data|tojson }};
        
        const chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.all_results.map(r => r.date),
                datasets: [{
                    label: 'Pass Rate',
                    data: data.all_results.map(r => r.pass_rate),
                    borderColor: '#ff6b35',
                    backgroundColor: 'rgba(255, 107, 53, 0.1)',
                    tension: 0.4,
                    fill: true
                }, {
                    label: 'Baseline',
                    data: data.all_results.map(() => data.baseline_pass_rate),
                    borderColor: '#aaa',
                    backgroundColor: 'transparent',
                    borderDash: [5, 5],
                    pointRadius: 0
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        labels: { color: 'white' }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        min: Math.min(...data.all_results.map(r => r.pass_rate)) - 5,
                        max: Math.max(...data.all_results.map(r => r.pass_rate)) + 5,
                        grid: { color: '#444' },
                        ticks: { 
                            color: 'white',
                            callback: function(value) { return value + '%'; }
                        }
                    },
                    x: {
                        grid: { color: '#444' },
                        ticks: { color: 'white' }
                    }
                }
            }
        });
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    try:
        with open('degradation_report.json', 'r') as f:
            data = json.load(f)
        return render_template_string(HTML_TEMPLATE, data=data)
    except FileNotFoundError:
        return "<h1>No data available</h1><p>Run tracker.py first to generate data.</p>"

if __name__ == '__main__':
    print("Starting LLM Degradation Tracker Dashboard...")
    print("Visit: http://localhost:5000")
    app.run(debug=True, port=5000, host='0.0.0.0')