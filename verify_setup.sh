#!/bin/bash

# Setup Verification Script

echo "🔍 Verifying Project Setup..."
echo ""

# Check 1: .env file
if [ -f ".env" ]; then
    echo "✅ .env file exists"

    if grep -q "OPENAI_API_KEY=sk-" .env; then
        echo "✅ OpenAI API key appears to be configured"
    else
        echo "❌ OpenAI API key NOT configured in .env"
        echo "   Please edit .env and add your API key"
    fi
else
    echo "❌ .env file NOT found"
    echo "   Run: cp .env.example .env"
    echo "   Then edit .env and add your API key"
fi

echo ""

# Check 2: Data file
DATA_FOUND=false
DATA_FILE=""

if [ -f "data/online_retail.xlsx" ]; then
    DATA_FILE="data/online_retail.xlsx"
    DATA_FOUND=true
elif [ -f "data/onlineretail.csv" ]; then
    DATA_FILE="data/onlineretail.csv"
    DATA_FOUND=true
elif [ -f "data/data.csv" ]; then
    DATA_FILE="data/data.csv"
    DATA_FOUND=true
elif [ -f "data/online_retail.csv" ]; then
    DATA_FILE="data/online_retail.csv"
    DATA_FOUND=true
fi

if [ "$DATA_FOUND" = true ]; then
    echo "✅ Data file found: $DATA_FILE"
    FILE_SIZE=$(du -h "$DATA_FILE" | cut -f1)
    echo "   Size: $FILE_SIZE"
else
    echo "❌ No data file found in data/ directory"
    echo "   Please add one of these files to data/:"
    echo "   - online_retail.xlsx"
    echo "   - onlineretail.csv"
    echo "   - data.csv"
fi

echo ""

# Check 3: Python packages
echo "Checking Python packages..."

if command -v python3 &> /dev/null; then
    echo "✅ Python 3 installed"

    if python3 -c "import crewai" 2>/dev/null; then
        echo "✅ CrewAI installed"
    else
        echo "❌ CrewAI NOT installed"
        echo "   Run: pip install -r requirements.txt"
    fi

    if python3 -c "import pandas" 2>/dev/null; then
        echo "✅ Pandas installed"
    else
        echo "❌ Pandas NOT installed"
        echo "   Run: pip install -r requirements.txt"
    fi
else
    echo "❌ Python 3 NOT found"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -f ".env" ] && grep -q "OPENAI_API_KEY=sk-" .env && [ "$DATA_FOUND" = true ]; then
    echo "✅ Setup looks good! Ready to run:"
    echo "   ./quick_start.sh"
else
    echo "⚠️  Please fix the issues above before running"
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
