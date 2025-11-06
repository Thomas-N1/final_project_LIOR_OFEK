"""
Quick test script to verify setup is working
"""
import sys
import os
from dotenv import load_dotenv

# Load environment variables FIRST
load_dotenv()

print("🔍 Testing CrewAI Project Setup...")
print()

# Test 1: Imports
print("1️⃣ Testing imports...")
try:
    import crewai
    from crewai import Agent, Task, Crew
    print("   ✅ CrewAI imports successful")
except Exception as e:
    print(f"   ❌ CrewAI import failed: {e}")
    sys.exit(1)

# Test 2: Agent imports
print("2️⃣ Testing agent imports...")
try:
    from agents.data_analyst_agents import (
        create_data_ingestion_agent,
        create_data_cleaning_agent,
        create_eda_agent,
        create_data_contract_agent
    )
    from agents.data_scientist_agents import (
        create_feature_engineering_agent,
        create_model_training_agent,
        create_model_evaluation_agent,
        create_model_documentation_agent
    )
    print("   ✅ All agent imports successful")
except Exception as e:
    print(f"   ❌ Agent import failed: {e}")
    sys.exit(1)

# Test 3: Create sample agents
print("3️⃣ Testing agent creation...")
try:
    agent1 = create_data_ingestion_agent()
    agent2 = create_feature_engineering_agent()
    print(f"   ✅ Agents created successfully")
    print(f"      - {agent1.role}")
    print(f"      - {agent2.role}")
except Exception as e:
    print(f"   ❌ Agent creation failed: {e}")
    sys.exit(1)

# Test 4: Check data file
print("4️⃣ Checking data file...")
data_files = [
    'data/online_retail.xlsx',
    'data/onlineretail.csv',
    'data/data.csv',
    'data/online_retail.csv'
]

data_found = False
for file_path in data_files:
    if os.path.exists(file_path):
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        print(f"   ✅ Data file found: {file_path} ({size_mb:.1f} MB)")
        data_found = True
        break

if not data_found:
    print("   ⚠️  No data file found (expected for testing)")

# Test 5: Check .env file
print("5️⃣ Checking .env configuration...")
if os.path.exists('.env'):
    with open('.env', 'r') as f:
        content = f.read()
        if 'OPENAI_API_KEY=sk-' in content:
            print("   ✅ .env file exists with API key")
        else:
            print("   ⚠️  .env file exists but API key not configured")
else:
    print("   ⚠️  .env file not found")

# Test 6: Output directory
print("6️⃣ Checking output directory...")
if os.path.exists('outputs'):
    print("   ✅ Outputs directory exists")
else:
    os.makedirs('outputs', exist_ok=True)
    print("   ✅ Outputs directory created")

print()
print("="*50)
print("✅ ALL TESTS PASSED!")
print("="*50)
print()
print("Your setup is working correctly!")
print("You can now run the pipeline:")
print("  - Streamlit UI: ./launch_ui.sh")
print("  - Command Line: python3 main.py")
