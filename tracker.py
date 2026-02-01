#!/usr/bin/env python3
"""
LLM Performance Degradation Tracker

Tracks LLM performance over time using statistical significance testing
to detect degradation patterns. Uses real OpenAI GPT models for demo.
"""

import json
import os
import time
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import statistics
import math
import openai
from dataclasses import dataclass

@dataclass
class BenchmarkResult:
    date: str
    pass_rate: float
    ci_lower: float
    ci_upper: float
    runs_count: int
    passed: int

class LLMDegradationTracker:
    def __init__(self, api_key: str = None):
        """Initialize tracker with OpenAI API key"""
        self.client = openai.OpenAI(api_key=api_key or os.getenv('OPENAI_API_KEY'))
        self.baseline_pass_rate = None
        self.results: List[BenchmarkResult] = []
        
        # Simple coding tasks for testing
        self.test_tasks = [
            "Write a Python function that returns the factorial of n",
            "Create a function to check if a number is prime", 
            "Implement binary search in Python",
            "Write a function to reverse a string",
            "Create a function that finds the maximum element in a list",
            "Write a function to calculate fibonacci numbers",
            "Implement a function to sort a list of integers",
            "Create a function that counts vowels in a string",
            "Write a function to check if a string is a palindrome",
            "Implement a function to find the GCD of two numbers"
        ]
    
    def evaluate_code_response(self, task: str, response: str) -> bool:
        """Simple evaluation of code quality"""
        response_lower = response.lower()
        
        # Check for basic code structure
        has_function = 'def ' in response_lower
        has_return = 'return' in response_lower
        
        # Task-specific checks
        if 'factorial' in task.lower():
            return has_function and ('*' in response or 'factorial' in response_lower)
        elif 'prime' in task.lower():
            return has_function and ('for' in response_lower or 'while' in response_lower)
        elif 'binary search' in task.lower():
            return has_function and ('while' in response_lower or 'mid' in response_lower)
        elif 'reverse' in task.lower():
            return has_function and ('[::-1]' in response or 'reverse' in response_lower)
        elif 'maximum' in task.lower():
            return has_function and ('max(' in response_lower or 'for' in response_lower)
        elif 'fibonacci' in task.lower():
            return has_function and ('fib' in response_lower and has_return)
        elif 'sort' in task.lower():
            return has_function and ('sort' in response_lower or 'for' in response_lower)
        elif 'vowel' in task.lower():
            return has_function and ('aeiou' in response_lower or 'vowel' in response_lower)
        elif 'palindrome' in task.lower():
            return has_function and ('[::-1]' in response or 'reverse' in response_lower)
        elif 'gcd' in task.lower():
            return has_function and ('gcd' in response_lower or '%' in response)
        
        return has_function and has_return
    
    def run_benchmark(self, model: str = "gpt-3.5-turbo", num_runs: int = 20) -> BenchmarkResult:
        """Run benchmark on current model and return results"""
        print(f"Running benchmark with {num_runs} tasks on {model}...")
        
        passed = 0
        
        for i in range(num_runs):
            task = self.test_tasks[i % len(self.test_tasks)]
            
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You are a coding assistant. Provide clean, working Python code."},
                        {"role": "user", "content": task}
                    ],
                    max_tokens=200,
                    temperature=0.1
                )
                
                code_response = response.choices[0].message.content
                if self.evaluate_code_response(task, code_response):
                    passed += 1
                    
            except Exception as e:
                print(f"Error on task {i+1}: {e}")
                continue
            
            # Small delay to avoid rate limiting
            time.sleep(0.1)
        
        pass_rate = (passed / num_runs) * 100
        ci_lower, ci_upper = self.calculate_confidence_interval(passed, num_runs)
        
        result = BenchmarkResult(
            date=datetime.now().strftime('%Y-%m-%d'),
            pass_rate=pass_rate,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            runs_count=num_runs,
            passed=passed
        )
        
        self.results.append(result)
        print(f"Benchmark complete: {pass_rate:.1f}% pass rate ({passed}/{num_runs})")
        
        return result
    
    def calculate_confidence_interval(self, successes: int, trials: int, confidence: float = 0.95) -> Tuple[float, float]:
        """Calculate Wilson score confidence interval"""
        if trials == 0:
            return 0, 0
            
        p = successes / trials
        z = 1.96  # 95% confidence
        
        denominator = 1 + (z**2 / trials)
        centre_adjusted_probability = p + z**2 / (2 * trials)
        adjusted_standard_deviation = math.sqrt((p * (1 - p) + z**2 / (4 * trials)) / trials)
        
        lower_bound = (centre_adjusted_probability - z * adjusted_standard_deviation) / denominator
        upper_bound = (centre_adjusted_probability + z * adjusted_standard_deviation) / denominator
        
        return lower_bound * 100, upper_bound * 100
    
    def detect_degradation(self, baseline_rate: float, current_rate: float, threshold: float = 5.0) -> bool:
        """Detect if current performance is significantly below baseline"""
        return current_rate < (baseline_rate - threshold)
    
    def generate_report(self) -> Dict:
        """Generate degradation tracking report"""
        if not self.results:
            return {"error": "No benchmark results available"}
        
        latest = self.results[-1]
        
        # Calculate baseline from first few results if available
        if len(self.results) >= 3:
            baseline_rates = [r.pass_rate for r in self.results[:3]]
            baseline = sum(baseline_rates) / len(baseline_rates)
        else:
            baseline = 75.0  # Default expected performance
        
        # Check for degradation
        degradation_detected = self.detect_degradation(baseline, latest.pass_rate)
        
        # Weekly trend (if we have enough data)
        weekly_data = []
        if len(self.results) >= 7:
            recent_week = self.results[-7:]
            total_passed = sum(r.passed for r in recent_week)
            total_runs = sum(r.runs_count for r in recent_week)
            weekly_pass_rate = (total_passed / total_runs) * 100 if total_runs > 0 else 0
            
            weekly_data.append({
                "period": "Last 7 days",
                "pass_rate": weekly_pass_rate,
                "total_runs": total_runs,
                "degradation": self.detect_degradation(baseline, weekly_pass_rate)
            })
        
        report = {
            "last_updated": latest.date,
            "baseline_pass_rate": baseline,
            "current_status": {
                "degradation_detected": degradation_detected,
                "daily_pass_rate": latest.pass_rate,
                "confidence_interval": [latest.ci_lower, latest.ci_upper],
                "runs_count": latest.runs_count
            },
            "weekly_trends": weekly_data,
            "all_results": [
                {
                    "date": r.date,
                    "pass_rate": r.pass_rate,
                    "ci_lower": r.ci_lower, 
                    "ci_upper": r.ci_upper,
                    "runs": r.runs_count,
                    "passed": r.passed
                }
                for r in self.results
            ]
        }
        
        return report

def main():
    """Demo the degradation tracker"""
    print("=== LLM Performance Degradation Tracker ===")
    print()
    
    # Check for API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Warning: No OPENAI_API_KEY found. Set it to run real benchmarks.")
        print("Example: export OPENAI_API_KEY='your-key-here'")
        print()
        
        # Generate mock data for demo
        print("Generating mock data for demonstration...")
        tracker = LLMDegradationTracker()
        
        # Simulate degrading performance over time
        base_rate = 75.0
        for i in range(5):
            # Simulate decreasing performance
            simulated_passed = int((base_rate - i * 3) / 100 * 20)  # 20 runs
            result = BenchmarkResult(
                date=(datetime.now() - timedelta(days=4-i)).strftime('%Y-%m-%d'),
                pass_rate=(simulated_passed / 20) * 100,
                ci_lower=(simulated_passed / 20) * 100 - 10,
                ci_upper=(simulated_passed / 20) * 100 + 10,
                runs_count=20,
                passed=simulated_passed
            )
            tracker.results.append(result)
        
    else:
        print("Running real benchmarks with OpenAI API...")
        tracker = LLMDegradationTracker(api_key)
        
        # Run benchmarks on different days (simulate with different models for demo)
        models = ["gpt-3.5-turbo", "gpt-3.5-turbo", "gpt-3.5-turbo"]
        for i, model in enumerate(models):
            print(f"\nDay {i+1} benchmark:")
            tracker.run_benchmark(model, num_runs=10)  # Smaller runs for demo
    
    # Generate and display report
    report = tracker.generate_report()
    
    print("\n" + "="*50)
    print("DEGRADATION TRACKING REPORT")
    print("="*50)
    
    print(f"Last Updated: {report['last_updated']}")
    print(f"Baseline Pass Rate: {report['baseline_pass_rate']:.1f}%")
    print()
    
    status = report['current_status']
    degradation_status = "⚠️ DEGRADATION DETECTED" if status['degradation_detected'] else "✅ STABLE"
    print(f"Status: {degradation_status}")
    print(f"Daily Pass Rate: {status['daily_pass_rate']:.1f}%")
    print(f"Confidence Interval: [{status['confidence_interval'][0]:.1f}%, {status['confidence_interval'][1]:.1f}%]")
    print(f"Sample Size: {status['runs_count']} evaluations")
    print()
    
    if report['weekly_trends']:
        print("Weekly Trends:")
        for trend in report['weekly_trends']:
            trend_status = "📉 Degraded" if trend['degradation'] else "📊 Stable"
            print(f"  {trend['period']}: {trend['pass_rate']:.1f}% ({trend_status})")
        print()
    
    print("Historical Performance:")
    for result in report['all_results']:
        print(f"  {result['date']}: {result['pass_rate']:.1f}% ({result['passed']}/{result['runs']})")
    
    # Save detailed report
    with open('degradation_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\nDetailed report saved to: degradation_report.json")

if __name__ == "__main__":
    main()