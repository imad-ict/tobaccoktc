# Deployment Guide for Render Cloud

## Prerequisites

- GitHub account (to connect your repository)
- Render account with credentials:
  - Username: it@pharmalinkzz.com
  - Password: L@hore786

## Step-by-Step Deployment Instructions

### 1. Push Your Code to GitHub

First, initialize a git repository and push your code:

```bash
cd "/home/imad/Desktop/KTC AI Project/AI Pricing Board"
git init
git add .
git commit -m "Initial commit - Tobacco Pricing Dashboard"
```

Create a new repository on GitHub and push:

```bash
git remote add origin https://github.com/YOUR_USERNAME/tobacco-pricing-dashboard.git
git branch -M main
git push -u origin main
```

### 2. Login to Render Dashboard

1. Go to https://dashboard.render.com/
2. Login with:
   - Email: it@pharmalinkzz.com
   - Password: L@hore786

### 3. Create New Web Service

1. Click **"New +"** button in the top right
2. Select **"Web Service"**
3. Connect your GitHub repository:
   - Click "Connect account" if not already connected
   - Select your repository: `tobacco-pricing-dashboard`

### 4. Configure the Service

Fill in the following details:

- **Name**: `tobacco-pricing-dashboard`
- **Region**: Choose closest to your users
- **Branch**: `main`
- **Root Directory**: Leave empty
- **Runtime**: `Python 3`
- **Build Command**:
  ```
  pip install -r requirements.txt
  ```
- **Start Command**:
  ```
  streamlit run "enhanced_dashboard_with_alerts copy.py" --server.port=$PORT --server.address=0.0.0.0 --server.headless=true
  ```

### 5. Add Environment Variables

In the **Environment Variables** section, add:

1. **OPENAI_API_KEY**

   - Value: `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`

2. **OPENWEATHERMAP_KEY**

   - Value: `fdb65b20ef3e55d681c05652324d4839`

3. **APP_TITLE**

   - Value: `Tobacco Pricing Analysis Chatbot`

4. **APP_DESCRIPTION**

   - Value: `Interactive chatbot for tobacco pricing data analysis using CrewAI agents`

5. **PYTHON_VERSION**
   - Value: `3.11.0`

### 6. Select Instance Type

- Choose **"Free"** tier or **"Starter"** depending on your needs
- Free tier is sufficient for testing

### 7. Deploy

1. Click **"Create Web Service"**
2. Render will automatically:
   - Clone your repository
   - Install dependencies
   - Start your Streamlit app
3. Wait for deployment to complete (usually 5-10 minutes)

### 8. Access Your App

Once deployed, Render will provide a URL like:

```
https://tobacco-pricing-dashboard.onrender.com
```

Your app will be live and accessible from anywhere!

## Important Files for Deployment

The following files are included for Render deployment:

1. **requirements.txt** - All Python dependencies
2. **render.yaml** - Render configuration (optional, auto-detected)
3. **setup.sh** - Setup script for production
4. **.gitignore** - Excludes sensitive files from git
5. **Formatted_Crop_Data.csv** - Make sure this is included in your repo

## Troubleshooting

### Build Fails

- Check that all dependencies in `requirements.txt` are compatible
- Review build logs in Render dashboard

### App Won't Start

- Verify environment variables are set correctly
- Check that CSV data file is included in repository
- Review deploy logs for errors

### App Crashes

- Check if PORT environment variable is being used correctly
- Verify all required files are in the repository

## Auto-Deploy Setup

Enable auto-deploy for continuous deployment:

1. Go to your service settings in Render
2. Enable "Auto-Deploy" for the main branch
3. Every git push will trigger a new deployment

## Security Notes

⚠️ **Important**: Never commit `config.env` to git! Environment variables should only be set in Render's dashboard.

## Support

For Render-specific issues, visit:

- Documentation: https://render.com/docs
- Support: https://render.com/support

## Cost Estimate

- **Free Tier**: $0/month

  - 750 hours/month
  - App sleeps after inactivity
  - Wakes up on request

- **Starter Tier**: $7/month
  - Always running
  - Better performance
  - No sleep mode
