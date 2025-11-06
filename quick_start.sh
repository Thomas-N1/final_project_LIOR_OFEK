#!/bin/bash

# Quick Start Script for Retail Churn Prediction CrewAI Project
# This script sets up the environment and runs the complete pipeline

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Print header
echo ""
echo "╔══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                          ║"
echo "║         🛒 RETAIL CUSTOMER CHURN PREDICTION PIPELINE 🤖                 ║"
echo "║                                                                          ║"
echo "║         Quick Start Script                                              ║"
echo "║                                                                          ║"
echo "╚══════════════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Check if running in project directory
print_status "Checking project directory..."
if [ ! -f "main.py" ]; then
    print_error "main.py not found! Please run this script from the project root directory."
    exit 1
fi
print_success "Project directory verified"

# Step 2: Check for data file
print_status "Checking for data file..."
DATA_FOUND=false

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
    print_success "Data file found: $DATA_FILE"
    FILE_SIZE=$(du -h "$DATA_FILE" | cut -f1)
    print_status "File size: $FILE_SIZE"
else
    print_warning "No data file found in data/ directory!"
    print_status "Expected files: online_retail.xlsx, onlineretail.csv, data.csv, or online_retail.csv"
    print_status "Please add your data file to the data/ directory and run again."
    exit 1
fi

# Step 3: Check for .env file
print_status "Checking for .env file..."
if [ ! -f ".env" ]; then
    print_warning ".env file not found!"

    if [ -f ".env.example" ]; then
        print_status "Copying .env.example to .env..."
        cp .env.example .env
        print_warning "Please edit .env and add your OPENAI_API_KEY"
        print_status "Then run this script again."
        exit 1
    else
        print_error ".env.example not found! Cannot create .env file."
        exit 1
    fi
else
    # Check if API key is set
    if grep -q "your_openai_api_key_here" .env || ! grep -q "OPENAI_API_KEY=sk-" .env; then
        print_warning "OPENAI_API_KEY appears to be not set in .env"
        print_status "Please edit .env and add a valid OpenAI API key"
        exit 1
    fi
    print_success ".env file found with API key configured"
fi

# Step 4: Check Python environment
print_status "Checking Python environment..."

# Check if conda environment is active
if [ -n "$CONDA_DEFAULT_ENV" ]; then
    print_success "Conda environment active: $CONDA_DEFAULT_ENV"
elif [ -n "$VIRTUAL_ENV" ]; then
    print_success "Virtual environment active: $VIRTUAL_ENV"
else
    print_warning "No virtual environment detected!"
    print_status "Checking if required packages are installed..."

    if ! python -c "import crewai" 2>/dev/null; then
        print_error "CrewAI not installed!"
        print_status "Please install dependencies:"
        print_status "  Option 1 (conda): conda env create -f environment.yml && conda activate retail_crewai"
        print_status "  Option 2 (pip):   pip install -r requirements.txt"
        exit 1
    fi
fi

# Verify Python version
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
print_status "Python version: $PYTHON_VERSION"

# Step 5: Check required packages
print_status "Verifying required packages..."
REQUIRED_PACKAGES=("crewai" "pandas" "numpy" "sklearn" "plotly" "xgboost")
MISSING_PACKAGES=()

for package in "${REQUIRED_PACKAGES[@]}"; do
    if ! python -c "import $package" 2>/dev/null; then
        MISSING_PACKAGES+=("$package")
    fi
done

if [ ${#MISSING_PACKAGES[@]} -ne 0 ]; then
    print_error "Missing required packages: ${MISSING_PACKAGES[*]}"
    print_status "Installing missing packages..."
    pip install "${MISSING_PACKAGES[@]}"
else
    print_success "All required packages are installed"
fi

# Step 6: Create outputs directory if it doesn't exist
print_status "Preparing outputs directory..."
mkdir -p outputs/clean_data
print_success "Outputs directory ready"

# Step 7: Ask user if they want to continue
echo ""
print_status "Ready to run the pipeline!"
print_status "This will:"
print_status "  1. Run Data Analyst Crew (data cleaning, EDA)"
print_status "  2. Run Data Scientist Crew (feature engineering, model training)"
print_status "  3. Generate all outputs and visualizations"
print_status ""
print_status "Estimated time: 5-10 minutes"
echo ""

read -p "Do you want to continue? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_status "Pipeline cancelled by user"
    exit 0
fi

# Step 8: Run the pipeline
echo ""
print_status "Starting pipeline execution..."
print_status "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

START_TIME=$(date +%s)

# Run main.py
if python main.py; then
    # Success
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    MINUTES=$((DURATION / 60))
    SECONDS=$((DURATION % 60))

    echo ""
    print_status "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    print_success "Pipeline completed successfully! 🎉"
    print_status "Total time: ${MINUTES}m ${SECONDS}s"
    echo ""

    # List outputs
    print_status "Generated Outputs:"
    echo ""

    if [ -f "outputs/clean_data/clean_data.csv" ]; then
        SIZE=$(du -h "outputs/clean_data/clean_data.csv" | cut -f1)
        echo "  ✓ Clean Data: outputs/clean_data/clean_data.csv ($SIZE)"
    fi

    if [ -f "outputs/eda_report.html" ]; then
        SIZE=$(du -h "outputs/eda_report.html" | cut -f1)
        echo "  ✓ EDA Report: outputs/eda_report.html ($SIZE)"
    fi

    if [ -f "outputs/insights.md" ]; then
        SIZE=$(du -h "outputs/insights.md" | cut -f1)
        echo "  ✓ Insights: outputs/insights.md ($SIZE)"
    fi

    if [ -f "outputs/dataset_contract.json" ]; then
        SIZE=$(du -h "outputs/dataset_contract.json" | cut -f1)
        echo "  ✓ Dataset Contract: outputs/dataset_contract.json ($SIZE)"
    fi

    if [ -f "outputs/model.pkl" ]; then
        SIZE=$(du -h "outputs/model.pkl" | cut -f1)
        echo "  ✓ Model: outputs/model.pkl ($SIZE)"
    fi

    if [ -f "outputs/model_card.md" ]; then
        SIZE=$(du -h "outputs/model_card.md" | cut -f1)
        echo "  ✓ Model Card: outputs/model_card.md ($SIZE)"
    fi

    if [ -f "outputs/confusion_matrix.png" ]; then
        echo "  ✓ Confusion Matrix: outputs/confusion_matrix.png"
    fi

    if [ -f "outputs/roc_curve.png" ]; then
        echo "  ✓ ROC Curve: outputs/roc_curve.png"
    fi

    if [ -f "outputs/feature_importance.png" ]; then
        echo "  ✓ Feature Importance: outputs/feature_importance.png"
    fi

    echo ""
    print_status "Next Steps:"
    echo "  1. Open outputs/eda_report.html in your browser"
    echo "  2. Review outputs/insights.md for business insights"
    echo "  3. Check outputs/model_card.md for model details"
    echo "  4. Use outputs/model.pkl for predictions"
    echo ""

    # Offer to open EDA report
    if [ -f "outputs/eda_report.html" ]; then
        read -p "Would you like to open the EDA report in your browser? (y/n) " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            if command -v open &> /dev/null; then
                open outputs/eda_report.html
            elif command -v xdg-open &> /dev/null; then
                xdg-open outputs/eda_report.html
            else
                print_status "Please open outputs/eda_report.html manually"
            fi
        fi
    fi

else
    # Failure
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))

    echo ""
    print_status "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    print_error "Pipeline failed! ❌"
    print_status "Time elapsed: ${DURATION}s"
    echo ""
    print_status "Troubleshooting tips:"
    echo "  1. Check error messages above"
    echo "  2. Verify OPENAI_API_KEY is correct"
    echo "  3. Ensure data file is properly formatted"
    echo "  4. Check that all dependencies are installed"
    echo "  5. Review README.md for detailed troubleshooting"
    echo ""
    exit 1
fi

print_success "Done! 🚀"
echo ""
