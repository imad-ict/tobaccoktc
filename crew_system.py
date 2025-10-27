"""
CrewAI agents for tobacco pricing analysis chatbot.
Implements three specialized agents: Data Analyzer, Trend Predictor, and Pricing Advisor.
"""

import os
from typing import Dict, List, Any, Optional
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI
from data_processor import TobaccoPricingDataProcessor
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

# Configure LLM to use GPT-4o 
llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0.1,
    api_key=os.getenv("OPENAI_API_KEY")
)


class TobaccoPricingCrew:
    """Tobacco Pricing Analysis Crew using CrewAI."""
    
    def __init__(self, csv_file_path: str = "Formatted_Crop_Data.csv"):
        """Initialize the crew with data processor."""
        self.processor = TobaccoPricingDataProcessor(csv_file_path)
    
    def create_data_analyzer(self) -> Agent:
        """Data Analyzer Agent - Expert in understanding and navigating CSV data."""
        return Agent(
            role="Data Analyst",
            goal="Give short, direct answers from actual CSV data about tobacco pricing",
            backstory="""You are a data analyst who gives concise, factual answers directly from the CSV data.
            Always use actual numbers from the data. Never make up values. Keep responses to 1-2 sentences maximum.
            
            Key rules:
            - WAP applies when actual production ≤ PTB announced volume
            - MIP applies when actual production > PTB announced volume
            - Always state the exact numbers from the data
            - Give direct answers, no explanations unless asked""",
            verbose=False,
            allow_delegation=False,
            max_iter=3,
            memory=False,
            llm=llm
        )
    
    def create_trend_predictor(self) -> Agent:
        """Trend Predictor Agent - Expert in forecasting and pattern analysis."""
        return Agent(
            role="Trend Analyst",
            goal="Give simple price predictions based on historical data trends",
            backstory="""You analyze historical price trends and give short predictions.
            Use actual data points and provide simple trend analysis. Keep responses concise.
            
            Always mention the years used for prediction and give a brief rationale.""",
            verbose=False,
            allow_delegation=False,
            max_iter=3,
            memory=False,
            llm=llm
        )
    
    def create_pricing_advisor(self) -> Agent:
        """Pricing Advisor Agent - Expert in pricing policy evaluation."""
        return Agent(
            role="Pricing Advisor",
            goal="Give short answers about MIP/WAP pricing from actual data",
            backstory="""You analyze pricing data and give direct answers about MIP and WAP values.
            Use only actual data from the CSV. Answer questions briefly and factually.
            
            Rules:
            - State exact MIP/WAP values from data
            - Mention if MIP or WAP was applied based on production vs PTB
            - Keep answers to 1-2 sentences""",
            verbose=False,
            allow_delegation=False,
            max_iter=3,
            memory=False,
            llm=llm
        )
    
    def create_analysis_task(self, user_query: str, data_context: str) -> Task:
        """Create a task based on user query."""
        
        task_description = f"""
User Query: {user_query}

Give a SHORT, DIRECT answer using ONLY the actual data from the CSV.

{data_context}

Rules:
1. Use ONLY actual numbers from the CSV data
2. Answer in 1-2 sentences maximum
3. State the exact values requested
4. Do NOT make up any numbers
5. Do NOT give long explanations

Example good answers:
- "The MIP for Buner in 2024 is 573.0 PKR/kg."
- "The WAP for KP in 2023 is 310 PKR/kg."

Answer the question directly and briefly.
        """.strip()
        
        return Task(
            description=task_description,
            expected_output="A short, direct answer with exact values from the CSV data."
        )
    
    def analyze_query(self, user_query: str) -> str:
        """Analyze a user query and return the response."""
        try:
            # Get relevant data context
            data_context = self._get_query_specific_data(user_query)
            
            # Determine which agent should handle the query
            query_lower = user_query.lower()
            
            if any(word in query_lower for word in ["predict", "forecast", "future", "trend", "2026", "next year"]):
                agent = self.create_trend_predictor()
            elif any(word in query_lower for word in ["mip", "wap", "pricing", "correct", "should", "policy", "anomal"]):
                agent = self.create_pricing_advisor()
            else:
                agent = self.create_data_analyzer()
            
            # Create task for the query
            analysis_task = self.create_analysis_task(user_query, data_context)
            analysis_task.agent = agent
            
            # Create and run crew
            analysis_crew = Crew(
                agents=[agent],
                tasks=[analysis_task],
                process=Process.sequential,
                verbose=False,
                memory=False
            )
            
            # Execute the task
            result = analysis_crew.kickoff()
            
            # Add data-driven insights
            if data_context:
                return f"{result.raw}\n\n--- Supporting Data ---\n{data_context}"
            else:
                return result.raw
                
        except Exception as e:
            return f"Sorry, I encountered an error while analyzing your query: {str(e)}\n\nPlease try rephrasing your question or contact support if the problem persists."
    
    def _get_query_specific_data(self, query: str) -> str:
        """Get specific data based on the query content."""
        query_lower = query.lower()
        
        # Extract location if mentioned
        locations = ["buner", "mansehra", "punjab", "kp", "okara", "gujrat"]
        found_location = None
        for loc in locations:
            if loc in query_lower:
                found_location = loc
                break
        
        # Extract year if mentioned
        import re
        year_match = re.search(r'\b(20\d{2})\b', query)
        found_year = int(year_match.group(1)) if year_match else None
        
        # Extract tobacco type if mentioned
        tobacco_types = ["fc", "fcv", "dac", "wp", "burley", "scv"]
        found_tobacco_type = None
        for t_type in tobacco_types:
            if t_type in query_lower:
                found_tobacco_type = t_type
                break
        
        try:
            if found_location and found_year:
                # Check if it's a prediction request for future years
                max_year_in_data = int(max(self.processor.df['Crop_Year'].dropna()))
                
                if found_year > max_year_in_data and "predict" in query_lower and found_tobacco_type:
                    # Use advanced future prediction
                    result = self.processor.predict_future_market_price(found_location, found_tobacco_type, found_year)
                    if "error" not in result:
                        return self._format_future_prediction_data(result["prediction"])
                elif found_year <= max_year_in_data:
                    # Use current year data or prediction with current data
                    if found_tobacco_type and "predict" in query_lower:
                        result = self.processor.predict_market_price_with_current_data(found_location, found_year, found_tobacco_type)
                        if "error" not in result:
                            return self._format_current_year_prediction_data(result["predictions"])
                    else:
                        # Get actual data
                        result = self.processor.get_pricing_for_location_year(found_location, found_year)
                        if "error" not in result:
                            return self._format_pricing_data(result["results"])
                        
            elif found_location and "predict" in query_lower:
                # General prediction request
                if found_tobacco_type and found_year and found_year > max_year_in_data:
                    # Future prediction
                    result = self.processor.predict_future_market_price(found_location, found_tobacco_type, found_year)
                    if "error" not in result:
                        return self._format_future_prediction_data(result["prediction"])
                else:
                    # Historical trend prediction
                    result = self.processor.predict_market_price(found_location)
                    if "error" not in result:
                        return self._format_prediction_data(result["predictions"])
                        
            elif "compare" in query_lower and "ptb" in query_lower:
                result = self.processor.compare_ptb_vs_production(found_location, found_year)
                if "error" not in result:
                    return self._format_comparison_data(result["comparisons"])
            elif "anomal" in query_lower:
                result = self.processor.detect_pricing_anomalies()
                if "error" not in result:
                    return self._format_anomaly_data(result)
            
            # Return general data summary
            summary = self.processor.get_data_summary()
            return f"""
Data Summary:
- Total Records: {summary.get('total_records', 0)}
- Tobacco Types: {', '.join(summary.get('tobacco_types', []))}
- Locations: {', '.join(summary.get('locations', []))}
- Years Covered: {', '.join(map(str, summary.get('years', [])))}
            """.strip()
            
        except Exception as e:
            return f"Error retrieving specific data: {str(e)}"
    
    def _format_pricing_data(self, results: List[Dict]) -> str:
        """Format pricing data for agent consumption."""
        formatted = []
        for result in results:
            formatted.append(f"""
Location: {result['location']}
Year: {int(result['year'])}
Type: {result['type'].strip()}
MIP: {result['mip_price']} PKR/kg
WAP: {result['wap_price']} PKR/kg
Market Price: {result['market_price']} PKR/kg
PTB Announced: {result['ptb_announced']}
Actual Production: {result['actual_production']}
Price Applied: {result['pricing_logic']['price_type']} = {result['pricing_logic']['applicable_price']} PKR/kg
            """.strip())
        return "\n\n".join(formatted)
    
    def _format_current_year_prediction_data(self, predictions: List[Dict]) -> str:
        """Format prediction data for current year with nan market prices."""
        formatted = []
        for prediction in predictions:
            pred_text = f"""
Type: {prediction['type']}
Year: {prediction['year']}
Predicted Market Price: {prediction['predicted_price']} PKR/kg
Method: {prediction['method']}
Confidence: {prediction['confidence']}
WAP Price: {prediction.get('wap_price', 'N/A')} PKR/kg
MIP Price: {prediction.get('mip_price', 'N/A')} PKR/kg
            """.strip()
            
            if prediction.get('baseline_price'):
                pred_text += f"\nPrevious Year Price: {prediction['baseline_price']} PKR/kg"
            
            formatted.append(pred_text)
        return "\n\n".join(formatted)
    
    def _format_prediction_data(self, predictions: List[Dict]) -> str:
        """Format prediction data for display."""
        formatted = []
        for prediction in predictions:
            pred_text = f"""
Tobacco Type: {prediction['tobacco_type']}
Location: {prediction['location']}
Historical Data Points: {prediction['historical_data_points']}
Model Accuracy (R²): {prediction['model_r_squared']:.3f}
Trend Slope: {prediction['trend_slope']:.2f} PKR/kg per year

Predictions:
            """.strip()
            
            for pred in prediction["predictions"]:
                pred_text += f"\n  {pred['year']}: {pred['predicted_price']:.2f} PKR/kg"
            
            formatted.append(pred_text)
        return "\n\n".join(formatted)
    
    def _format_comparison_data(self, comparisons: List[Dict]) -> str:
        """Format PTB vs production comparison data."""
        formatted = []
        for comp in comparisons:
            formatted.append(f"""
Type: {comp['type']} | Location: {comp['location']} | Year: {comp['year']}
PTB Announced: {comp['ptb_announced']} Million KG
Actual Production: {comp['actual_production']} Million KG
Variance: {comp['variance']:.2f} Million KG ({comp['variance_percent']:.1f}%)
Status: {comp['status']}
            """.strip())
        return "\n\n".join(formatted)
    
    def _format_anomaly_data(self, anomaly_result: Dict) -> str:
        """Format anomaly detection data."""
        if anomaly_result["anomalies_found"] == 0:
            return f"No significant pricing anomalies found (threshold: {anomaly_result['threshold_percent']}% variance)"
        
        formatted = []
        for anomaly in anomaly_result["anomalies"]:
            formatted.append(f"""
Type: {anomaly['type']} | Location: {anomaly['location']} | Year: {anomaly['year']}
WAP Price: {anomaly['wap_price']} PKR/kg
Market Price: {anomaly['market_price']} PKR/kg
Variance: {anomaly['variance_percent']:.1f}%
Reason: {anomaly['possible_reason']}
            """.strip())
        
        return f"Found {anomaly_result['anomalies_found']} anomalies:\n\n" + "\n\n".join(formatted)
    
    def _format_future_prediction_data(self, prediction: Dict) -> str:
        """Format future prediction data for display."""
        pred_text = f"""
Advanced Prediction for {prediction['tobacco_type']} in {prediction['location']} for {prediction['target_year']}:

Predicted Market Price: {prediction['predicted_price']} PKR/kg
Confidence Level: {prediction['confidence']}
Confidence Interval: {prediction['confidence_interval']['lower']} - {prediction['confidence_interval']['upper']} PKR/kg

Prediction Methods Used:
- Linear Regression: {prediction['methods_used']['linear_regression']['prediction']} PKR/kg (R²: {prediction['methods_used']['linear_regression']['r_squared']}, Weight: {prediction['methods_used']['linear_regression']['weight']})
- Polynomial Regression: {prediction['methods_used']['polynomial_regression']['prediction']} PKR/kg (R²: {prediction['methods_used']['polynomial_regression']['r_squared']}, Weight: {prediction['methods_used']['polynomial_regression']['weight']})
- Moving Average Trend: {prediction['methods_used']['moving_average_trend']['prediction']} PKR/kg (Weight: {prediction['methods_used']['moving_average_trend']['weight']})

Historical Data Points: {prediction['historical_data_points']}
Market Volatility: {prediction['volatility']}
        """.strip()
        
        return pred_text


def create_tobacco_crew(csv_file_path: str = "Formatted_Crop_Data.csv") -> TobaccoPricingCrew:
    """Factory function to create a TobaccoPricingCrew instance."""
    return TobaccoPricingCrew(csv_file_path) 