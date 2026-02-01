#!/usr/bin/env python3
"""
Demo web visualizer for LLM degradation tracking
"""

import json
from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>LLM Degradation Tracker - Demo</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #1a1a1a; color: white; }
        .container { max-width: 1200px; margin: 0 auto; padding: 40px 20px; }
        .header { text-align: center; margin-bottom: 40px; }
        .header h1 { color: #fb923c; margin: 0; font-size: 2.5em; }
        .header p { color: #aaa; margin: 10px 0 0 0; }
        
        .status { padding: 25px; border-radius: 12px; margin-bottom: 30px; }
        .stable { background: linear-gradient(135deg, #1a5c1a, #2a7a2a); border-left: 4px solid #4caf50; }
        .degraded { background: linear-gradient(135deg, #5c1a1a, #7a2a2a); border-left: 4px solid #f44336; }
        .status h3 { margin: 0 0 10px 0; font-size: 1.4em; }
        
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .metric { background: #2a2a2a; padding: 25px; border-radius: 12px; text-align: center; }
        .metric-value { font-size: 2.5em; font-weight: bold; color: #fb923c; }
        .metric-label { color: #aaa; font-size: 0.9em; margin-top: 10px; }
        
        .chart-container { background: #2a2a2a; padding: 25px; border-radius: 12px; margin-bottom: 30px; }
        .chart-container h3 { margin: 0 0 20px 0; color: #fb923c; }
        
        table { width: 100%; border-collapse: collapse; }
        th { text-align: left; padding: 15px; border-bottom: 2px solid #444; color: #fb923c; }
        td { padding: 12px 15px; border-bottom: 1px solid #333; }
        tr:hover { background: #333; }
        
        .trend-indicator { font-size: 1.2em; }
        
        .footer { text-align: center; margin-top: 40px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>LLM Degradation Tracker</h1>
            <p>Statistical monitoring of model performance degradation</p>
        </div>

        <div class="status {{ 'degraded' if data.current_status.degradation_detected else 'stable' }}">
            <h3>{{ '⚠️ Performance Degradation Detected' if data.current_status.degradation_detected else '✅ Model Performance Stable' }}</h3>
            <p>Last evaluation: {{ data.last_updated }} • Monitoring {{ data.all_results|length }} evaluation periods</p>
        </div>

        <div class="metrics">
            <div class="metric">
                <div class="metric-value">{{ "%.1f"|format(data.baseline_pass_rate) }}%</div>
                <div class="metric-label">Baseline Performance</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "%.1f"|format(data.current_status.daily_pass_rate) }}%</div>
                <div class="metric-label">Current Performance</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "%.1f"|format(data.baseline_pass_rate - data.current_status.daily_pass_rate) }}%</div>
                <div class="metric-label">Performance Change</div>
            </div>
        </div>

        <div class="chart-container">
            <h3>Performance Trend Over Time</h3>
            <canvas id="trendChart" height="100"></canvas>
        </div>

        <div class="chart-container">
            <h3>Detailed Evaluation History</h3>
            <table>
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Pass Rate</th>
                        <th>95% Confidence Interval</th>
                        <th>Evaluations</th>
                        <th>Trend</th>
                    </tr>
                </thead>
                <tbody>
                {% for result in data.all_results %}
                <tr>
                    <td>{{ result.date }}</td>
                    <td><strong>{{ "%.1f"|format(result.pass_rate) }}%</strong></td>
                    <td>[{{ "%.1f"|format(result.ci_lower) }}% - {{ "%.1f"|format(result.ci_upper) }}%]</td>
                    <td>{{ result.passed }}/{{ result.runs }}</td>
                    <td class="trend-indicator">
                        {% if result.pass_rate < data.baseline_pass_rate - 5 %}📉
                        {% elif result.pass_rate < data.baseline_pass_rate - 1 %}⚠️
                        {% else %}📊{% endif %}
                    </td>
                </tr>
                {% endfor %}
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>Powered by statistical significance testing • Inspired by Margin Lab's Claude Code tracker</p>
        </div>
    </div>

    <script>
        const ctx = document.getElementById('trendChart').getContext('2d');
        const data = {{ data|tojson }};
        
        // Calculate threshold line (baseline - 5%)
        const threshold = data.baseline_pass_rate - 5;
        
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.all_results.map(r => r.date),
                datasets: [{
                    label: 'Pass Rate',
                    data: data.all_results.map(r => r.pass_rate),
                    borderColor: '#fb923c',
                    backgroundColor: 'rgba(251, 146, 60, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#fb923c',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 5
                }, {
                    label: 'Baseline',
                    data: data.all_results.map(() => data.baseline_pass_rate),
                    borderColor: '#aaa',
                    backgroundColor: 'transparent',
                    borderDash: [5, 5],
                    pointRadius: 0,
                    fill: false
                }, {
                    label: 'Degradation Threshold',
                    data: data.all_results.map(() => threshold),
                    borderColor: '#f44336',
                    backgroundColor: 'transparent',
                    borderDash: [10, 5],
                    pointRadius: 0,
                    fill: false
                }]
            },
            options: {
                responsive: true,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                plugins: {
                    legend: {
                        labels: { 
                            color: 'white',
                            font: { size: 12 }
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(0,0,0,0.8)',
                        titleColor: '#fb923c',
                        callbacks: {
                            label: function(context) {
                                if (context.datasetIndex === 0) {
                                    const result = data.all_results[context.dataIndex];
                                    return `Pass Rate: ${result.pass_rate.toFixed(1)}% (${result.passed}/${result.runs})`;
                                }
                                return context.dataset.label + ': ' + context.parsed.y.toFixed(1) + '%';
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        min: Math.min(threshold - 5, Math.min(...data.all_results.map(r => r.pass_rate)) - 2),
                        max: Math.max(...data.all_results.map(r => r.pass_rate)) + 2,
                        grid: { color: '#444' },
                        ticks: { 
                            color: 'white',
                            callback: function(value) { return value + '%'; }
                        },
                        title: {
                            display: true,
                            text: 'Pass Rate (%)',
                            color: 'white'
                        }
                    },
                    x: {
                        grid: { color: '#444' },
                        ticks: { color: 'white' },
                        title: {
                            display: true,
                            text: 'Date',
                            color: 'white'
                        }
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
        with open('demo_report.json', 'r') as f:
            data = json.load(f)
        return render_template_string(HTML_TEMPLATE, data=data)
    except FileNotFoundError:
        return """
        <div style="text-align: center; margin-top: 100px; color: white; background: #1a1a1a; min-height: 100vh; font-family: Arial, sans-serif;">
            <h1>No Demo Data Available</h1>
            <p>Run <code>python3 demo.py</code> first to generate demonstration data.</p>
        </div>
        """

if __name__ == '__main__':
    print("Starting LLM Degradation Tracker Demo Dashboard...")
    print("📊 Visit: http://localhost:5000")
    print("🔍 Showing realistic degradation patterns")
    app.run(debug=False, port=5000, host='0.0.0.0')