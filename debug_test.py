"""
Comprehensive debugging and testing script
Tests all components before running the full pipeline
"""
import os
import sys
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

print("="*80)
print("🔍 COMPREHENSIVE DEBUGGING & TESTING")
print("="*80)

# Test 1: Data Loading with Encoding
print("\n1️⃣ Testing Data Loading with Different Encodings...")
data_path = "data/onlineretail.csv"

if not os.path.exists(data_path):
    print("   ❌ Data file not found!")
    sys.exit(1)

df = None
for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
    try:
        df = pd.read_csv(data_path, encoding=encoding, nrows=100)
        print(f"   ✅ Successfully loaded with {encoding} encoding")
        print(f"   Sample rows: {len(df)}")
        print(f"   Columns: {list(df.columns)}")
        break
    except Exception as e:
        print(f"   ⚠️  Failed with {encoding}: {str(e)[:50]}")
        continue

if df is None:
    print("   ❌ Could not load data with any encoding!")
    sys.exit(1)

# Test 2: Full Data Load
print("\n2️⃣ Testing Full Data Load...")
try:
    for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
        try:
            df_full = pd.read_csv(data_path, encoding=encoding)
            print(f"   ✅ Full data loaded with {encoding}")
            print(f"   Total rows: {len(df_full):,}")
            print(f"   Total columns: {len(df_full.columns)}")
            print(f"   Memory: {df_full.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB")
            break
        except:
            continue
except Exception as e:
    print(f"   ❌ Error loading full data: {e}")
    sys.exit(1)

# Test 3: Import Data Analyst Crew
print("\n3️⃣ Testing Data Analyst Crew Import...")
try:
    from crews.data_analyst_crew import DataAnalystCrew
    print("   ✅ DataAnalystCrew imported successfully")
except Exception as e:
    print(f"   ❌ Failed to import DataAnalystCrew: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Import Data Scientist Crew
print("\n4️⃣ Testing Data Scientist Crew Import...")
try:
    from crews.data_scientist_crew import DataScientistCrew
    print("   ✅ DataScientistCrew imported successfully")
except Exception as e:
    print(f"   ❌ Failed to import DataScientistCrew: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Test Data Analyst Crew Initialization
print("\n5️⃣ Testing Data Analyst Crew Initialization...")
try:
    analyst_crew = DataAnalystCrew(
        data_path=data_path,
        output_dir="outputs"
    )
    print("   ✅ DataAnalystCrew initialized successfully")
except Exception as e:
    print(f"   ❌ Failed to initialize DataAnalystCrew: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Test Data Cleaning Function
print("\n6️⃣ Testing Data Cleaning Function...")
try:
    # Try to perform data cleaning
    analyst_crew._perform_data_cleaning()
    print("   ✅ Data cleaning completed successfully")

    # Check if file was created
    clean_data_path = Path("outputs/clean_data/clean_data.csv")
    if clean_data_path.exists():
        size = os.path.getsize(clean_data_path) / 1024 / 1024
        print(f"   ✅ Clean data file created: {size:.1f} MB")
    else:
        print("   ⚠️  Clean data file not found")

except Exception as e:
    print(f"   ❌ Data cleaning failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 7: Test Agent Creation
print("\n7️⃣ Testing Agent Creation...")
try:
    from agents.data_analyst_agents import (
        create_data_ingestion_agent,
        create_data_cleaning_agent,
        create_eda_agent,
        create_data_contract_agent
    )

    agent1 = create_data_ingestion_agent()
    agent2 = create_data_cleaning_agent()
    agent3 = create_eda_agent()
    agent4 = create_data_contract_agent()

    print("   ✅ All 4 Data Analyst agents created successfully")
    print(f"      - {agent1.role}")
    print(f"      - {agent2.role}")
    print(f"      - {agent3.role}")
    print(f"      - {agent4.role}")
except Exception as e:
    print(f"   ❌ Agent creation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 8: Test Data Scientist Agents
print("\n8️⃣ Testing Data Scientist Agents...")
try:
    from agents.data_scientist_agents import (
        create_feature_engineering_agent,
        create_model_training_agent,
        create_model_evaluation_agent,
        create_model_documentation_agent
    )

    agent1 = create_feature_engineering_agent()
    agent2 = create_model_training_agent()
    agent3 = create_model_evaluation_agent()
    agent4 = create_model_documentation_agent()

    print("   ✅ All 4 Data Scientist agents created successfully")
    print(f"      - {agent1.role}")
    print(f"      - {agent2.role}")
    print(f"      - {agent3.role}")
    print(f"      - {agent4.role}")
except Exception as e:
    print(f"   ❌ Data Scientist agent creation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 9: Check API Key
print("\n9️⃣ Testing API Key...")
api_key = os.getenv('OPENAI_API_KEY')
if api_key and api_key.startswith('sk-'):
    print(f"   ✅ API key configured: {api_key[:20]}...")
else:
    print("   ❌ API key not properly configured")
    sys.exit(1)

# Test 10: Check Output Directory
print("\n🔟 Checking Output Directory...")
output_dir = Path("outputs")
if output_dir.exists():
    print("   ✅ Output directory exists")
    # List contents
    files = list(output_dir.rglob("*"))
    if files:
        print(f"   📁 Contains {len(files)} items")
else:
    print("   ⚠️  Output directory doesn't exist, creating...")
    output_dir.mkdir(parents=True, exist_ok=True)
    print("   ✅ Output directory created")

print("\n" + "="*80)
print("✅ ALL DEBUG TESTS PASSED!")
print("="*80)
print("\n✨ System is ready to run the full pipeline!")
print("\nNext steps:")
print("  1. Run the pipeline: python3 run_pipeline.py")
print("  2. Or use Streamlit: ./launch_ui.sh")
print("\n" + "="*80)
