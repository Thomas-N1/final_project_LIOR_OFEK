# 🚀 Quick Setup Guide

## Step 1: API Key Configuration

### Create .env file:
```bash
cp .env.example .env
```

### Edit .env and add your API key:
```bash
# Open the file
nano .env

# Change this line:
OPENAI_API_KEY=your_openai_api_key_here

# To your actual key (starts with sk-):
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx

# Save: Ctrl+X, then Y, then Enter
```

**Get your API key from:** https://platform.openai.com/api-keys

---

## Step 2: Add Your Data File

### Supported filenames (any of these will work):
- ✅ `online_retail.xlsx`
- ✅ `onlineretail.csv` ← **YOUR FILE WORKS!**
- ✅ `data.csv`
- ✅ `online_retail.csv`
- ✅ `Online Retail.xlsx`

### Place your file in the data directory:
```bash
# If your file is named onlineretail.csv:
cp /path/to/onlineretail.csv data/

# The system will automatically find it!
```

---

## Step 3: Verify Setup

```bash
# Run verification script
./verify_setup.sh
```

This will check:
- ✅ .env file exists
- ✅ API key is configured
- ✅ Data file is present
- ✅ Python packages installed

---

## Step 4: Run the Pipeline

### Option A: Automated (Recommended)
```bash
./quick_start.sh
```

### Option B: Manual
```bash
python main.py
```

---

## Expected Runtime

- **Full pipeline**: 5-10 minutes
- **Data Analyst Crew**: 3-5 minutes
- **Data Scientist Crew**: 2-4 minutes

---

## Outputs You'll Get

After successful run, check `outputs/` directory:

1. ✅ `clean_data/clean_data.csv` - Cleaned dataset
2. ✅ `eda_report.html` - Interactive EDA (open in browser!)
3. ✅ `insights.md` - Business insights
4. ✅ `dataset_contract.json` - Data contract
5. ✅ `model.pkl` - Trained model
6. ✅ `model_card.md` - Model documentation
7. ✅ `confusion_matrix.png` - Confusion matrix
8. ✅ `roc_curve.png` - ROC curve
9. ✅ `feature_importance.png` - Feature importance

---

## Troubleshooting

### "No data file found"
→ Make sure your file is in the `data/` directory
→ Check the filename matches one of the supported names

### "OPENAI_API_KEY not found"
→ Make sure you created `.env` file (copy from `.env.example`)
→ Check that your API key starts with `sk-`

### "ModuleNotFoundError"
→ Install dependencies: `pip install -r requirements.txt`

---

## Quick Commands Reference

```bash
# Verify setup
./verify_setup.sh

# Run pipeline (automated)
./quick_start.sh

# Run pipeline (manual)
python main.py

# Install dependencies
pip install -r requirements.txt

# Or with conda
conda env create -f environment.yml
conda activate retail_crewai
```

---

**Need help?** Check the main README.md for detailed documentation.
