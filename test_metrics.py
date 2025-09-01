#!/usr/bin/env python3
"""
Test script to verify metrics collection is working.
"""

from metrics_collector import StockResearchMetrics
import time

def test_metrics():
    """Test the metrics collector functionality."""
    print("🧪 Testing StockResearchMetrics...")
    
    # Create metrics instance
    metrics = StockResearchMetrics()
    
    # Test request tracking
    print("📊 Testing request tracking...")
    start_time = metrics.record_request_start()
    time.sleep(0.1)  # Simulate some work
    duration = metrics.calculate_duration(start_time)
    metrics.record_request_success(duration=duration)
    
    # Test business metrics
    print("💰 Testing business metrics...")
    metrics.record_business_metrics(
        budget=10000.0,
        ticker_count=5,
        use_news=True,
        picks=[{"ticker": "AAPL"}, {"ticker": "GOOGL"}],
        allocation_rate=85.5
    )
    
    # Test error tracking
    print("❌ Testing error tracking...")
    start_time = metrics.record_request_start()
    time.sleep(0.05)
    duration = metrics.calculate_duration(start_time)
    metrics.record_request_error(error_type="test_error", duration=duration)
    
    # Generate metrics
    print("📈 Generating metrics...")
    metrics_output = metrics.get_metrics()
    
    print("\n" + "="*50)
    print("📋 METRICS OUTPUT:")
    print("="*50)
    print(metrics_output)
    
    # Check for our custom metrics
    custom_metrics = [
        "stock_research_requests_total",
        "stock_research_total_budget_processed_dollars",
        "stock_research_total_tickers_processed",
        "stock_research_successful_allocations",
        "stock_research_average_allocation_rate"
    ]
    
    print("\n" + "="*50)
    print("🔍 CHECKING FOR CUSTOM METRICS:")
    print("="*50)
    
    # Convert bytes to string for comparison
    metrics_str = metrics_output.decode('utf-8') if isinstance(metrics_output, bytes) else str(metrics_output)
    
    for metric in custom_metrics:
        if metric in metrics_str:
            print(f"✅ {metric} - FOUND")
        else:
            print(f"❌ {metric} - MISSING")
    
    print("\n" + "="*50)
    print("🎯 TEST COMPLETE!")
    print("="*50)

if __name__ == "__main__":
    test_metrics() 