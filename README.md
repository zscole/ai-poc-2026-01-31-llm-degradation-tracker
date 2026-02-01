# LLM Degradation Tracker

Automated monitoring system that detects statistically significant performance degradation in LLMs using daily benchmarks.

## What it does

Tracks LLM performance over time by running daily coding benchmarks and applying statistical significance testing to detect when performance has degraded below acceptable thresholds. Inspired by Margin Lab's Claude Code daily benchmarks, this system provides real-time alerts when AI models experience performance degradation.

## Setup

```bash
pip install -r requirements.txt
```

For real OpenAI API benchmarks:
```bash
export OPENAI_API_KEY="your-key-here"
```

## Usage

### Demo with realistic data
```bash
python3 demo.py                    # Generate demo data showing degradation
python3 demo_visualizer.py         # View web dashboard at localhost:5000
```

### Real benchmarks
```bash
python3 tracker.py                 # Run live benchmarks with OpenAI API
python3 visualizer.py              # View results dashboard
```

### Key Features

- **Statistical significance testing** using Wilson score confidence intervals
- **Degradation detection** with configurable thresholds
- **Real-time monitoring** with daily benchmark execution
- **Web dashboard** showing trends and alerts
- **Multi-timeframe analysis** (daily, weekly trends)

### Output

The system generates:
- Degradation status alerts
- Confidence intervals for performance measurements
- Historical trend analysis
- JSON reports for integration
- Interactive web visualizations

## Source

Based on Margin Lab's approach to tracking Claude Code performance degradation: https://marginlab.ai/trackers/claude-code/