#!/usr/bin/env python3
"""
Demo script to show degradation detection with realistic data
"""

import json
from datetime import datetime, timedelta
from tracker import LLMDegradationTracker, BenchmarkResult

def create_demo_data():
    """Create realistic demo data showing degradation"""
    tracker = LLMDegradationTracker()
    
    # Simulate 10 days of data with gradual degradation
    base_date = datetime(2026, 1, 22)
    
    # Week 1: Good performance (baseline)
    performance_data = [
        (75, 20), (78, 20), (76, 20), (77, 20), (79, 20),  # Days 1-5
        (74, 20), (75, 20),                                  # Days 6-7
        # Week 2: Gradual degradation 
        (72, 20), (70, 20), (68, 20)                        # Days 8-10
    ]
    
    for i, (pass_percent, runs) in enumerate(performance_data):
        passed = int(pass_percent / 100 * runs)
        actual_rate = (passed / runs) * 100
        
        # Calculate confidence interval
        ci_lower, ci_upper = tracker.calculate_confidence_interval(passed, runs)
        
        result = BenchmarkResult(
            date=(base_date + timedelta(days=i)).strftime('%Y-%m-%d'),
            pass_rate=actual_rate,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            runs_count=runs,
            passed=passed
        )
        tracker.results.append(result)
    
    return tracker

def main():
    print("=== LLM Degradation Tracker Demo ===")
    print("Generating realistic performance data with degradation...")
    print()
    
    tracker = create_demo_data()
    report = tracker.generate_report()
    
    print("DEGRADATION TRACKING REPORT")
    print("="*50)
    
    print(f"Baseline Pass Rate: {report['baseline_pass_rate']:.1f}%")
    
    status = report['current_status']
    degradation_status = "⚠️ DEGRADATION DETECTED" if status['degradation_detected'] else "✅ STABLE"
    print(f"Status: {degradation_status}")
    print(f"Current Daily Pass Rate: {status['daily_pass_rate']:.1f}%")
    print()
    
    print("Daily Performance Trend:")
    for result in report['all_results']:
        # Show degradation indicator
        baseline = report['baseline_pass_rate']
        current = result['pass_rate']
        indicator = "📉" if current < (baseline - 5) else "📊"
        
        print(f"  {result['date']}: {result['pass_rate']:.1f}% {indicator} ({result['passed']}/{result['runs']})")
    
    # Analyze the trend
    print("\nTrend Analysis:")
    rates = [r['pass_rate'] for r in report['all_results']]
    if len(rates) >= 3:
        early_avg = sum(rates[:3]) / 3
        late_avg = sum(rates[-3:]) / 3
        change = late_avg - early_avg
        
        print(f"  Early period average: {early_avg:.1f}%")
        print(f"  Recent period average: {late_avg:.1f}%")
        print(f"  Performance change: {change:+.1f}%")
        
        if change < -3:
            print("  🔥 Significant degradation detected!")
        elif change < -1:
            print("  ⚠️ Minor degradation observed")
        else:
            print("  ✅ Performance stable")
    
    # Save demo data
    with open('demo_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\nDemo data saved to: demo_report.json")
    print("Run 'python3 demo_visualizer.py' to see the web dashboard")

if __name__ == "__main__":
    main()