"""
Data processing module for tobacco pricing analysis.
Handles CSV data loading, analysis, and trend predictions.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from sklearn.linear_model import LinearRegression
from scipy import stats
import os

# Import weather service for weather-based price adjustments
try:
    from weather_service import weather_service
    WEATHER_AVAILABLE = True
except ImportError:
    WEATHER_AVAILABLE = False
    weather_service = None


class TobaccoPricingDataProcessor:
    """Process and analyze tobacco pricing data from CSV files."""
    
    def __init__(self, csv_file_path: str = "Formatted_Crop_Data.csv"):
        """Initialize the data processor with CSV file path."""
        self.csv_file_path = csv_file_path
        self.df = None
        self.load_data()
    
    def load_data(self) -> None:
        """Load and clean the CSV data."""
        try:
            self.df = pd.read_csv(self.csv_file_path)
            self._clean_data()
            print(f"Data loaded successfully: {len(self.df)} rows")
        except FileNotFoundError:
            print(f"Error: CSV file '{self.csv_file_path}' not found.")
            self.df = pd.DataFrame()
        except Exception as e:
            print(f"Error loading data: {e}")
            self.df = pd.DataFrame()
    
    def _clean_data(self) -> None:
        """Clean and prepare the data for analysis."""
        if self.df is not None and not self.df.empty:
            # Clean column names
            self.df.columns = self.df.columns.str.strip()
            
            # Handle missing values and data types
            numeric_columns = [
                'Crop Year', 'PTB Announced(Plain/S.Mountain Areas)',
                'Actual Production(Plain/S.Mountain)', 
                'Avg. WAP Price (PKR/kg)(PTB Anounced Volume)',
                'MIP (PKR/kg)(Surplus Volume than PTB Anounced)',
                'Avg. Market Price (PKR/kg)(Actual Prices)'
            ]
            
            for col in numeric_columns:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
            
            # Remove empty rows
            self.df = self.df.dropna(subset=['Type', 'Crop Year'], how='all')
            
            # Rename columns for easier access
            self.df = self.df.rename(columns={
                'Crop Year': 'Crop_Year',
                'PTB Announced(Plain/S.Mountain Areas)': 'PTB_Announced',
                'Actual Production(Plain/S.Mountain)': 'Actual_Production',
                'Avg. WAP Price (PKR/kg)(PTB Anounced Volume)': 'WAP_Price',
                'MIP (PKR/kg)(Surplus Volume than PTB Anounced)': 'MIP_Price',
                'Avg. Market Price (PKR/kg)(Actual Prices)': 'Market_Price'
            })
    
    def get_data_summary(self) -> Dict:
        """Get a summary of the loaded data."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        return {
            "total_records": len(self.df),
            "tobacco_types": self.df['Type'].unique().tolist(),
            "locations": self.df['Location'].unique().tolist(),
            "years": sorted(self.df['Crop_Year'].dropna().unique().tolist()),
            "data_columns": self.df.columns.tolist()
        }
    
    def determine_pricing_logic(self, ptb: float, actual: float, wap: float, mip: float) -> Dict:
        """
        Determine whether MIP or WAP should apply based on business logic.
        
        Args:
            ptb: PTB Announced volume
            actual: Actual Production volume
            wap: WAP Price
            mip: MIP Price
            
        Returns:
            Dictionary with pricing logic explanation
        """
        if pd.isna(ptb) or pd.isna(actual):
            return {
                "applicable_price": "Cannot determine",
                "logic": "Missing PTB or Actual Production data",
                "price_type": "Unknown"
            }
        
        if actual > ptb:
            return {
                "applicable_price": mip,
                "logic": f"MIP applies because Actual Production ({actual:.2f}) > PTB Announced ({ptb:.2f})",
                "price_type": "MIP"
            }
        else:
            return {
                "applicable_price": wap,
                "logic": f"WAP applies because Actual Production ({actual:.2f}) ≤ PTB Announced ({ptb:.2f})",
                "price_type": "WAP"
            }
    
    def get_pricing_for_location_year(self, location: str, year: int) -> Dict:
        """Get pricing information for a specific location and year."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        filtered_data = self.df[
            (self.df['Location'].str.contains(location, case=False, na=False)) & 
            (self.df['Crop_Year'] == year)
        ]
        
        if filtered_data.empty:
            return {"error": f"No data found for {location} in {year}"}
        
        results = []
        for _, row in filtered_data.iterrows():
            pricing_logic = self.determine_pricing_logic(
                row['PTB_Announced'], row['Actual_Production'],
                row['WAP_Price'], row['MIP_Price']
            )
            
            results.append({
                "type": row['Type'],
                "location": row['Location'],
                "year": row['Crop_Year'],
                "ptb_announced": row['PTB_Announced'],
                "actual_production": row['Actual_Production'],
                "wap_price": row['WAP_Price'],
                "mip_price": row['MIP_Price'],
                "market_price": row['Market_Price'],
                "pricing_logic": pricing_logic
            })
        
        return {"results": results}
    
    def compare_ptb_vs_production(self, location: str = None, year: int = None) -> Dict:
        """Compare PTB announced vs actual production."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        filtered_df = self.df.copy()
        
        if location:
            filtered_df = filtered_df[
                filtered_df['Location'].str.contains(location, case=False, na=False)
            ]
        
        if year:
            filtered_df = filtered_df[filtered_df['Crop_Year'] == year]
        
        if filtered_df.empty:
            return {"error": "No data found for the specified criteria"}
        
        comparisons = []
        for _, row in filtered_df.iterrows():
            if pd.notna(row['PTB_Announced']) and pd.notna(row['Actual_Production']):
                variance = row['Actual_Production'] - row['PTB_Announced']
                variance_percent = (variance / row['PTB_Announced']) * 100 if row['PTB_Announced'] != 0 else 0
                
                comparisons.append({
                    "type": row['Type'],
                    "location": row['Location'],
                    "year": row['Crop_Year'],
                    "ptb_announced": row['PTB_Announced'],
                    "actual_production": row['Actual_Production'],
                    "variance": variance,
                    "variance_percent": variance_percent,
                    "status": "Surplus" if variance > 0 else "Deficit" if variance < 0 else "Match"
                })
        
        return {"comparisons": comparisons}
    
    def predict_market_price_with_current_data(self, location: str, year: int, tobacco_type: str = None) -> Dict:
        """Predict market price when current year data shows nan using WAP/MIP and trends."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        # Handle tobacco type variations (FC, FCV, etc.)
        tobacco_variants = {
            'fc': ['FC', 'FCV'],
            'fcv': ['FC', 'FCV'],
            'dac': ['DAC'],
            'wp': ['WP'],
            'burley': ['Burley'],
            'scv': ['SCV']
        }
        
        search_types = []
        if tobacco_type:
            tobacco_lower = tobacco_type.lower()
            if tobacco_lower in tobacco_variants:
                search_types = tobacco_variants[tobacco_lower]
            else:
                search_types = [tobacco_type]
        
        # Get current year data (which may have nan market price)
        current_data = self.df[
            (self.df['Location'].str.contains(location, case=False, na=False)) &
            (self.df['Crop_Year'] == year)
        ]
        
        if search_types:
            current_data = current_data[current_data['Type'].str.strip().isin(search_types)]
        
        if current_data.empty:
            return {"error": f"No data found for {location} in {year}"}
        
        predictions = []
        
        for _, current_row in current_data.iterrows():
            # If market price is available, use it
            if pd.notna(current_row['Market_Price']):
                predictions.append({
                    "type": current_row['Type'].strip(),
                    "year": year,
                    "predicted_price": current_row['Market_Price'],
                    "method": "actual_data",
                    "confidence": "high"
                })
                continue
            
            # If market price is nan, predict using available data
            wap = current_row['WAP_Price']
            mip = current_row['MIP_Price']
            ptb = current_row['PTB_Announced']
            actual_prod = current_row['Actual_Production']
            
            # Get historical data for trend analysis
            historical_data = self.df[
                (self.df['Location'].str.contains(location, case=False, na=False)) &
                (self.df['Type'] == current_row['Type']) &
                (self.df['Crop_Year'] < year) &
                (pd.notna(self.df['Market_Price']))
            ].sort_values('Crop_Year')
            
            baseline_price = None
            trend_factor = 1.0
            
            if len(historical_data) >= 2:
                # Calculate trend using linear regression on historical data
                from sklearn.linear_model import LinearRegression
                X = historical_data['Crop_Year'].values.reshape(-1, 1)
                y = historical_data['Market_Price'].values
                
                model = LinearRegression()
                model.fit(X, y)
                
                # Predict for current year based on trend
                trend_prediction = model.predict([[year]])[0]
                baseline_price = historical_data.iloc[-1]['Market_Price']  # Last known price
                
                # Calculate confidence based on R-squared
                r_squared = model.score(X, y)
                confidence = "high" if r_squared > 0.8 else "medium" if r_squared > 0.5 else "low"
                
            elif len(historical_data) >= 1:
                baseline_price = historical_data.iloc[-1]['Market_Price']
                confidence = "medium"
                # Use simple growth rate
                if len(historical_data) >= 2:
                    last_two = historical_data.tail(2)
                    growth_rate = (last_two.iloc[1]['Market_Price'] / last_two.iloc[0]['Market_Price']) - 1
                    trend_factor = 1 + growth_rate
                else:
                    trend_factor = 1.02  # Default 2% growth
            else:
                confidence = "low"
            
            # Determine applicable price based on production vs PTB
            if pd.notna(ptb) and pd.notna(actual_prod):
                applicable_price = mip if actual_prod > ptb else wap
                price_logic = "MIP (surplus production)" if actual_prod > ptb else "WAP (within PTB)"
            else:
                # If production data unavailable, use average of WAP and MIP
                applicable_price = (wap + mip) / 2 if pd.notna(wap) and pd.notna(mip) else (wap or mip)
                price_logic = "Average of WAP and MIP"
            
            # Apply trend adjustment if we have baseline
            if baseline_price and pd.notna(baseline_price):
                # Calculate supply/demand adjustment
                if pd.notna(ptb) and pd.notna(actual_prod):
                    supply_ratio = actual_prod / ptb if ptb > 0 else 1
                    if supply_ratio > 1.2:  # 20% surplus
                        supply_factor = 0.95  # Slight decrease
                    elif supply_ratio < 0.8:  # 20% deficit  
                        supply_factor = 1.05  # Slight increase
                    else:
                        supply_factor = 1.0   # No change
                else:
                    supply_factor = 1.0
                
                # Weighted average of applicable price and trend-adjusted baseline
                trend_adjusted_baseline = baseline_price * trend_factor * supply_factor
                predicted_price = (applicable_price * 0.6) + (trend_adjusted_baseline * 0.4)
                method = f"Hybrid: {price_logic} (60%) + Historical trend (40%)"
            else:
                predicted_price = applicable_price
                method = f"Based on {price_logic}"
            
            # Apply weather adjustments if available
            weather_adjusted_price = predicted_price
            weather_info = {}
            
            if WEATHER_AVAILABLE and weather_service:
                try:
                    weather_adjustment = weather_service.get_weather_adjusted_prediction(
                        predicted_price, location, year
                    )
                    weather_adjusted_price = weather_adjustment["adjusted_price"]
                    weather_info = {
                        "weather_impact": weather_adjustment.get("weather_impact", ""),
                        "weather_adjustment": weather_adjustment.get("weather_adjustment", 0),
                        "severity": weather_adjustment.get("severity", "normal"),
                        "price_explanation": weather_adjustment.get("price_explanation", "")
                    }
                except Exception as e:
                    # If weather service fails, continue without weather data
                    weather_info = {"weather_impact": "Weather data unavailable"}
            
            prediction_result = {
                "type": current_row['Type'].strip(),
                "year": year,
                "predicted_price": round(weather_adjusted_price, 2),
                "base_prediction": round(predicted_price, 2),
                "method": method,
                "confidence": confidence,
                "wap_price": wap,
                "mip_price": mip,
                "baseline_price": baseline_price,
                "applicable_price": applicable_price
            }
            
            # Add weather information if available
            if weather_info:
                prediction_result["weather_analysis"] = weather_info
            
            predictions.append(prediction_result)
        
        return {"predictions": predictions}

    def predict_future_market_price(self, location: str, tobacco_type: str, target_year: int) -> Dict:
        """Advanced prediction for future years using multiple models."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        # Handle tobacco type variations
        tobacco_variants = {
            'fc': ['FC', 'FCV'],
            'fcv': ['FC', 'FCV'],
            'dac': ['DAC'],
            'wp': ['WP'],
            'burley': ['Burley'],
            'scv': ['SCV']
        }
        
        tobacco_lower = tobacco_type.lower()
        search_types = tobacco_variants.get(tobacco_lower, [tobacco_type])
        
        # Get historical data
        historical_data = self.df[
            (self.df['Location'].str.contains(location, case=False, na=False)) &
            (self.df['Type'].str.strip().isin(search_types)) &
            (pd.notna(self.df['Market_Price'])) &
            (pd.notna(self.df['Crop_Year']))
        ].sort_values('Crop_Year')
        
        if len(historical_data) < 3:
            return {"error": f"Insufficient historical data for {tobacco_type} in {location}"}
        
        # Prepare data for modeling
        X = historical_data['Crop_Year'].values.reshape(-1, 1)
        y = historical_data['Market_Price'].values
        years = historical_data['Crop_Year'].values
        prices = historical_data['Market_Price'].values
        
        # Method 1: Linear Regression
        from sklearn.linear_model import LinearRegression
        linear_model = LinearRegression()
        linear_model.fit(X, y)
        linear_prediction = linear_model.predict([[target_year]])[0]
        linear_r2 = linear_model.score(X, y)
        
        # Method 2: Polynomial Regression (degree 2)
        from sklearn.preprocessing import PolynomialFeatures
        poly_features = PolynomialFeatures(degree=2)
        X_poly = poly_features.fit_transform(X)
        poly_model = LinearRegression()
        poly_model.fit(X_poly, y)
        X_target_poly = poly_features.transform([[target_year]])
        poly_prediction = poly_model.predict(X_target_poly)[0]
        poly_r2 = poly_model.score(X_poly, y)
        
        # Method 3: Moving Average with Trend
        if len(prices) >= 3:
            recent_avg = np.mean(prices[-3:])  # Average of last 3 years
            if len(prices) >= 4:
                older_avg = np.mean(prices[-6:-3]) if len(prices) >= 6 else np.mean(prices[:-3])
                trend_rate = (recent_avg / older_avg) - 1 if older_avg > 0 else 0.02
            else:
                trend_rate = 0.02  # Default 2% growth
            
            years_ahead = target_year - years[-1]
            ma_prediction = recent_avg * ((1 + trend_rate) ** years_ahead)
        else:
            ma_prediction = linear_prediction
        
        # Method 4: Volatility-adjusted prediction
        price_changes = np.diff(prices) / prices[:-1]
        volatility = np.std(price_changes) if len(price_changes) > 1 else 0.1
        
        # Ensemble prediction (weighted average)
        weights = {
            'linear': 0.4,
            'polynomial': 0.3,
            'moving_average': 0.3
        }
        
        # Adjust weights based on model performance
        if linear_r2 > 0.8:
            weights['linear'] = 0.5
            weights['polynomial'] = 0.25
            weights['moving_average'] = 0.25
        elif poly_r2 > linear_r2:
            weights['polynomial'] = 0.4
            weights['linear'] = 0.3
        
        ensemble_prediction = (
            linear_prediction * weights['linear'] +
            poly_prediction * weights['polynomial'] +
            ma_prediction * weights['moving_average']
        )
        
        # Calculate confidence intervals
        prediction_error = volatility * ensemble_prediction
        lower_bound = ensemble_prediction - (1.96 * prediction_error)
        upper_bound = ensemble_prediction + (1.96 * prediction_error)
        
        # Determine confidence level
        if linear_r2 > 0.8 and len(historical_data) >= 5:
            confidence = "high"
        elif linear_r2 > 0.6 and len(historical_data) >= 4:
            confidence = "medium"
        else:
            confidence = "low"
        
        # Apply weather adjustments if available
        weather_adjusted_price = ensemble_prediction
        weather_info = {}
        
        if WEATHER_AVAILABLE and weather_service:
            try:
                weather_adjustment = weather_service.get_weather_adjusted_prediction(
                    ensemble_prediction, location, target_year
                )
                weather_adjusted_price = weather_adjustment["adjusted_price"]
                weather_info = {
                    "weather_impact": weather_adjustment.get("weather_impact", ""),
                    "weather_adjustment": weather_adjustment.get("weather_adjustment", 0),
                    "severity": weather_adjustment.get("severity", "normal"),
                    "price_explanation": weather_adjustment.get("price_explanation", ""),
                    "growing_season_data": weather_adjustment.get("growing_season_data", {})
                }
            except Exception as e:
                # If weather service fails, continue without weather data
                weather_info = {"weather_impact": "Weather data unavailable"}
        
        # Adjust confidence intervals if weather had significant impact
        if weather_info.get("severity") in ["moderate", "severe"]:
            # Increase uncertainty for severe weather impacts
            weather_volatility = abs(weather_info.get("weather_adjustment", 0)) / ensemble_prediction
            adjusted_error = prediction_error * (1 + weather_volatility)
            lower_bound = weather_adjusted_price - (1.96 * adjusted_error)
            upper_bound = weather_adjusted_price + (1.96 * adjusted_error)
        else:
            # Adjust bounds to center around weather-adjusted price
            adjustment = weather_adjusted_price - ensemble_prediction
            lower_bound += adjustment
            upper_bound += adjustment
        
        result = {
            "prediction": {
                "tobacco_type": tobacco_type,
                "location": location,
                "target_year": target_year,
                "predicted_price": round(weather_adjusted_price, 2),
                "base_prediction": round(ensemble_prediction, 2),
                "confidence": confidence,
                "confidence_interval": {
                    "lower": round(lower_bound, 2),
                    "upper": round(upper_bound, 2)
                },
                "historical_data_points": len(historical_data),
                "methods_used": {
                    "linear_regression": {
                        "prediction": round(linear_prediction, 2),
                        "r_squared": round(linear_r2, 3),
                        "weight": weights['linear']
                    },
                    "polynomial_regression": {
                        "prediction": round(poly_prediction, 2),
                        "r_squared": round(poly_r2, 3),
                        "weight": weights['polynomial']
                    },
                    "moving_average_trend": {
                        "prediction": round(ma_prediction, 2),
                        "weight": weights['moving_average']
                    }
                },
                "volatility": round(volatility, 3)
            }
        }
        
        # Add weather information if available
        if weather_info:
            result["prediction"]["weather_analysis"] = weather_info
        
        return result
    
    def predict_market_price(self, location: str, years_ahead: int = 1) -> Dict:
        """Predict market price for future years using trend analysis."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        # Filter data for the specific location
        location_data = self.df[
            (self.df['Location'].str.contains(location, case=False, na=False)) &
            (pd.notna(self.df['Market_Price'])) &
            (pd.notna(self.df['Crop_Year']))
        ]
        
        if len(location_data) < 2:
            return {"error": f"Insufficient data for {location} to make predictions"}
        
        predictions = []
        
        # Group by tobacco type for separate predictions
        for tobacco_type in location_data['Type'].unique():
            type_data = location_data[location_data['Type'] == tobacco_type]
            
            if len(type_data) < 2:
                continue
            
            # Prepare data for linear regression
            X = type_data['Crop_Year'].values.reshape(-1, 1)
            y = type_data['Market_Price'].values
            
            # Fit linear regression model
            model = LinearRegression()
            model.fit(X, y)
            
            # Predict future years
            current_year = type_data['Crop_Year'].max()
            future_years = []
            predicted_prices = []
            
            for i in range(1, years_ahead + 1):
                future_year = current_year + i
                predicted_price = model.predict([[future_year]])[0]
                future_years.append(future_year)
                predicted_prices.append(predicted_price)
            
            # Calculate model performance metrics
            r_squared = model.score(X, y)
            
            predictions.append({
                "tobacco_type": tobacco_type,
                "location": location,
                "historical_data_points": len(type_data),
                "model_r_squared": r_squared,
                "trend_slope": model.coef_[0],
                "predictions": [
                    {"year": year, "predicted_price": price}
                    for year, price in zip(future_years, predicted_prices)
                ]
            })
        
        return {"predictions": predictions}
    
    def analyze_regional_trends(self, region_locations: List[str]) -> Dict:
        """Analyze trends for a regional grouping (e.g., Southern Mountainous areas)."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        # Filter data for the specified locations
        regional_data = self.df[
            self.df['Location'].isin(region_locations)
        ]
        
        if regional_data.empty:
            return {"error": f"No data found for locations: {region_locations}"}
        
        analysis = {
            "region_locations": region_locations,
            "total_records": len(regional_data),
            "years_covered": sorted(regional_data['Crop_Year'].dropna().unique().tolist()),
            "tobacco_types": regional_data['Type'].unique().tolist()
        }
        
        # Calculate regional averages by year
        yearly_averages = []
        for year in analysis["years_covered"]:
            year_data = regional_data[regional_data['Crop_Year'] == year]
            
            avg_data = {
                "year": year,
                "avg_market_price": year_data['Market_Price'].mean(),
                "avg_ptb_announced": year_data['PTB_Announced'].mean(),
                "avg_actual_production": year_data['Actual_Production'].mean(),
                "total_locations": len(year_data['Location'].unique())
            }
            yearly_averages.append(avg_data)
        
        analysis["yearly_averages"] = yearly_averages
        
        return analysis
    
    def detect_pricing_anomalies(self, threshold_percent: float = 50.0) -> Dict:
        """Detect unusual pricing patterns or anomalies."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        anomalies = []
        
        for _, row in self.df.iterrows():
            if pd.notna(row['Market_Price']) and pd.notna(row['WAP_Price']):
                price_variance = abs(row['Market_Price'] - row['WAP_Price'])
                variance_percent = (price_variance / row['WAP_Price']) * 100 if row['WAP_Price'] != 0 else 0
                
                if variance_percent > threshold_percent:
                    anomalies.append({
                        "type": row['Type'],
                        "location": row['Location'],
                        "year": row['Crop_Year'],
                        "wap_price": row['WAP_Price'],
                        "market_price": row['Market_Price'],
                        "variance_percent": variance_percent,
                        "possible_reason": "Significant market price deviation from WAP"
                    })
        
        return {
            "anomalies_found": len(anomalies),
            "threshold_percent": threshold_percent,
            "anomalies": anomalies
        }
    
    def get_year_over_year_analysis(self, location: str, tobacco_type: str = None) -> Dict:
        """Analyze year-over-year changes for a specific location."""
        if self.df is None or self.df.empty:
            return {"error": "No data loaded"}
        
        filtered_data = self.df[
            self.df['Location'].str.contains(location, case=False, na=False)
        ]
        
        if tobacco_type:
            filtered_data = filtered_data[
                filtered_data['Type'].str.contains(tobacco_type, case=False, na=False)
            ]
        
        if len(filtered_data) < 2:
            return {"error": f"Insufficient data for year-over-year analysis"}
        
        # Sort by year
        filtered_data = filtered_data.sort_values('Crop_Year')
        
        yoy_analysis = []
        for i in range(1, len(filtered_data)):
            current = filtered_data.iloc[i]
            previous = filtered_data.iloc[i-1]
            
            price_change = current['Market_Price'] - previous['Market_Price'] if pd.notna(current['Market_Price']) and pd.notna(previous['Market_Price']) else None
            price_change_percent = (price_change / previous['Market_Price']) * 100 if price_change and previous['Market_Price'] != 0 else None
            
            production_change = current['Actual_Production'] - previous['Actual_Production'] if pd.notna(current['Actual_Production']) and pd.notna(previous['Actual_Production']) else None
            
            yoy_analysis.append({
                "from_year": previous['Crop_Year'],
                "to_year": current['Crop_Year'],
                "type": current['Type'],
                "price_change": price_change,
                "price_change_percent": price_change_percent,
                "production_change": production_change,
                "current_market_price": current['Market_Price'],
                "previous_market_price": previous['Market_Price']
            })
        
        return {
            "location": location,
            "tobacco_type": tobacco_type or "All types",
            "analysis": yoy_analysis
        }


# Context7 integration helper functions
def get_context7_tobacco_insights() -> str:
    """
    Use Context7 to get updated information about tobacco pricing and market analysis.
    This would integrate with the Context7 MCP server for real-time documentation.
    """
    return """
    Context7 Integration Note: This function would use the Context7 MCP server 
    to fetch the latest documentation and insights about:
    - Tobacco market analysis best practices
    - Pricing strategy methodologies  
    - Agricultural commodity forecasting techniques
    - Economic indicators affecting tobacco markets
    
    The Context7 system provides up-to-date documentation from various sources
    to enhance the analysis capabilities of the CrewAI agents.
    """


# Utility functions for CrewAI integration
def prepare_data_for_agents(processor: TobaccoPricingDataProcessor) -> Dict:
    """Prepare data summary for CrewAI agents."""
    return {
        "data_summary": processor.get_data_summary(),
        "context7_insights": get_context7_tobacco_insights(),
        "processor_instance": processor
    } 