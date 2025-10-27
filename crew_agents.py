"""
CrewAI agents for tobacco pricing analysis chatbot.
Implements three specialized agents: Data Analyzer, Trend Predictor, and Pricing Advisor.
"""

import os
from typing import Dict, List, Any, Optional
from crewai import Agent, Task, Crew, Process
from crewai.project import CrewBase, agent, task, crew
from crewai.agents.agent_builder.base_agent import BaseAgent
from data_processor import TobaccoPricingDataProcessor, prepare_data_for_agents
from dotenv import load_dotenv

# Import weather service for weather-based price adjustments
try:
    from weather_service import weather_service
    WEATHER_AVAILABLE = True
except ImportError:
    WEATHER_AVAILABLE = False
    weather_service = None

# Load environment variables
load_dotenv('config.env')


class TobaccoPricingTool:
    """Custom tool for tobacco pricing data analysis."""
    
    def __init__(self, processor: TobaccoPricingDataProcessor):
        self.processor = processor
    
    def analyze_location_year(self, location: str, year: int) -> str:
        """Analyze pricing for a specific location and year."""
        try:
            result = self.processor.get_pricing_for_location_year(location, year)
            if "error" in result:
                return f"Error: {result['error']}"
            
            analysis = []
            for item in result["results"]:
                pricing_logic = item["pricing_logic"]
                analysis.append(f"""
Location: {item['location']} ({item['type']})
Year: {item['year']}
PTB Announced: {item['ptb_announced']} Million KG
Actual Production: {item['actual_production']} Million KG
WAP Price: {item['wap_price']} PKR/kg
MIP Price: {item['mip_price']} PKR/kg
Market Price: {item['market_price']} PKR/kg
Pricing Logic: {pricing_logic['logic']}
Applicable Price Type: {pricing_logic['price_type']}
                """.strip())
            
            return "\n\n".join(analysis)
        except Exception as e:
            return f"Error analyzing location and year: {str(e)}"
    
    def predict_future_prices(self, location: str, years_ahead: int = 1) -> str:
        """Predict future market prices for a location."""
        try:
            result = self.processor.predict_market_price(location, years_ahead)
            if "error" in result:
                return f"Error: {result['error']}"
            
            predictions = []
            for prediction in result["predictions"]:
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
                
                predictions.append(pred_text)
            
            return "\n\n".join(predictions)
        except Exception as e:
            return f"Error predicting prices: {str(e)}"
    
    def compare_ptb_production(self, location: str = None, year: int = None) -> str:
        """Compare PTB announced vs actual production."""
        try:
            result = self.processor.compare_ptb_vs_production(location, year)
            if "error" in result:
                return f"Error: {result['error']}"
            
            comparisons = []
            for comp in result["comparisons"]:
                comp_text = f"""
Type: {comp['type']} | Location: {comp['location']} | Year: {comp['year']}
PTB Announced: {comp['ptb_announced']} Million KG
Actual Production: {comp['actual_production']} Million KG
Variance: {comp['variance']:.2f} Million KG ({comp['variance_percent']:.1f}%)
Status: {comp['status']}
                """.strip()
                comparisons.append(comp_text)
            
            return "\n\n".join(comparisons)
        except Exception as e:
            return f"Error comparing PTB vs production: {str(e)}"
    
    def detect_anomalies(self, threshold: float = 50.0) -> str:
        """Detect pricing anomalies."""
        try:
            result = self.processor.detect_pricing_anomalies(threshold)
            if "error" in result:
                return f"Error: {result['error']}"
            
            if result["anomalies_found"] == 0:
                return f"No significant pricing anomalies found (threshold: {threshold}% variance)"
            
            anomalies = []
            for anomaly in result["anomalies"]:
                anom_text = f"""
Type: {anomaly['type']} | Location: {anomaly['location']} | Year: {anomaly['year']}
WAP Price: {anomaly['wap_price']} PKR/kg
Market Price: {anomaly['market_price']} PKR/kg
Variance: {anomaly['variance_percent']:.1f}%
Reason: {anomaly['possible_reason']}
                """.strip()
                anomalies.append(anom_text)
            
            return f"Found {result['anomalies_found']} anomalies:\n\n" + "\n\n".join(anomalies)
        except Exception as e:
            return f"Error detecting anomalies: {str(e)}"
    
    def get_data_summary(self) -> str:
        """Get a summary of the available data."""
        try:
            summary = self.processor.get_data_summary()
            if "error" in summary:
                return f"Error: {summary['error']}"
            
            return f"""
Data Summary:
- Total Records: {summary['total_records']}
- Tobacco Types: {', '.join(summary['tobacco_types'])}
- Locations: {', '.join(summary['locations'])}
- Years Covered: {', '.join(map(str, summary['years']))}
- Available Columns: {', '.join(summary['data_columns'])}
            """.strip()
        except Exception as e:
            return f"Error getting data summary: {str(e)}"


@CrewBase
class TobaccoPricingCrew:
    """Tobacco Pricing Analysis Crew using CrewAI."""
    
    def __init__(self, csv_file_path: str = "Formatted_Crop_Data.csv"):
        """Initialize the crew with data processor."""
        self.processor = TobaccoPricingDataProcessor(csv_file_path)
        self.tobacco_tool = TobaccoPricingTool(self.processor)
        self.agents_list: List[BaseAgent] = []
        self.tasks_list: List[Task] = []
    
    @agent
    def data_analyzer(self) -> Agent:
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
            tools=[],
            max_iter=3,
            memory=False,
            llm_config={
                "model": "gpt-4o",
                "temperature": 0.1
            }
        )
    
    @agent
    def trend_predictor(self) -> Agent:
        """Trend Predictor Agent - Expert in forecasting and pattern analysis."""
        return Agent(
            role="Trend Analyst",
            goal="Give simple price predictions based on historical data trends and weather conditions",
            backstory="""You analyze historical price trends and give short predictions.
            Use actual data points and provide simple trend analysis. Keep responses concise.
            
            When making predictions, briefly mention weather conditions if they significantly impact prices.
            Weather factors like drought, excessive rain, or hail can affect tobacco supply and pricing.
            
            Always mention the years used for prediction and give a brief rationale.""",
            verbose=False,
            allow_delegation=False,
            tools=[],
            max_iter=3,
            memory=False,
            llm_config={
                "model": "gpt-4o",
                "temperature": 0.1
            }
        )
    
    @agent
    def pricing_advisor(self) -> Agent:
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
            tools=[],
            max_iter=3,
            memory=False,
            llm_config={
                "model": "gpt-4o",
                "temperature": 0.1
            }
        )
    
    def create_analysis_task(self, user_query: str, agent_type: str = "auto") -> Task:
        """Create a task based on user query and determine appropriate agent."""
        
        # Determine which agent should handle the query
        query_lower = user_query.lower()
        
        if agent_type == "auto":
            if any(word in query_lower for word in ["predict", "forecast", "future", "trend", "2026", "next year"]):
                assigned_agent = self.trend_predictor()
                agent_context = "trend_prediction"
            elif any(word in query_lower for word in ["mip", "wap", "pricing", "correct", "should", "policy", "anomal"]):
                assigned_agent = self.pricing_advisor()
                agent_context = "pricing_advice"
            else:
                assigned_agent = self.data_analyzer()
                agent_context = "data_analysis"
        else:
            if agent_type == "trend":
                assigned_agent = self.trend_predictor()
                agent_context = "trend_prediction"
            elif agent_type == "pricing":
                assigned_agent = self.pricing_advisor()
                agent_context = "pricing_advice"
            else:
                assigned_agent = self.data_analyzer()
                agent_context = "data_analysis"
        
        # Create context-specific task description
        task_description = f"""
User Query: {user_query}

Give a SHORT, DIRECT answer using ONLY the actual data from the CSV.

Available data: {self.tobacco_tool.get_data_summary()}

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
            expected_output=f"A comprehensive, data-driven response to the user's query about tobacco pricing, with specific examples and clear explanations.",
            agent=assigned_agent
        )
    
    def analyze_query(self, user_query: str, agent_type: str = "auto") -> str:
        """Analyze a user query and return the response."""
        try:
            # Create task for the query
            analysis_task = self.create_analysis_task(user_query, agent_type)
            
            # Create a crew with the appropriate agent
            if agent_type == "trend" or "predict" in user_query.lower():
                crew_agents = [self.trend_predictor()]
            elif agent_type == "pricing" or any(word in user_query.lower() for word in ["mip", "wap", "pricing"]):
                crew_agents = [self.pricing_advisor()]
            else:
                crew_agents = [self.data_analyzer()]
            
            analysis_crew = Crew(
                agents=crew_agents,
                tasks=[analysis_task],
                process=Process.sequential,
                verbose=True,
                memory=True
            )
            
            # Execute the task
            result = analysis_crew.kickoff()
            
            # Add data-driven insights based on the query
            additional_context = self._get_query_specific_data(user_query)
            
            if additional_context:
                return f"{result.raw}\n\n--- Data Analysis ---\n{additional_context}"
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
        
        try:
            base_data = ""
            
            if found_location and found_year:
                base_data = self.tobacco_tool.analyze_location_year(found_location, found_year)
            elif found_location and "predict" in query_lower:
                base_data = self.tobacco_tool.predict_future_prices(found_location)
            elif "compare" in query_lower and "ptb" in query_lower:
                base_data = self.tobacco_tool.compare_ptb_production(found_location, found_year)
            elif "anomal" in query_lower:
                base_data = self.tobacco_tool.detect_anomalies()
            
            # Add weather context for predictions
            weather_context = ""
            if "predict" in query_lower and found_location and found_year:
                if WEATHER_AVAILABLE and weather_service:
                    try:
                        weather_summary = weather_service.get_weather_summary_for_agents(found_location, found_year)
                        if weather_summary:
                            weather_context = f"\n\nWeather Context: {weather_summary}"
                    except Exception as e:
                        weather_context = f"\n\nWeather Context: Weather data unavailable for {found_location} in {found_year}"
            
            return base_data + weather_context
            
        except Exception as e:
            return f"Error retrieving specific data: {str(e)}"


def create_tobacco_crew(csv_file_path: str = "Formatted_Crop_Data.csv") -> TobaccoPricingCrew:
    """Factory function to create a TobaccoPricingCrew instance."""
    return TobaccoPricingCrew(csv_file_path) 