# 🛒 Retail Customer Churn Prediction - CrewAI Flow Project

A production-ready CrewAI Flow project that orchestrates multiple AI agents to predict customer churn from retail transaction data. Built for university final project demonstration.

## 📋 Table of Contents
- [Project Overview](#-project-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Outputs](#-outputs)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

## 🎯 Project Overview

This project uses **CrewAI Flow** to orchestrate two specialized crews of AI agents:

1. **Data Analyst Crew**: Handles data ingestion, cleaning, and exploratory data analysis
2. **Data Scientist Crew**: Performs feature engineering, model training, and evaluation

The goal is to predict which customers are likely to churn (stop purchasing) based on their transaction history from the Online Retail Dataset.

### Why This Project?

- ✅ Demonstrates advanced CrewAI Flow orchestration
- ✅ Shows proper data handoff between crews with validation
- ✅ Implements production-ready ML pipeline
- ✅ Includes comprehensive documentation and model cards
- ✅ Generates beautiful visualizations and reports
- ✅ Follows MLOps best practices

## ✨ Features

### Data Processing
- Automated data loading (CSV and Excel support)
- Intelligent data cleaning with multiple quality checks
- Missing value handling and outlier detection
- Duplicate removal and data type validation

### Exploratory Data Analysis
- Interactive HTML reports with Plotly visualizations
- Temporal analysis (sales trends, seasonality)
- Customer behavior analysis
- Product and geographic performance analysis
- Business insights generation

### Machine Learning
- RFM (Recency, Frequency, Monetary) feature engineering
- Behavioral feature creation (purchase patterns, basket analysis)
- Multiple model training (Logistic Regression, Random Forest, XGBoost)
- Automatic model selection based on ROC-AUC
- Comprehensive model evaluation with visualizations

### Orchestration
- CrewAI Flow-based pipeline with proper state management
- Validation at each step (data, handoffs, outputs)
- Error handling and graceful failure
- Progress logging and status updates

### Documentation
- Detailed model cards following industry standards
- Dataset contracts for team handoffs
- Business insights and recommendations
- Complete code documentation

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    RetailChurnPredictionFlow                     │
│                         (Main Orchestrator)                      │
└─────────────────────────────────────────────────────────────────┘
                               │
                    ┌──────────┴──────────┐
                    ▼                     ▼
        ┌────────────────────┐  ┌────────────────────┐
        │  Data Analyst Crew │  │ Data Scientist Crew │
        └────────────────────┘  └────────────────────┘
                 │                        │
        ┌────────┴────────┐      ┌───────┴────────┐
        ▼                 ▼      ▼                ▼
    [Agents]          [Tasks]  [Agents]       [Tasks]
    - Ingestion       - Load   - Feature Eng  - Engineer
    - Cleaning        - Clean  - Training     - Train
    - EDA             - EDA    - Evaluation   - Evaluate
    - Contract        - Contract - Documentation - Document
```

### Crew 1: Data Analyst Crew

**Agents:**
1. **Data Engineer** - Loads and validates raw data
2. **Data Quality Specialist** - Cleans and preprocesses data
3. **Business Intelligence Analyst** - Performs EDA and generates insights
4. **Data Governance Specialist** - Creates dataset contract

**Outputs:**
- `clean_data.csv` - Cleaned dataset
- `eda_report.html` - Interactive EDA report
- `insights.md` - Business insights
- `dataset_contract.json` - Data contract for handoff

### Crew 2: Data Scientist Crew

**Agents:**
1. **ML Engineer** - Engineers features for prediction
2. **Data Scientist** - Trains and tunes models
3. **MLOps Specialist** - Evaluates model performance
4. **ML Documentation Specialist** - Creates model card

**Outputs:**
- `model.pkl` - Trained model
- `model_card.md` - Comprehensive model documentation
- `confusion_matrix.png` - Confusion matrix visualization
- `roc_curve.png` - ROC curve
- `feature_importance.png` - Feature importance plot

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- Conda (recommended) or pip
- OpenAI API key
- 2GB+ free disk space

### Option 1: Conda Environment (Recommended)

```bash
# Clone or navigate to project directory
cd retail_crewai_project

# Create conda environment
conda env create -f environment.yml

# Activate environment
conda activate retail_crewai
```

### Option 2: Pip Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configure API Key

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_key_here
```

### Add Your Data

Place your retail dataset in the `data/` directory with one of these names:
- `online_retail.xlsx`
- `data.csv`
- `online_retail.csv`

The dataset should have these columns:
- InvoiceNo
- StockCode
- Description
- Quantity
- InvoiceDate
- UnitPrice
- CustomerID
- Country

## ⚡ Quick Start

### Method 1: Use the Quick Start Script

```bash
# Make script executable
chmod +x quick_start.sh

# Run the pipeline
./quick_start.sh
```

### Method 2: Manual Execution

```bash
# Ensure environment is activated
conda activate retail_crewai

# Run the main pipeline
python main.py
```

### Expected Runtime

- **Full pipeline**: 5-10 minutes (depending on data size and API response times)
- **Data Analyst Crew**: 3-5 minutes
- **Data Scientist Crew**: 2-4 minutes

## 📁 Project Structure

```
retail_crewai_project/
├── main.py                    # Main Flow orchestrator
├── environment.yml            # Conda environment
├── requirements.txt           # Pip requirements
├── .env.example              # Environment variables template
├── README.md                 # This file
├── quick_start.sh            # Quick start script
│
├── data/                     # Raw data directory
│   └── (place your data files here)
│
├── agents/                   # Agent definitions
│   ├── __init__.py
│   ├── data_analyst_agents.py
│   └── data_scientist_agents.py
│
├── tasks/                    # Task definitions
│   ├── __init__.py
│   ├── data_analyst_tasks.py
│   └── data_scientist_tasks.py
│
├── crews/                    # Crew implementations
│   ├── __init__.py
│   ├── data_analyst_crew.py
│   └── data_scientist_crew.py
│
├── tools/                    # Custom CrewAI tools
│   ├── __init__.py
│   └── custom_tools.py
│
├── utils/                    # Utility functions
│   ├── __init__.py
│   └── validators.py
│
└── outputs/                  # Generated outputs
    ├── clean_data/
    │   └── clean_data.csv
    ├── eda_report.html
    ├── insights.md
    ├── dataset_contract.json
    ├── model.pkl
    ├── model_card.md
    ├── confusion_matrix.png
    ├── roc_curve.png
    └── feature_importance.png
```

## 🔄 How It Works

### Flow Execution Steps

1. **Initialization**
   - Load environment variables
   - Validate OpenAI API key
   - Check project configuration

2. **Input Validation**
   - Verify data file exists
   - Check file format and size
   - Validate data structure

3. **Data Analyst Crew Execution**
   - **Ingestion**: Load and validate raw data
   - **Cleaning**: Handle missing values, duplicates, outliers
   - **EDA**: Generate statistics and visualizations
   - **Contract**: Create dataset contract for handoff

4. **Handoff Validation**
   - Verify all Data Analyst outputs exist
   - Validate dataset contract
   - Check data quality metrics
   - Ensure data is ready for ML

5. **Data Scientist Crew Execution**
   - **Feature Engineering**: Create RFM and behavioral features
   - **Training**: Train multiple models, select best
   - **Evaluation**: Calculate metrics, create visualizations
   - **Documentation**: Generate model card

6. **Final Validation**
   - Verify all model outputs exist
   - Validate model performance
   - Check all visualizations generated

7. **Completion**
   - Print summary
   - Display key metrics
   - Provide next steps

### Agent Collaboration

Agents work autonomously but follow a structured task flow:

```
Data Ingestion Agent
        ↓ (raw data)
Data Cleaning Agent
        ↓ (clean data)
EDA Agent + Contract Agent
        ↓ (clean data + contract)
Feature Engineering Agent
        ↓ (features)
Model Training Agent
        ↓ (trained model)
Model Evaluation Agent + Documentation Agent
        ↓ (model + metrics + docs)
Final Outputs
```

## 📊 Outputs

### Data Analyst Crew Outputs

1. **clean_data.csv**
   - Cleaned retail dataset
   - No missing critical values
   - No duplicates
   - Proper data types

2. **eda_report.html**
   - Interactive visualizations
   - Sales trends over time
   - Top products and countries
   - Customer behavior analysis

3. **insights.md**
   - 3-5 key business insights
   - Patterns discovered in data
   - Recommendations for modeling

4. **dataset_contract.json**
   - Schema information
   - Data quality metrics
   - Statistical summary
   - Metadata for handoff

### Data Scientist Crew Outputs

1. **model.pkl**
   - Trained churn prediction model
   - Serialized with joblib
   - Ready for deployment

2. **model_card.md**
   - Model overview and purpose
   - Training details
   - Performance metrics
   - Limitations and biases
   - Deployment recommendations

3. **confusion_matrix.png**
   - Visual confusion matrix
   - True/false positives and negatives

4. **roc_curve.png**
   - ROC curve visualization
   - AUC score displayed

5. **feature_importance.png**
   - Top 10 important features
   - Helps interpret model decisions

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# Required
OPENAI_API_KEY=your_openai_api_key

# Optional
OPENAI_MODEL_NAME=gpt-4-turbo-preview  # Model to use for agents
PROJECT_ROOT=.                          # Project root directory
DATA_DIR=./data                         # Data directory
OUTPUTS_DIR=./outputs                   # Outputs directory
RANDOM_SEED=42                          # Random seed for reproducibility
```

### Customization

You can customize various aspects:

#### Change Model Parameters

Edit `crews/data_scientist_crew.py`:
```python
# Adjust model hyperparameters
'Random Forest': RandomForestClassifier(
    n_estimators=200,  # Increase trees
    max_depth=15,      # Adjust depth
    random_state=42
)
```

#### Change Churn Definition

Edit `crews/data_scientist_crew.py` in `_engineer_features()`:
```python
# Change churn threshold
churn_threshold_days = 120  # From 90 to 120 days
```

#### Add More Agents

1. Create new agent in `agents/`
2. Add corresponding task in `tasks/`
3. Update crew in `crews/`

## 🐛 Troubleshooting

### Common Issues

**1. "OPENAI_API_KEY not found"**
```bash
# Solution: Set API key in .env file
echo "OPENAI_API_KEY=your_key_here" > .env
```

**2. "No data file found"**
```bash
# Solution: Place data file in data/ directory
cp /path/to/online_retail.xlsx data/
```

**3. "ModuleNotFoundError: No module named 'crewai'"**
```bash
# Solution: Install dependencies
pip install -r requirements.txt
# OR
conda env create -f environment.yml
```

**4. "Memory Error" during execution**
```bash
# Solution: Reduce data size or increase memory
# You can sample the data first:
import pandas as pd
df = pd.read_excel('data/online_retail.xlsx')
df.sample(50000).to_csv('data/data.csv', index=False)
```

**5. Model training is too slow**
```bash
# Solution: Reduce model complexity
# Edit crews/data_scientist_crew.py:
# Reduce n_estimators, max_depth, or use fewer models
```

### Getting Help

If you encounter issues:
1. Check error messages carefully
2. Review the logs printed during execution
3. Ensure all dependencies are installed correctly
4. Verify your data file format matches requirements
5. Check that you have sufficient disk space (2GB+)

## 🎓 Educational Value

This project demonstrates:

1. **CrewAI Flow**: Advanced orchestration with state management
2. **Multi-Agent Collaboration**: Agents working towards common goal
3. **Data Handoff Validation**: Ensuring data quality between stages
4. **MLOps Practices**: Model cards, versioning, monitoring
5. **Software Engineering**: Clean code, documentation, error handling
6. **Business Understanding**: Translating data to business insights

## 📈 Results Summary

### Expected Model Performance

With the Online Retail Dataset, you should see:

- **Accuracy**: 75-85%
- **Precision**: 70-80%
- **Recall**: 65-75%
- **ROC-AUC**: 0.80-0.90

### Key Insights

You'll discover:
- RFM features are most predictive
- Recency is the strongest churn indicator
- UK customers have different patterns
- Purchase frequency matters more than basket size

## 🔮 Future Improvements

Potential enhancements:
- [ ] Add more ML algorithms (LightGBM, CatBoost)
- [ ] Implement hyperparameter tuning with Optuna
- [ ] Add time-series features (trends, seasonality)
- [ ] Create API endpoint for predictions
- [ ] Add monitoring dashboard
- [ ] Implement A/B testing framework
- [ ] Add explainability (SHAP values)

## 📝 License

This project is created for educational purposes as a university final project.

## 🙏 Acknowledgments

- **CrewAI**: For the amazing multi-agent framework
- **OpenAI**: For GPT models powering the agents
- **Kaggle/UCI**: For the Online Retail Dataset
- **University**: For the opportunity to build this project

## 📧 Contact

For questions or issues related to this project, please refer to the documentation or reach out to your instructor.

---

**Built with ❤️ using CrewAI**

*Last Updated: 2024*
