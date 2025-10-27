#!/usr/bin/env python3
"""
Enhanced Demo script to test tobacco pricing analysis with advanced predictions.
"""

import os
import sys
from dotenv import load_dotenv

# Import our modules
from data_processor import TobaccoPricingDataProcessor
from crew_system import create_tobacco_crew
import json

# Load environment variables
load_dotenv('config.env')


def test_data_processor():
    """Test the data processor functionality."""
    print("🔍 Testing Data Processor...")
    
    try:
        processor = TobaccoPricingDataProcessor("Formatted_Crop_Data.csv")
        
        # Test data summary
        summary = processor.get_data_summary()
        print(f"  ✅ Data loaded: {summary.get('total_records', 0)} records")
        print(f"  📊 Tobacco types: {len(summary.get('tobacco_types', []))}")
        print(f"  📍 Locations: {len(summary.get('locations', []))}")
        print(f"  📅 Years: {summary.get('years', [])}")
        
        # Test specific query
        if summary.get('total_records', 0) > 0:
            buner_2024 = processor.get_pricing_for_location_year("Buner", 2024)
            if "error" not in buner_2024:
                print("  ✅ Location-year query successful")
            else:
                print(f"  ⚠️ Query result: {buner_2024['error']}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Data processor error: {e}")
        return False


def test_crew_system():
    """Test the CrewAI system functionality."""
    print("🤖 Testing CrewAI System...")
    
    try:
        if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
            print("  ⚠️ OpenAI API key not configured - skipping CrewAI test")
            return False
        
        crew = create_tobacco_crew("Formatted_Crop_Data.csv")
        print("  ✅ Crew initialized successfully")
        
        # Test simple query (without actually calling OpenAI)
        # Just check that the structure is correct
        if hasattr(crew, 'processor') and hasattr(crew, 'analyze_query'):
            print("  ✅ Crew structure is correct")
            return True
        else:
            print("  ❌ Crew structure is incorrect")
            return False
            
    except Exception as e:
        print(f"  ❌ CrewAI system error: {e}")
        return False


def test_sample_queries():
    """Test sample queries with the data processor."""
    print("💭 Testing Sample Queries...")
    
    try:
        processor = TobaccoPricingDataProcessor("Formatted_Crop_Data.csv")
        
        # Test different types of queries
        queries = [
            ("Pricing for Buner 2024", lambda: processor.get_pricing_for_location_year("Buner", 2024)),
            ("PTB vs Production comparison", lambda: processor.compare_ptb_vs_production("Buner", 2024)),
            ("Price prediction for Mansehra", lambda: processor.predict_market_price("Mansehra")),
            ("Pricing anomaly detection", lambda: processor.detect_pricing_anomalies(50.0))
        ]
        
        successful_queries = 0
        for query_name, query_func in queries:
            try:
                result = query_func()
                if "error" not in result:
                    print(f"  ✅ {query_name}: Success")
                    successful_queries += 1
                else:
                    print(f"  ⚠️ {query_name}: {result['error']}")
            except Exception as e:
                print(f"  ❌ {query_name}: {e}")
        
        print(f"  📊 Successful queries: {successful_queries}/{len(queries)}")
        return successful_queries > 0
        
    except Exception as e:
        print(f"  ❌ Sample queries error: {e}")
        return False


def check_environment():
    """Check the environment setup."""
    print("🔧 Checking Environment...")
    
    checks = []
    
    # Check Python version
    if sys.version_info >= (3, 8):
        print("  ✅ Python version: OK")
        checks.append(True)
    else:
        print("  ❌ Python version: Too old (need 3.8+)")
        checks.append(False)
    
    # Check CSV file
    if os.path.exists("Formatted_Crop_Data.csv"):
        print("  ✅ CSV file: Found")
        checks.append(True)
    else:
        print("  ❌ CSV file: Not found")
        checks.append(False)
    
    # Check config file
    if os.path.exists("config.env"):
        print("  ✅ Config file: Found")
        checks.append(True)
    else:
        print("  ⚠️ Config file: Not found (will use environment variables)")
        checks.append(True)  # This is optional
    
    # Check OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key != "your_openai_api_key_here":
        print("  ✅ OpenAI API key: Configured")
        checks.append(True)
    else:
        print("  ⚠️ OpenAI API key: Not configured")
        checks.append(False)
    
    return all(checks)


def run_interactive_demo():
    """Run an interactive demo with the data processor."""
    print("\n🎮 Interactive Demo Mode")
    print("Enter queries about tobacco pricing data (or 'quit' to exit):")
    
    try:
        processor = TobaccoPricingDataProcessor("Formatted_Crop_Data.csv")
        
        sample_queries = [
            "What was the pricing for Buner in 2024?",
            "Compare PTB and production for Punjab in 2023",
            "Predict prices for Mansehra",
            "Find pricing anomalies"
        ]
        
        print("\nSample queries you can try:")
        for i, query in enumerate(sample_queries, 1):
            print(f"  {i}. {query}")
        
        while True:
            try:
                user_input = input("\n> ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                
                if user_input.isdigit() and 1 <= int(user_input) <= len(sample_queries):
                    query = sample_queries[int(user_input) - 1]
                    print(f"\nExecuting: {query}")
                    
                    # Process based on query type
                    if "buner" in query.lower() and "2024" in query:
                        result = processor.get_pricing_for_location_year("Buner", 2024)
                    elif "compare" in query.lower() and "punjab" in query.lower():
                        result = processor.compare_ptb_vs_production("Punjab", 2023)
                    elif "predict" in query.lower() and "mansehra" in query.lower():
                        result = processor.predict_market_price("Mansehra")
                    elif "anomal" in query.lower():
                        result = processor.detect_pricing_anomalies()
                    else:
                        result = {"error": "Query type not recognized in demo mode"}
                    
                    if "error" in result:
                        print(f"❌ {result['error']}")
                    else:
                        print("✅ Query successful! (Results would be displayed in full app)")
                        
                else:
                    print("ℹ️ In demo mode, please enter a number 1-4 or 'quit'")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\nDemo completed!")
        
    except Exception as e:
        print(f"❌ Demo error: {e}")


def test_enhanced_predictions():
    """Test the enhanced prediction capabilities."""
    print("=== Enhanced Tobacco Pricing Prediction Demo ===\n")
    
    # Initialize the processor
    processor = TobaccoPricingDataProcessor("Formatted_Crop_Data.csv")
    
    # Test 1: Current year prediction (where market price might be nan)
    print("1. Testing current year prediction (2025 data):")
    result1 = processor.predict_market_price_with_current_data("KP", 2025, "FC")
    if "error" not in result1:
        for pred in result1["predictions"]:
            print(f"   {pred['type']} in KP 2025: {pred['predicted_price']} PKR/kg")
            print(f"   Method: {pred['method']}")
            print(f"   Confidence: {pred['confidence']}")
    else:
        print(f"   Error: {result1['error']}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 2: Future year prediction (2026)
    print("2. Testing future year prediction (2026):")
    result2 = processor.predict_future_market_price("KP", "FC", 2026)
    if "error" not in result2:
        pred = result2["prediction"]
        print(f"   {pred['tobacco_type']} in {pred['location']} {pred['target_year']}: {pred['predicted_price']} PKR/kg")
        print(f"   Confidence: {pred['confidence']}")
        print(f"   Confidence Interval: {pred['confidence_interval']['lower']} - {pred['confidence_interval']['upper']} PKR/kg")
        print(f"   Historical Data Points: {pred['historical_data_points']}")
        print(f"   Model Performance:")
        print(f"     - Linear R²: {pred['methods_used']['linear_regression']['r_squared']}")
        print(f"     - Polynomial R²: {pred['methods_used']['polynomial_regression']['r_squared']}")
        print(f"   Market Volatility: {pred['volatility']}")
    else:
        print(f"   Error: {result2['error']}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 3: Future year prediction (2027)
    print("3. Testing further future prediction (2027):")
    result3 = processor.predict_future_market_price("Buner", "FC", 2027)
    if "error" not in result3:
        pred = result3["prediction"]
        print(f"   {pred['tobacco_type']} in {pred['location']} {pred['target_year']}: {pred['predicted_price']} PKR/kg")
        print(f"   Confidence: {pred['confidence']}")
        print(f"   Prediction Methods:")
        for method, data in pred['methods_used'].items():
            print(f"     - {method.replace('_', ' ').title()}: {data['prediction']} PKR/kg (Weight: {data['weight']})")
    else:
        print(f"   Error: {result3['error']}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 4: Compare different tobacco types predictions
    print("4. Testing predictions for different tobacco types in KP 2026:")
    tobacco_types = ["FC", "DAC", "WP", "Burley", "SCV"]
    
    for tobacco_type in tobacco_types:
        result = processor.predict_future_market_price("KP", tobacco_type, 2026)
        if "error" not in result:
            pred = result["prediction"]
            print(f"   {tobacco_type}: {pred['predicted_price']} PKR/kg (Confidence: {pred['confidence']})")
        else:
            print(f"   {tobacco_type}: {result['error']}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 5: Show actual vs predicted for 2025 (where we have actual data)
    print("5. Comparing actual vs predicted for 2025:")
    
    # Get actual data
    actual_data = processor.get_pricing_for_location_year("KP", 2025)
    if "error" not in actual_data:
        for result in actual_data["results"]:
            if result["type"].strip() == "FC":
                actual_price = result["market_price"]
                print(f"   Actual FC price in KP 2025: {actual_price} PKR/kg")
                
                # Get prediction
                pred_data = processor.predict_market_price_with_current_data("KP", 2025, "FC")
                if "error" not in pred_data:
                    for pred in pred_data["predictions"]:
                        if pred["type"] == "FC":
                            predicted_price = pred["predicted_price"]
                            print(f"   Predicted FC price in KP 2025: {predicted_price} PKR/kg")
                            if actual_price and predicted_price:
                                error_percent = abs(actual_price - predicted_price) / actual_price * 100
                                print(f"   Prediction Error: {error_percent:.1f}%")
                break


def main():
    """Main demo function."""
    print("🚀 Tobacco Pricing Analysis Chatbot - Demo")
    print("=" * 50)
    
    # Run tests
    tests = [
        ("Environment Check", check_environment),
        ("Data Processor", test_data_processor),
        ("Sample Queries", test_sample_queries),
        ("CrewAI System", test_crew_system),
        ("Enhanced Predictions", test_enhanced_predictions),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed >= 2:
        print("\n🎉 System appears to be working!")
        print("You can now run the full application with: streamlit run main_app.py")
        
        # Offer interactive demo
        if input("\nWould you like to try the interactive demo? (y/n): ").lower().startswith('y'):
            run_interactive_demo()
    else:
        print("\n⚠️ System needs attention. Please check the failed tests above.")
    
    return passed >= 2


if __name__ == "__main__":
    try:
        success = main()
        print(f"\n{'✅ Demo completed successfully!' if success else '❌ Demo completed with issues.'}")
    except KeyboardInterrupt:
        print("\n❌ Demo cancelled by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        sys.exit(1) 