#!/bin/bash

# Set OpenAI as primary LLM service
export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
export USE_BEDROCK="false"

echo "✅ OpenAI configured as primary LLM service"
echo "⚠️ Please replace the OPENAI_API_KEY with your actual key"
echo ""
echo "To use this setup:"
echo "source setup_openai.sh"
echo "uvicorn main:app --host 0.0.0.0 --port 8000 --reload" 