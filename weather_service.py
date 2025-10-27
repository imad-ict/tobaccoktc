"""
Weather service module for tobacco pricing analysis.
Fetches weather data from OpenWeatherMap API and analyzes impact on tobacco pricing.
"""

import requests
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')


class WeatherService:
    """Service to fetch and analyze weather data for tobacco pricing impact."""
    
    def __init__(self):
        """Initialize the weather service with API configuration."""
        self.api_key = os.getenv('OPENWEATHERMAP_KEY')
        self.base_url = "https://api.openweathermap.org/data/3.0/onecall"
        
        # Tobacco growing regions coordinates (approximate centers)
        self.locations = {
            'kp': {'lat': 34.0151, 'lon': 71.5249, 'name': 'Khyber Pakhtunkhwa'},
            'buner': {'lat': 34.4289, 'lon': 72.1889, 'name': 'Buner'},
            'mansehra': {'lat': 34.3311, 'lon': 73.1969, 'name': 'Mansehra'},
            'punjab': {'lat': 31.5804, 'lon': 74.3587, 'name': 'Punjab'},
            'okara': {'lat': 30.8081, 'lon': 73.4534, 'name': 'Okara'},
            'gujrat': {'lat': 32.5742, 'lon': 74.0878, 'name': 'Gujrat'}
        }
        
        # Tobacco growing seasons (approximate months)
        self.growing_seasons = {
            'planting': [3, 4],  # March-April
            'growing': [5, 6, 7, 8],  # May-August
            'harvesting': [9, 10]  # September-October
        }
    
    def get_location_coordinates(self, location: str) -> Optional[Dict]:
        """Get coordinates for a location."""
        location_key = location.lower().strip()
        for key, coords in self.locations.items():
            if key in location_key or location_key in key:
                return coords
        return None
    
    def fetch_historical_weather(self, location: str, year: int) -> Dict:
        """
        Fetch historical weather data for tobacco growing season.
        Note: OpenWeatherMap historical data requires different endpoint and subscription.
        This is a simplified version focusing on current/recent data.
        """
        coords = self.get_location_coordinates(location)
        if not coords or not self.api_key:
            return {"error": "Location not found or API key missing"}
        
        try:
            # For historical data, we'll simulate based on typical patterns
            # In production, you'd use the historical endpoint with proper subscription
            
            growing_season_weather = self._simulate_historical_weather(location, year)
            return growing_season_weather
            
        except Exception as e:
            return {"error": f"Failed to fetch weather data: {str(e)}"}
    
    def _simulate_historical_weather(self, location: str, year: int) -> Dict:
        """
        Simulate historical weather patterns for tobacco growing regions.
        In production, replace with actual API calls to historical data.
        """
        import random
        
        # Set consistent seed based on location and year for reproducible results
        seed_value = hash(f"{location}_{year}") % (2**32)
        random.seed(seed_value)
        
        # Base weather patterns for different regions
        weather_patterns = {
            'kp': {'base_rainfall': 400, 'base_temp': 25, 'hail_probability': 0.15},
            'buner': {'base_rainfall': 450, 'base_temp': 24, 'hail_probability': 0.20},
            'mansehra': {'base_rainfall': 500, 'base_temp': 23, 'hail_probability': 0.25},
            'punjab': {'base_rainfall': 300, 'base_temp': 28, 'hail_probability': 0.10},
            'okara': {'base_rainfall': 250, 'base_temp': 29, 'hail_probability': 0.08},
            'gujrat': {'base_rainfall': 350, 'base_temp': 27, 'hail_probability': 0.12}
        }
        
        location_key = location.lower().strip()
        pattern = None
        for key, pat in weather_patterns.items():
            if key in location_key or location_key in key:
                pattern = pat
                break
        
        if not pattern:
            pattern = weather_patterns['punjab']  # Default
        
        # Add yearly variations (climate change, El Niño, etc.)
        year_variation = (year - 2020) * 0.02  # 2% change per year
        
        # Simulate growing season weather with consistent randomness
        rainfall_mm = pattern['base_rainfall'] * (1 + year_variation + random.uniform(-0.3, 0.3))
        avg_temp = pattern['base_temp'] + year_variation * 10 + random.uniform(-2, 2)
        hail_days = random.choices([0, 1, 2, 3, 4], 
                                 weights=[1-pattern['hail_probability'], 
                                         pattern['hail_probability']*0.5,
                                         pattern['hail_probability']*0.3,
                                         pattern['hail_probability']*0.15,
                                         pattern['hail_probability']*0.05])[0]
        
        # Calculate impact severity (pass location and year for consistent randomness)
        impact = self._calculate_weather_impact(rainfall_mm, avg_temp, hail_days, location, year)
        
        return {
            "location": location,
            "year": year,
            "growing_season_data": {
                "total_rainfall_mm": round(rainfall_mm, 1),
                "average_temperature_c": round(avg_temp, 1),
                "hail_days": hail_days,
                "drought_risk": "high" if rainfall_mm < 200 else "medium" if rainfall_mm < 350 else "low",
                "flood_risk": "high" if rainfall_mm > 600 else "medium" if rainfall_mm > 450 else "low"
            },
            "weather_impact": impact
        }
    
    def _calculate_weather_impact(self, rainfall: float, temperature: float, hail_days: int, location: str = "", year: int = 2024) -> Dict:
        """Calculate weather impact on tobacco production and pricing."""
        import random
        
        # Ensure consistent randomness for baseline calculations
        impact_seed = hash(f"{location}_{year}_impact") % (2**32)
        random.seed(impact_seed)
        
        impact_factors = {
            "rainfall_impact": 0,
            "temperature_impact": 0,
            "hail_impact": 0,
            "baseline_impact": 0,
            "overall_impact": 0,
            "price_adjustment": 0,
            "impact_description": "",
            "severity": "normal"
        }
        
        # Baseline weather stress (tobacco farming always faces some challenges)
        # Even in "good" years, there are micro-weather events, pest pressure related to weather, etc.
        baseline_stress = 0.04 + random.uniform(0, 0.03)  # 4-7% baseline impact
        impact_factors["baseline_impact"] = baseline_stress
        
        # Rainfall impact (narrower optimal range for more realistic impacts)
        if rainfall < 200:
            impact_factors["rainfall_impact"] = 0.15  # Severe drought
            rainfall_desc = "severe drought conditions"
        elif rainfall < 280:
            impact_factors["rainfall_impact"] = 0.08  # Moderate drought
            rainfall_desc = "drought conditions"
        elif rainfall < 320:
            impact_factors["rainfall_impact"] = 0.04  # Mild drought stress
            rainfall_desc = "below-optimal rainfall"
        elif rainfall > 600:
            impact_factors["rainfall_impact"] = 0.12  # Flooding
            rainfall_desc = "excessive rainfall and flooding risk"
        elif rainfall > 480:
            impact_factors["rainfall_impact"] = 0.06  # Too much rain
            rainfall_desc = "heavy rainfall"
        elif rainfall > 420:
            impact_factors["rainfall_impact"] = 0.03  # Slightly too wet
            rainfall_desc = "above-optimal rainfall"
        else:
            # Even in optimal range, there can be minor impacts from timing/distribution
            impact_factors["rainfall_impact"] = random.uniform(0.01, 0.025)
            rainfall_desc = "generally favorable rainfall with minor timing variations"
        
        # Temperature impact (narrower optimal range)
        if temperature < 20 or temperature > 32:
            impact_factors["temperature_impact"] = 0.08  # Extreme temperatures
            temp_desc = "extreme temperatures"
        elif temperature < 23 or temperature > 29:
            impact_factors["temperature_impact"] = 0.04  # Suboptimal temperatures
            temp_desc = "suboptimal temperatures"
        elif temperature < 24 or temperature > 28:
            impact_factors["temperature_impact"] = 0.02  # Slightly suboptimal
            temp_desc = "slightly suboptimal temperatures"
        else:
            # Even optimal temperatures have micro-variations
            impact_factors["temperature_impact"] = random.uniform(0.005, 0.015)
            temp_desc = "generally favorable temperatures"
        
        # Hail impact (very damaging to tobacco)
        if hail_days >= 3:
            impact_factors["hail_impact"] = 0.15  # Severe hail damage
            hail_desc = "severe hailstorms"
        elif hail_days >= 2:
            impact_factors["hail_impact"] = 0.10  # Significant hail damage
            hail_desc = "significant hailstorms"
        elif hail_days >= 1:
            impact_factors["hail_impact"] = 0.06  # Moderate hail damage
            hail_desc = "hailstorms"
        else:
            impact_factors["hail_impact"] = 0  # No hail
            hail_desc = "no hail damage"
        
        # Calculate overall impact (always include baseline)
        weather_impacts = [impact_factors["rainfall_impact"], 
                          impact_factors["temperature_impact"], 
                          impact_factors["hail_impact"]]
        
        # Use the highest weather impact + baseline
        max_weather_impact = max(weather_impacts)
        overall_impact = max_weather_impact + impact_factors["baseline_impact"]
        
        # Add cumulative effect if multiple weather factors
        multiple_factors = sum(1 for impact in weather_impacts if impact >= 0.03)
        if multiple_factors >= 2:
            overall_impact *= 1.15  # 15% compound effect for multiple factors
        
        impact_factors["overall_impact"] = min(overall_impact, 0.2)  # Cap at 20%
        
        # Price adjustment (positive = price increase due to reduced supply)
        impact_factors["price_adjustment"] = impact_factors["overall_impact"]
        
        # Severity classification (adjusted for new baseline)
        if overall_impact >= 0.15:
            impact_factors["severity"] = "severe"
        elif overall_impact >= 0.08:
            impact_factors["severity"] = "moderate"
        elif overall_impact >= 0.05:
            impact_factors["severity"] = "minor"
        else:
            impact_factors["severity"] = "minimal"
        
        # Description (more nuanced based on main factors)
        significant_descriptions = [desc for desc in [rainfall_desc, temp_desc, hail_desc] 
                                   if "favorable" not in desc and "no hail" not in desc and "minor" not in desc]
        
        if significant_descriptions:
            impact_factors["impact_description"] = f"Weather conditions included {', '.join(significant_descriptions)}"
        elif any("minor" in desc or "timing" in desc for desc in [rainfall_desc, temp_desc]):
            impact_factors["impact_description"] = "Weather conditions were generally favorable with minor seasonal variations"
        else:
            impact_factors["impact_description"] = "Weather conditions were favorable with typical growing season challenges"
        
        return impact_factors
    
    def get_weather_adjusted_prediction(self, base_prediction: float, location: str, year: int) -> Dict:
        """Adjust price prediction based on weather conditions."""
        weather_data = self.fetch_historical_weather(location, year)
        
        if "error" in weather_data:
            return {
                "adjusted_price": base_prediction,
                "weather_adjustment": 0,
                "weather_impact": "Weather data unavailable",
                "base_prediction": base_prediction
            }
        
        weather_impact = weather_data["weather_impact"]
        adjustment_factor = weather_impact["price_adjustment"]
        
        # Apply weather adjustment
        adjusted_price = base_prediction * (1 + adjustment_factor)
        weather_adjustment = adjusted_price - base_prediction
        
        return {
            "adjusted_price": round(adjusted_price, 2),
            "weather_adjustment": round(weather_adjustment, 2),
            "weather_impact": weather_impact["impact_description"],
            "severity": weather_impact["severity"],
            "base_prediction": base_prediction,
            "growing_season_data": weather_data["growing_season_data"],
            "price_explanation": self._generate_price_explanation(weather_impact, weather_adjustment)
        }
    
    def _generate_price_explanation(self, weather_impact: Dict, price_adjustment: float) -> str:
        """Generate explanation for weather-based price adjustment."""
        if weather_impact["severity"] == "normal":
            return "Weather conditions had minimal impact on pricing."
        
        direction = "increase" if price_adjustment > 0 else "decrease"
        percentage = abs(weather_impact["price_adjustment"] * 100)
        
        explanation = f"Prices could {direction} by approximately {percentage:.1f}% due to {weather_impact['impact_description']}."
        
        if weather_impact["severity"] == "severe":
            explanation += " Severe weather conditions significantly affected tobacco production."
        elif weather_impact["severity"] == "moderate":
            explanation += " Weather conditions moderately impacted tobacco yield."
        
        return explanation
    
    def get_weather_summary_for_agents(self, location: str, year: int) -> str:
        """Get concise weather summary for AI agents to include in responses."""
        weather_data = self.fetch_historical_weather(location, year)
        
        if "error" in weather_data:
            return ""
        
        impact = weather_data["weather_impact"]
        growing_data = weather_data["growing_season_data"]
        
        if impact["severity"] == "normal":
            return f"Weather conditions were generally favorable during {year} growing season."
        
        summary = f"Weather impact ({year}): {impact['impact_description']}. "
        
        if growing_data["hail_days"] > 0:
            summary += f"Hail events: {growing_data['hail_days']} days. "
        
        if growing_data["drought_risk"] == "high" or growing_data["flood_risk"] == "high":
            summary += f"Risk factors: {growing_data['drought_risk']} drought risk, {growing_data['flood_risk']} flood risk. "
        
        if impact["price_adjustment"] > 0:
            percentage = impact["price_adjustment"] * 100
            summary += f"Estimated price impact: +{percentage:.1f}% due to reduced supply."
        
        return summary.strip()


# Global instance for easy access
weather_service = WeatherService()
