"""
Main Streamlit application for Tobacco Pricing Analysis Chatbot.
Integrates CrewAI agents with Context7 for up-to-date documentation.
"""

import streamlit as st
import os
import time
from typing import Dict, Any
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Import our custom modules
from crew_system import create_tobacco_crew, TobaccoPricingCrew
from data_processor import TobaccoPricingDataProcessor

# Load environment variables
load_dotenv('config.env')

# Page configuration
st.set_page_config(
    page_title="Tobacco Pricing Analysis Chatbot",
    page_icon="🚬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-info {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .data-summary {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4CAF50;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
</style>
""", unsafe_allow_html=True)


class TobaccoChatbotApp:
    """Main Streamlit application class."""
    
    def __init__(self):
        """Initialize the application."""
        self.initialize_session_state()
        self.crew = None
        self.processor = None
        self.setup_tobacco_crew()
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables."""
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        if "crew_initialized" not in st.session_state:
            st.session_state.crew_initialized = False
        
        if "show_data_summary" not in st.session_state:
            st.session_state.show_data_summary = False
    
    def setup_tobacco_crew(self):
        """Initialize the tobacco pricing crew."""
        try:
            with st.spinner("Initializing AI agents and loading data..."):
                self.crew = create_tobacco_crew("Formatted_Crop_Data.csv")
                self.processor = self.crew.processor
                st.session_state.crew_initialized = True
        except Exception as e:
            st.error(f"Error initializing crew: {str(e)}")
            st.session_state.crew_initialized = False
    
    def render_header(self):
        """Render the application header."""
        st.markdown('<h1 class="main-header">🚬 Tobacco Pricing Analysis Chatbot</h1>', unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <p style="font-size: 1.2rem; color: #666;">
                Powered by CrewAI agents with Context7 integration for real-time tobacco market analysis
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render the sidebar with agent information and data summary."""
        st.sidebar.header("🤖 AI Agents")
        
        # Agent information
        st.sidebar.markdown("""
        <div class="agent-info">
        <h4>📊 Data Analyzer Agent</h4>
        <p>Expert in understanding CSV data, WAP/MIP logic, and PTB comparisons</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.sidebar.markdown("""
        <div class="agent-info">
        <h4>📈 Trend Predictor Agent</h4>
        <p>Specialist in forecasting market prices using regression analysis</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.sidebar.markdown("""
        <div class="agent-info">
        <h4>💰 Pricing Advisor Agent</h4>
        <p>Consultant for evaluating pricing policies and detecting anomalies</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Data summary toggle
        if st.sidebar.button("📋 Show/Hide Data Summary"):
            st.session_state.show_data_summary = not st.session_state.show_data_summary
        
        # Sample questions
        st.sidebar.header("💡 Sample Questions")
        sample_questions = [
            "Predict average market price for 2025 for FCV in KP",
            "What was the actual price in 2024 for Mansehra?", 
            "Predict market price for FCV in Buner for 2026",
            "Was MIP applied in 2025 for Buner?",
            "Compare PTB and production in 2023 for Punjab",
            "What pricing anomalies exist in the data?"
        ]
        
        for i, question in enumerate(sample_questions):
            if st.sidebar.button(f"❓ {question}", key=f"sample_{i}"):
                st.session_state.messages.append({"role": "user", "content": question})
                st.rerun()
        
        # Weather integration information
        st.sidebar.header("🌦️ Weather Integration")
        st.sidebar.success("""
        **NEW FEATURE:** Weather impact analysis automatically included in price predictions!
        
        Weather factors analyzed:
        - Rainfall patterns during growing season
        - Temperature variations 
        - Hail damage events
        - Drought and flood risks
        
        Ask prediction questions to see weather-adjusted pricing!
        """)
        
        # Context7 information
        st.sidebar.header("🔄 Context7 Integration")
        st.sidebar.info("""
        This chatbot uses Context7 MCP server to access up-to-date documentation for:
        - CrewAI framework
        - Streamlit interface
        - Agricultural market analysis
        - Statistical forecasting methods
        """)
    
    def render_data_summary(self):
        """Render data summary if enabled."""
        if st.session_state.show_data_summary and self.processor:
            summary = self.processor.get_data_summary()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div class="data-summary">
                <h4>📊 Data Overview</h4>
                </div>
                """, unsafe_allow_html=True)
                
                st.metric("Total Records", summary.get('total_records', 0))
                st.metric("Tobacco Types", len(summary.get('tobacco_types', [])))
                st.metric("Locations", len(summary.get('locations', [])))
                st.metric("Years Covered", len(summary.get('years', [])))
            
            with col2:
                # Create a simple visualization
                if summary.get('years'):
                    years_df = pd.DataFrame({'Year': summary['years'], 'Count': [1] * len(summary['years'])})
                    fig = px.bar(years_df, x='Year', y='Count', title="Data Coverage by Year")
                    st.plotly_chart(fig, use_container_width=True)
    
    def render_chat_interface(self):
        """Render the main chat interface."""
        # Display chat messages from history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                if message["role"] == "user":
                    st.markdown(f'<div class="chat-message user-message">{message["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="chat-message assistant-message">{message["content"]}</div>', unsafe_allow_html=True)
        
        # Chat input
        if prompt := st.chat_input("Ask me about tobacco pricing data..."):
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(f'<div class="chat-message user-message">{prompt}</div>', unsafe_allow_html=True)
            
            # Generate and display assistant response
            with st.chat_message("assistant"):
                with st.spinner("Analyzing your query with AI agents..."):
                    try:
                        if self.crew:
                            response = self.crew.analyze_query(prompt)
                            
                            # Check if this is a prediction query to add weather analysis
                            weather_enhanced_response = self._add_weather_analysis(prompt, response)
                            
                            # Stream the response for better UX
                            response_placeholder = st.empty()
                            displayed_response = ""
                            
                            for word in weather_enhanced_response.split():
                                displayed_response += word + " "
                                response_placeholder.markdown(f'<div class="chat-message assistant-message">{displayed_response}</div>', unsafe_allow_html=True)
                                time.sleep(0.02)  # Small delay for streaming effect
                                
                            # Store the enhanced response
                            response = weather_enhanced_response
                        else:
                            response = "Sorry, the AI agents are not properly initialized. Please refresh the page and try again."
                        
                    except Exception as e:
                        response = f"I apologize, but I encountered an error while processing your request: {str(e)}"
                        st.markdown(f'<div class="chat-message assistant-message">{response}</div>', unsafe_allow_html=True)
            
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    
    def _add_weather_analysis(self, query: str, base_response: str) -> str:
        """Add weather analysis to prediction queries."""
        import re
        
        query_lower = query.lower()
        
        # Check if this is a prediction query
        prediction_keywords = ["predict", "forecast", "future", "2025", "2026", "2027", "average market price", "market price"]
        if not any(keyword in query_lower for keyword in prediction_keywords):
            return base_response
        
        try:
            # Extract location, year, and tobacco type from query
            locations = ["buner", "mansehra", "punjab", "kp", "okara", "gujrat"]
            tobacco_types = ["fc", "fcv", "dac", "wp", "burley", "scv"]
            
            found_location = None
            found_tobacco = None
            found_year = None
            
            for loc in locations:
                if loc in query_lower:
                    found_location = loc
                    break
            
            for tobacco in tobacco_types:
                if tobacco in query_lower:
                    found_tobacco = tobacco
                    break
            
            year_match = re.search(r'\b(20\d{2})\b', query)
            if year_match:
                found_year = int(year_match.group(1))
            
            if found_location and found_tobacco and found_year:
                # Get weather-enhanced prediction
                if found_year <= 2025:
                    # Current year prediction with weather
                    result = self.processor.predict_market_price_with_current_data(found_location, found_year, found_tobacco)
                else:
                    # Future year prediction with weather
                    result = self.processor.predict_future_market_price(found_location, found_tobacco, found_year)
                
                # Format weather-enhanced response
                weather_info = self._format_weather_analysis(result, found_location, found_year, found_tobacco)
                
                if weather_info:
                    enhanced_response = f"""{base_response}

{weather_info}

**Disclaimer:** Weather is just one factor affecting tobacco pricing. Other significant factors include market demand and supply dynamics, government policies and regulations, production costs and labor availability, international market trends, and currency exchange rates.

*Note: Weather analysis is based on regional patterns. More comprehensive historical weather data would improve prediction accuracy.*"""
                    return enhanced_response
            
        except Exception as e:
            # If weather analysis fails, return original response
            pass
        
        return base_response
    
    def _format_weather_analysis(self, prediction_result: dict, location: str, year: int, tobacco_type: str) -> str:
        """Format weather analysis information for display."""
        try:
            weather_info = ""
            
            if "predictions" in prediction_result:
                # Current year prediction format
                for prediction in prediction_result["predictions"]:
                    if "weather_analysis" in prediction:
                        weather = prediction["weather_analysis"]
                        base_price = prediction.get("base_prediction", prediction["predicted_price"])
                        weather_price = prediction["predicted_price"]
                        
                        weather_info = f"""
**🌦️ Weather-Enhanced Prediction Analysis:**

• **Base Prediction (without weather):** {base_price} PKR/kg
• **Weather-Adjusted Price:** {weather_price} PKR/kg
• **Weather Adjustment:** +{weather.get("weather_adjustment", 0)} PKR/kg
• **Weather Impact:** {weather.get("weather_impact", "N/A")}
• **Impact Severity:** {weather.get("severity", "normal").title()}

{weather.get("price_explanation", "")}"""
                        break
            
            elif "prediction" in prediction_result:
                # Future year prediction format
                prediction = prediction_result["prediction"]
                if "weather_analysis" in prediction:
                    weather = prediction["weather_analysis"]
                    base_price = prediction.get("base_prediction", prediction["predicted_price"])
                    weather_price = prediction["predicted_price"]
                    
                    # Get detailed weather data
                    from weather_service import weather_service
                    weather_data = weather_service.fetch_historical_weather(location, year)
                    
                    growing_season_info = ""
                    if "growing_season_data" in weather.get("growing_season_data", {}):
                        growing_data = weather["growing_season_data"]
                        growing_season_info = f"""
**Weather Conditions for {year} Growing Season:**
• Rainfall: {growing_data.get('total_rainfall_mm', 'N/A')} mm (Optimal: 300-450mm)
• Temperature: {growing_data.get('average_temperature_c', 'N/A')}°C (Optimal: 24-28°C)
• Hail Days: {growing_data.get('hail_days', 0)}
• Drought Risk: {growing_data.get('drought_risk', 'N/A').title()}
• Flood Risk: {growing_data.get('flood_risk', 'N/A').title()}
"""
                    elif "error" not in weather_data:
                        growing_data = weather_data["growing_season_data"]
                        growing_season_info = f"""
**Weather Conditions for {year} Growing Season:**
• Rainfall: {growing_data.get('total_rainfall_mm', 'N/A')} mm (Optimal: 300-450mm)
• Temperature: {growing_data.get('average_temperature_c', 'N/A')}°C (Optimal: 24-28°C)
• Hail Days: {growing_data.get('hail_days', 0)}
• Drought Risk: {growing_data.get('drought_risk', 'N/A').title()}
• Flood Risk: {growing_data.get('flood_risk', 'N/A').title()}
"""
                    
                    weather_info = f"""
**🌦️ Weather-Enhanced Prediction Analysis:**

• **Base Prediction (without weather):** {base_price} PKR/kg
• **Weather-Adjusted Price:** {weather_price} PKR/kg
• **Weather Adjustment:** +{weather.get("weather_adjustment", 0)} PKR/kg
• **Weather Impact:** {weather.get("weather_impact", "N/A")}
• **Impact Severity:** {weather.get("severity", "normal").title()}

{growing_season_info}

{weather.get("price_explanation", "")}"""
            
            return weather_info
            
        except Exception as e:
            return f"**Weather Analysis:** Weather data temporarily unavailable for {location} {year}."
    
    def render_context7_status(self):
        """Render Context7 integration status."""
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.success("✅ CrewAI Integration Active")
        
        with col2:
            if self.processor and not self.processor.df.empty:
                st.success("✅ CSV Data Loaded")
            else:
                st.error("❌ CSV Data Not Available")
        
        with col3:
            # Check if OpenAI API key is available
            if os.getenv("OPENAI_API_KEY"):
                st.success("✅ OpenAI API Connected")
            else:
                st.warning("⚠️ OpenAI API Key Not Found")
    
    def run(self):
        """Run the main application."""
        self.render_header()
        self.render_sidebar()
        self.render_data_summary()
        
        # Main chat interface
        if st.session_state.crew_initialized:
            self.render_chat_interface()
        else:
            st.error("""
            ❌ **Initialization Error**
            
            The AI agents could not be properly initialized. Please check:
            1. The CSV file 'Formatted_Crop_Data.csv' exists in the current directory
            2. The OpenAI API key is properly set in config.env
            3. All required dependencies are installed
            
            Try refreshing the page or contact support if the problem persists.
            """)
        
        self.render_context7_status()


def main():
    """Main function to run the Streamlit app."""
    try:
        # Check if required files exist
        if not os.path.exists("Formatted_Crop_Data.csv"):
            st.error("❌ Required file 'Formatted_Crop_Data.csv' not found in the current directory.")
            st.info("Please ensure the CSV file is in the same directory as this application.")
            return
        
        # Check if config file exists
        if not os.path.exists("config.env"):
            st.warning("⚠️ Configuration file 'config.env' not found. Using environment variables.")
        
        # Initialize app only once using session state to prevent multiple data loading
        if "app_instance" not in st.session_state:
            with st.spinner("Initializing application for the first time..."):
                st.session_state.app_instance = TobaccoChatbotApp()
        
        # Run the app
        st.session_state.app_instance.run()
        
    except Exception as e:
        st.error(f"Application startup error: {str(e)}")
        st.info("Please check the application logs and ensure all dependencies are properly installed.")


if __name__ == "__main__":
    main() 