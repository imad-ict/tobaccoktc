# Tobacco Pricing Analysis Chatbot

An interactive Streamlit-based chatbot system using CrewAI agents that analyze tobacco pricing data from a structured CSV file. The system integrates Context7 for up-to-date documentation and provides intelligent analysis of tobacco pricing mechanisms, trends, and policy recommendations.

## 🚀 Features

- **Multi-Agent AI System**: Three specialized CrewAI agents for different analysis types
- **Interactive Chat Interface**: Streamlit-powered conversational UI
- **Real-time Data Analysis**: Processes CSV data with intelligent pricing logic
- **Trend Prediction**: Machine learning-based price forecasting
- **Policy Evaluation**: MIP vs WAP pricing policy analysis
- **Context7 Integration**: Access to up-to-date documentation and best practices
- **Visual Data Insights**: Interactive charts and data summaries

## 🤖 AI Agents

### 1. Data Analyzer Agent
- **Role**: Senior Tobacco Data Analyst
- **Expertise**: CSV data navigation, WAP/MIP logic, PTB comparisons
- **Capabilities**:
  - Understands pricing mechanisms (WAP applies when actual ≤ PTB, MIP when actual > PTB)
  - Interprets data patterns and pricing logic
  - Provides specific answers about regional pricing

### 2. Trend Predictor Agent  
- **Role**: Agricultural Market Forecasting Specialist
- **Expertise**: Statistical forecasting, regression analysis
- **Capabilities**:
  - Predicts future market prices using historical trends
  - Provides confidence intervals and methodology explanations
  - Analyzes market dynamics and price movements

### 3. Pricing Advisor Agent
- **Role**: Tobacco Pricing Policy Consultant
- **Expertise**: Policy evaluation, anomaly detection
- **Capabilities**:
  - Evaluates MIP vs WAP application compliance
  - Identifies pricing anomalies and irregularities
  - Explains policy implications and market impacts

## 📊 Data Understanding

The system processes tobacco pricing data with the following key columns:

- **Type**: Tobacco category (FC, DAC, WP, Burley, SCV)
- **Location**: Geographic area (Buner, Mansehra, Punjab, KP, etc.)
- **Crop Year**: Year of data (2021-2025)
- **PTB Announced**: Expected crop volume (Million KG)
- **Actual Production**: Real crop output (Million KG)
- **Avg. WAP Price**: Weighted Average Price based on PTB
- **MIP**: Minimum Indicative Price (applied if Actual > PTB)
- **Avg. Market Price**: Final actual price the crop was sold at

### Pricing Logic
- **WAP (Weighted Average Price)**: Applied when actual production ≤ PTB announced
- **MIP (Minimum Indicative Price)**: Applied when actual production > PTB announced
- **Market Price**: Reflects real-world trading conditions

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js (for Context7 MCP server)
- OpenAI API key

### 1. Clone the Repository
```bash
git clone <repository-url>
cd tobacco-pricing-chatbot
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables
Create or edit `config.env` file:
```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Context7 Configuration
CONTEXT7_API_URL=https://mcp.context7.com/mcp

# Application Configuration
APP_TITLE=Tobacco Pricing Analysis Chatbot
APP_DESCRIPTION=Interactive chatbot for tobacco pricing data analysis using CrewAI agents
```

### 4. Install Context7 MCP Server (Optional)
For enhanced documentation access:
```bash
npx -y @upstash/context7-mcp
```

### 5. Ensure Data File is Present
Make sure `Formatted_Crop_Data.csv` is in the project root directory.

### 6. Run the Application
```bash
streamlit run main_app.py
```

The application will be available at `http://localhost:8501`

## 💬 Usage Examples

### Sample Questions You Can Ask:

1. **Specific Data Queries**:
   - "What was the actual price in 2024 for Mansehra?"
   - "Was MIP applied in 2025 for Buner?"
   - "What was the WAP for Buner in 2024?"

2. **Trend Analysis**:
   - "Predict average market price for 2026 using trend"
   - "Analyze price trends for Mansehra from 2021 to 2025"
   - "What are the market predictions for Punjab tobacco?"

3. **Policy Evaluation**:
   - "Should MIP be applied for Mansehra in 2025?"
   - "Compare PTB and production in 2023 for Punjab"
   - "What pricing anomalies exist in the data?"

4. **Regional Analysis**:
   - "Compare prices between Buner and Mansehra"
   - "Analyze regional trends for Southern Mountainous areas"
   - "Which location had the highest price variance?"

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Streamlit     │    │   CrewAI Agents  │    │  Data Processor │
│   Interface     │◄──►│                  │◄──►│                 │
│                 │    │  • Data Analyzer │    │ • CSV Handler   │
│                 │    │  • Trend Pred.   │    │ • Analytics     │
│                 │    │  • Pricing Adv.  │    │ • ML Models     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                       │
         │                        ▼                       │
         │              ┌──────────────────┐              │
         │              │   Context7 MCP   │              │
         └─────────────►│     Server       │◄─────────────┘
                        │                  │
                        │ • Updated Docs   │
                        │ • Best Practices │
                        │ • API References │
                        └──────────────────┘
```

## 📁 Project Structure

```
tobacco-pricing-chatbot/
├── main_app.py              # Main Streamlit application
├── crew_system.py           # CrewAI agents implementation
├── data_processor.py        # Data processing and analysis
├── requirements.txt         # Python dependencies
├── config.env              # Environment configuration
├── Formatted_Crop_Data.csv # Input data file
└── README.md               # This file
```

## 🔧 Configuration Options

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key for agent functionality
- `CONTEXT7_API_URL`: Context7 MCP server endpoint
- `APP_TITLE`: Custom application title
- `APP_DESCRIPTION`: Custom application description

### Customization
- Modify agent behaviors in `crew_system.py`
- Adjust data processing logic in `data_processor.py`
- Customize UI styling in `main_app.py`

## 🔄 Context7 Integration

The system integrates with Context7 MCP server to provide:

- **Real-time Documentation**: Access to latest CrewAI and Streamlit docs
- **Best Practices**: Up-to-date agricultural analysis methodologies
- **API References**: Current library documentation and examples
- **Enhanced Responses**: Agents can reference latest information

To fully utilize Context7:
1. Install the MCP server: `npx -y @upstash/context7-mcp`
2. Configure in your IDE/editor following Context7 documentation
3. The agents will automatically access updated context

## 🐛 Troubleshooting

### Common Issues:

1. **"CSV file not found"**
   - Ensure `Formatted_Crop_Data.csv` is in the project root
   - Check file permissions

2. **"OpenAI API error"**
   - Verify your API key in `config.env`
   - Check API quota and billing status

3. **"Agent initialization failed"**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility (3.8+)

4. **"Context7 not working"**
   - Install Context7 MCP server: `npx -y @upstash/context7-mcp`
   - Check network connectivity

### Debug Mode
Run with verbose logging:
```bash
streamlit run main_app.py --logger.level debug
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Commit your changes: `git commit -am 'Add feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **CrewAI** for the multi-agent framework
- **Streamlit** for the web interface
- **Context7** for documentation integration
- **OpenAI** for the language model capabilities
- **Pakistan Tobacco Board (PTB)** for the data structure reference

## 📞 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Review the sample questions and usage examples
3. Open an issue on the GitHub repository
4. Contact the development team

---

**Happy Analyzing! 🚬📊** 