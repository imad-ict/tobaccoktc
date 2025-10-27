# Weather Integration for Tobacco Pricing Analysis

## Overview
The tobacco pricing analysis system now includes weather data integration to provide more accurate price predictions by considering weather conditions that greatly impact tobacco supply and demand.

## Features Added

### 1. Weather Service Module (`weather_service.py`)
- **OpenWeatherMap API Integration**: Uses API key for weather data access
- **Regional Weather Patterns**: Covers all tobacco growing regions (KP, Buner, Mansehra, Punjab, Okara, Gujrat)
- **Growing Season Analysis**: Focuses on tobacco planting, growing, and harvesting periods (March-October)
- **Weather Impact Assessment**: Analyzes rainfall, temperature, and hail effects on tobacco production

### 2. Weather-Adjusted Price Predictions
- **Automatic Weather Analysis**: Integrated into all prediction methods
- **Supply Impact Calculation**: Weather conditions affect tobacco supply and pricing
- **Price Adjustments**: 
  - Drought conditions: Increase prices due to reduced supply
  - Excessive rainfall/flooding: Increase prices due to crop damage
  - Hailstorms: Significant price increases due to severe crop damage
  - Optimal conditions: Minimal price impact

### 3. AI Agent Integration
- **Weather-Aware Responses**: AI agents now include weather context in predictions
- **Short Weather Summaries**: Brief mentions of weather conditions affecting prices
- **Enhanced Trend Analysis**: Weather patterns considered in historical trend analysis

## Weather Impact Factors

### Rainfall Impact
- **Optimal**: 300-450mm during growing season
- **Drought** (<200mm): Up to 30% price increase
- **Moderate Drought** (200-300mm): Up to 15% price increase
- **Heavy Rain** (500-600mm): Up to 10% price increase
- **Flooding** (>600mm): Up to 25% price increase

### Temperature Impact
- **Optimal**: 24-28°C during growing season
- **Extreme temperatures** (<20°C or >32°C): Up to 20% price increase
- **Suboptimal temperatures**: Up to 10% price increase

### Hail Impact (Most Critical)
- **Severe hailstorms** (3+ days): Up to 40% price increase
- **Significant hail** (2 days): Up to 25% price increase
- **Moderate hail** (1 day): Up to 15% price increase

## Example Usage

### Weather-Enhanced Predictions
When you ask: "Predict the market price for FCV in Buner for 2026"

**System Response:**
- Base prediction: 4612.47 PKR/kg
- Weather-adjusted price: 5073.72 PKR/kg
- Weather impact: Heavy rainfall during growing season
- Price adjustment: +461.25 PKR/kg (+10%)
- Explanation: "Prices could increase by approximately 10% due to heavy rainfall conditions"

### Weather Context in AI Responses
AI agents now provide context like:
- "Weather impact (2026): Weather conditions included hailstorms. Hail events: 1 days. Estimated price impact: +15.0% due to reduced supply."

## Technical Implementation

### Configuration
- Added `OPENWEATHERMAP_KEY` to `config.env`
- Weather service automatically imported when available
- Graceful fallback when weather data unavailable

### Data Processing
- Weather adjustments applied to both current-year and future predictions
- Confidence intervals adjusted based on weather impact severity
- Historical weather patterns simulated for demonstration

### API Integration
- Uses OpenWeatherMap API (though currently simulates data for demonstration)
- Regional coordinates mapped for all tobacco growing areas
- Weather data focused on tobacco growing seasons

## Benefits

1. **More Accurate Predictions**: Weather conditions significantly affect tobacco pricing
2. **Supply Chain Insights**: Understanding weather impacts helps in planning
3. **Risk Assessment**: Weather severity indicates price volatility
4. **Enhanced AI Responses**: More contextual and informative predictions
5. **Short, Concise Updates**: Weather context provided briefly without changing UI

## Usage in System

The weather integration works automatically:
- No changes to existing UI or user interface
- Weather analysis included in all prediction queries
- AI agents mention weather conditions when relevant
- Price adjustments calculated automatically based on weather data

## Note

Currently uses simulated weather data based on typical patterns for each region. In production, this would connect to actual OpenWeatherMap historical data API with appropriate subscription. 