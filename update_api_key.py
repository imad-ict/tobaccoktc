#!/usr/bin/env python3
"""
Simple script to update OpenAI API key in config.env file.
"""

import os
import sys

def update_api_key():
    """Update the OpenAI API key in config.env file."""
    print("🔑 OpenAI API Key Update Tool")
    print("=" * 40)
    print()
    
    # Check if config.env exists
    if not os.path.exists("config.env"):
        print("❌ config.env file not found!")
        return
    
    print("📋 Instructions:")
    print("1. Go to: https://platform.openai.com/account/api-keys")
    print("2. Create a new API key or copy an existing one")
    print("3. Paste it below (input will be hidden for security)")
    print()
    
    # Get API key from user
    try:
        import getpass
        api_key = getpass.getpass("🔑 Enter your OpenAI API key: ").strip()
    except ImportError:
        # Fallback if getpass is not available
        api_key = input("🔑 Enter your OpenAI API key: ").strip()
    
    if not api_key:
        print("❌ No API key provided. Exiting...")
        return
    
    if not api_key.startswith("sk-"):
        print("⚠️  Warning: OpenAI API keys usually start with 'sk-'")
        confirm = input("Continue anyway? (y/N): ").strip().lower()
        if confirm != 'y':
            print("Operation cancelled.")
            return
    
    # Read current config
    try:
        with open("config.env", "r") as f:
            lines = f.readlines()
        
        # Update the API key line
        updated_lines = []
        key_updated = False
        
        for line in lines:
            if line.strip().startswith("OPENAI_API_KEY="):
                updated_lines.append(f"OPENAI_API_KEY={api_key}\n")
                key_updated = True
            else:
                updated_lines.append(line)
        
        # If key line wasn't found, add it
        if not key_updated:
            updated_lines.append(f"\nOPENAI_API_KEY={api_key}\n")
        
        # Write back to file
        with open("config.env", "w") as f:
            f.writelines(updated_lines)
        
        print("✅ API key updated successfully!")
        print("📁 Updated config.env file")
        print()
        print("🚀 You can now restart your Streamlit app:")
        print("   streamlit run main_app.py")
        
    except Exception as e:
        print(f"❌ Error updating config file: {e}")

if __name__ == "__main__":
    update_api_key() 