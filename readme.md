Objective:
Create a Streamlit-based interactive chatbot interface using CrewAI agents that analyze tobacco pricing data from a structured CSV file. The chatbot should interpret data across the following columns:

📊 Data Columns:
Type – Tobacco category (e.g., FC, DAC)

Location – Area (e.g., Buner, Mansehra, Punjab)

Crop Year – Year of data (e.g., 2024, 2025)

PTB Announced – Expected crop volume (Million KG)

Actual Production – Real crop output (Million KG)

Avg. WAP Price – Weighted Avg Price based on PTB

MIP – Minimum Indicative Price (applied if Actual > PTB)

Avg. Market Price – Final actual price the crop was sold at

🧠 Bot Logic:
Interpret whether MIP or WAP should apply:

Use WAP if actual production ≤ PTB

Use MIP if actual production > PTB

Assess and explain:

Why average market price increased/decreased

Trend predictions for next year based on historical data

Regional analysis (e.g., for S. Mountainous area: Mansehra + Buner)

Anomalies in pricing (e.g., spikes due to demand/supply shock)

Provide comparisons:

Between regions, crop years, and PTB vs Production

Allow users to ask:

"What was the actual price in 2024 for Mansehra?"

"Was MIP applied in 2025 for Buner?"

"Predict average market price for 2026 using trend"

🛠️ Tech Stack:
Frontend: Streamlit

LLM Backend: CrewAI using OpenAI (GPT-4 or GPT-3.5)

Data Processing: Pandas

Visualization: Streamlit charts/matplotlib (optional)

📁 Input:
Upload a CSV file with columns as described. Example: crop_data.csv.

🎯 Agent Setup in CrewAI:
Data Analyzer Agent – understands and navigates the CSV, answers user questions based on logic (WAP/MIP, PTB).

Trend Predictor Agent – predicts average market prices for future years using regression or simple forecasting.

Pricing Advisor Agent – evaluates if correct pricing (MIP/WAP) was applied and explains rationale.

🧪 Sample Questions the Chatbot Should Answer:
“What was the WAP for Buner in 2024?”

“Should MIP be applied for Mansehra in 2025?”

“Compare PTB and production in 2023 for Punjab.”

“Predict the market price for Mansehra in 2026.”

🔒 Notes:
Market Price is always the final pricing available at year-end.

MIP applies only if Actual Production > PTB.

