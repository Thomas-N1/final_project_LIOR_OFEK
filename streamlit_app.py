"""
Streamlit Web Interface for Retail Churn Prediction Pipeline
Beautiful, interactive dashboard for running and visualizing the CrewAI Flow
"""
import streamlit as st
import os
import sys
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime
import time
import subprocess
from PIL import Image

# Page configuration
st.set_page_config(
    page_title="Retail Churn Prediction - CrewAI",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        padding: 1rem;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        border-radius: 0.5rem;
    }
    .stButton>button:hover {
        background-color: #145a8d;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'pipeline_running' not in st.session_state:
    st.session_state.pipeline_running = False
if 'pipeline_complete' not in st.session_state:
    st.session_state.pipeline_complete = False
if 'current_step' not in st.session_state:
    st.session_state.current_step = None

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / 'data'
OUTPUT_DIR = PROJECT_ROOT / 'outputs'
ENV_FILE = PROJECT_ROOT / '.env'


def check_setup_status():
    """Check if the project is properly set up."""
    status = {
        'env_file': ENV_FILE.exists(),
        'api_key': False,
        'data_file': False,
        'data_file_path': None,
        'dependencies': True
    }

    # Check API key
    if status['env_file']:
        try:
            with open(ENV_FILE, 'r') as f:
                content = f.read()
                if 'OPENAI_API_KEY=sk-' in content:
                    status['api_key'] = True
        except:
            pass

    # Check data file
    possible_files = [
        'online_retail.xlsx',
        'onlineretail.csv',
        'data.csv',
        'online_retail.csv',
        'OnlineRetail.csv'
    ]

    for filename in possible_files:
        file_path = DATA_DIR / filename
        if file_path.exists():
            status['data_file'] = True
            status['data_file_path'] = str(file_path)
            break

    return status


def show_header():
    """Display the main header."""
    st.markdown('<div class="main-header">🛒 Retail Churn Prediction</div>', unsafe_allow_html=True)
    st.markdown('### Powered by CrewAI Flow - AI Agents Working Together')
    st.markdown('---')


def page_home():
    """Home page with overview and status."""
    show_header()

    # Check setup status
    status = check_setup_status()

    # Overview section
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("## 📊 Project Overview")
        st.markdown("""
        This project uses **CrewAI Flow** to orchestrate multiple AI agents that work together to:

        1. **📈 Data Analyst Crew** - Clean data and perform exploratory analysis
        2. **🤖 Data Scientist Crew** - Build ML models to predict customer churn

        **What you'll get:**
        - Interactive EDA reports with visualizations
        - Business insights and recommendations
        - Trained churn prediction model
        - Model performance metrics and visualizations
        - Comprehensive documentation
        """)

    with col2:
        st.markdown("## 🎯 Quick Stats")
        st.metric("Agents", "8", help="4 per crew")
        st.metric("Tasks", "8+", help="Automated tasks")
        st.metric("Expected Runtime", "5-10 min", help="Total pipeline time")

    # Setup status
    st.markdown("## ⚙️ Setup Status")

    col1, col2, col3 = st.columns(3)

    with col1:
        if status['env_file']:
            st.success("✅ .env file exists")
        else:
            st.error("❌ .env file missing")

    with col2:
        if status['api_key']:
            st.success("✅ API key configured")
        else:
            st.warning("⚠️ API key not set")

    with col3:
        if status['data_file']:
            st.success("✅ Data file found")
            file_size = os.path.getsize(status['data_file_path']) / (1024 * 1024)
            st.caption(f"Size: {file_size:.1f} MB")
        else:
            st.error("❌ No data file")

    # Check if ready to run
    all_ready = all([status['env_file'], status['api_key'], status['data_file']])

    if all_ready:
        st.markdown('<div class="success-box"><b>✅ All checks passed!</b> You\'re ready to run the pipeline.</div>', unsafe_allow_html=True)
        st.info("👉 Go to the **Run Pipeline** page to start!")
    else:
        st.markdown('<div class="warning-box"><b>⚠️ Setup incomplete.</b> Please configure the missing items.</div>', unsafe_allow_html=True)
        st.info("👉 Go to the **Configuration** page to complete setup.")

    # Architecture diagram
    st.markdown("## 🏗️ System Architecture")
    st.markdown("""
    ```
    ┌─────────────────────────────────────────┐
    │    Streamlit Web Interface (You!)      │
    └──────────────┬──────────────────────────┘
                   │
    ┌──────────────▼──────────────────────────┐
    │   RetailChurnPredictionFlow (Main)     │
    └──────────────┬──────────────────────────┘
                   │
         ┌─────────┴─────────┐
         ▼                   ▼
    ┌────────────┐      ┌────────────┐
    │ Data       │      │ Data       │
    │ Analyst    │─────>│ Scientist  │
    │ Crew       │      │ Crew       │
    └────────────┘      └────────────┘
         │                   │
         ▼                   ▼
    Clean Data          Trained Model
    + EDA Reports       + Metrics
    ```
    """)


def page_configuration():
    """Configuration page for API key and settings."""
    show_header()
    st.markdown("## ⚙️ Configuration")

    status = check_setup_status()

    # API Key Configuration
    st.markdown("### 🔑 OpenAI API Key")

    if status['api_key']:
        st.success("✅ API key is configured")
        st.caption("Your API key is set in the .env file")

        if st.button("Update API Key"):
            st.info("To update your API key, edit the `.env` file in the project root directory.")
    else:
        st.warning("⚠️ API key not configured")

        api_key = st.text_input("Enter your OpenAI API Key", type="password",
                               help="Get your API key from https://platform.openai.com/api-keys")

        if st.button("Save API Key"):
            if api_key.startswith('sk-'):
                try:
                    # Update .env file
                    env_content = f"""# OpenAI API Configuration
OPENAI_API_KEY={api_key}

# Model Configuration (Optional)
OPENAI_MODEL_NAME=gpt-4-turbo-preview

# Project Configuration
PROJECT_ROOT=.
DATA_DIR=./data
OUTPUTS_DIR=./outputs
RANDOM_SEED=42
"""
                    with open(ENV_FILE, 'w') as f:
                        f.write(env_content)

                    st.success("✅ API key saved successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error saving API key: {str(e)}")
            else:
                st.error("Invalid API key format. It should start with 'sk-'")

    st.markdown("---")

    # Data File Status
    st.markdown("### 📁 Data File")

    if status['data_file']:
        st.success(f"✅ Data file found: `{Path(status['data_file_path']).name}`")

        file_size = os.path.getsize(status['data_file_path']) / (1024 * 1024)
        st.caption(f"Size: {file_size:.1f} MB")

        # Show preview
        if st.checkbox("Show data preview"):
            try:
                if status['data_file_path'].endswith('.csv'):
                    df = pd.read_csv(status['data_file_path'], nrows=5)
                else:
                    df = pd.read_excel(status['data_file_path'], nrows=5)

                st.dataframe(df)
                st.caption(f"Showing first 5 rows")
            except Exception as e:
                st.error(f"Error loading data preview: {str(e)}")
    else:
        st.warning("⚠️ No data file found")
        st.markdown("""
        **Supported filenames:**
        - `online_retail.xlsx`
        - `onlineretail.csv`
        - `data.csv`
        - `online_retail.csv`

        **To add your data:**
        1. Place your file in the `data/` directory
        2. Refresh this page
        """)

    st.markdown("---")

    # Project Settings
    st.markdown("### 🎛️ Pipeline Settings")

    col1, col2 = st.columns(2)

    with col1:
        st.text_input("Model Name", value="gpt-4-turbo-preview", disabled=True,
                     help="AI model used for agents")

    with col2:
        st.number_input("Random Seed", value=42, disabled=True,
                       help="For reproducibility")

    st.caption("Advanced settings can be modified in the .env file")


def page_run_pipeline():
    """Page for running the pipeline with real-time progress."""
    show_header()
    st.markdown("## 🚀 Run Pipeline")

    status = check_setup_status()

    # Check if ready to run
    if not all([status['env_file'], status['api_key'], status['data_file']]):
        st.error("❌ Setup incomplete. Please complete configuration first.")
        st.info("👉 Go to the **Configuration** page to finish setup.")
        return

    # Pipeline controls
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if not st.session_state.pipeline_running:
            if st.button("▶️ Start Pipeline", type="primary"):
                st.session_state.pipeline_running = True
                st.session_state.pipeline_complete = False
                st.session_state.current_step = "Starting..."
                st.rerun()

    with col2:
        if st.session_state.pipeline_running:
            if st.button("⏹️ Stop Pipeline"):
                st.session_state.pipeline_running = False
                st.warning("Pipeline stopped by user")

    with col3:
        if st.session_state.pipeline_complete:
            if st.button("🔄 Run Again"):
                st.session_state.pipeline_complete = False
                st.session_state.pipeline_running = False

    st.markdown("---")

    # Show pipeline execution
    if st.session_state.pipeline_running:
        st.markdown("### 🔄 Pipeline Running...")

        progress_bar = st.progress(0)
        status_text = st.empty()

        # Create placeholder for logs
        log_container = st.expander("📋 Execution Logs", expanded=True)

        with log_container:
            log_placeholder = st.empty()

        try:
            # Run the pipeline
            import subprocess

            log_output = []

            process = subprocess.Popen(
                ['python3', 'run_pipeline.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=PROJECT_ROOT
            )

            step_progress = {
                'Validating': 10,
                'Data Analyst': 50,
                'Data Scientist': 90,
                'Completed': 100
            }

            current_progress = 0

            for line in process.stdout:
                log_output.append(line.strip())

                # Update progress based on keywords
                for keyword, progress in step_progress.items():
                    if keyword.lower() in line.lower():
                        current_progress = progress
                        status_text.text(f"Current step: {keyword}")
                        break

                progress_bar.progress(current_progress / 100)

                # Show last 50 lines
                log_placeholder.code('\n'.join(log_output[-50:]))

                if not st.session_state.pipeline_running:
                    process.terminate()
                    break

            process.wait()

            if process.returncode == 0:
                progress_bar.progress(100)
                status_text.text("Pipeline completed successfully!")
                st.session_state.pipeline_complete = True
                st.session_state.pipeline_running = False
                st.success("✅ Pipeline completed successfully!")
                st.balloons()
                st.info("👉 Go to the **Results** page to view outputs!")
            else:
                st.session_state.pipeline_running = False
                st.error(f"❌ Pipeline failed with exit code {process.returncode}")

        except Exception as e:
            st.session_state.pipeline_running = False
            st.error(f"❌ Error running pipeline: {str(e)}")

    elif st.session_state.pipeline_complete:
        st.success("✅ Pipeline completed successfully!")
        st.info("👉 Go to the **Results** page to view all outputs!")

    else:
        st.info("ℹ️ Click **Start Pipeline** to begin processing")

        # Show what will happen
        st.markdown("### 📋 Pipeline Steps")

        steps = [
            ("1️⃣", "Validate Input Data", "Check that data file exists and is valid"),
            ("2️⃣", "Data Analyst Crew", "Clean data, perform EDA, generate insights (3-5 min)"),
            ("3️⃣", "Validate Handoff", "Ensure data quality for ML training"),
            ("4️⃣", "Data Scientist Crew", "Engineer features, train models, evaluate (2-4 min)"),
            ("5️⃣", "Generate Outputs", "Create visualizations and documentation")
        ]

        for icon, title, description in steps:
            st.markdown(f"**{icon} {title}**")
            st.caption(description)
            st.markdown("")


def page_results():
    """Results page showing all outputs."""
    show_header()
    st.markdown("## 📊 Results & Outputs")

    # Check if outputs exist
    if not OUTPUT_DIR.exists():
        st.warning("⚠️ No outputs found. Please run the pipeline first.")
        return

    # Tabs for different outputs
    tabs = st.tabs(["📈 Overview", "📊 EDA Report", "🤖 Model Performance", "📁 All Files"])

    # Tab 1: Overview
    with tabs[0]:
        st.markdown("### 📈 Pipeline Outputs Overview")

        outputs = {
            'Clean Data': OUTPUT_DIR / 'clean_data' / 'clean_data.csv',
            'EDA Report': OUTPUT_DIR / 'eda_report.html',
            'Insights': OUTPUT_DIR / 'insights.md',
            'Dataset Contract': OUTPUT_DIR / 'dataset_contract.json',
            'Model': OUTPUT_DIR / 'model.pkl',
            'Model Card': OUTPUT_DIR / 'model_card.md',
            'Confusion Matrix': OUTPUT_DIR / 'confusion_matrix.png',
            'ROC Curve': OUTPUT_DIR / 'roc_curve.png',
            'Feature Importance': OUTPUT_DIR / 'feature_importance.png'
        }

        col1, col2, col3 = st.columns(3)

        for idx, (name, path) in enumerate(outputs.items()):
            col = [col1, col2, col3][idx % 3]

            with col:
                if path.exists():
                    file_size = os.path.getsize(path) / 1024  # KB
                    st.success(f"✅ {name}")
                    st.caption(f"{file_size:.1f} KB")
                else:
                    st.error(f"❌ {name}")

    # Tab 2: EDA Report
    with tabs[1]:
        eda_path = OUTPUT_DIR / 'eda_report.html'
        insights_path = OUTPUT_DIR / 'insights.md'

        if eda_path.exists():
            st.markdown("### 📊 Exploratory Data Analysis")

            # Show insights if available
            if insights_path.exists():
                with open(insights_path, 'r') as f:
                    insights = f.read()
                st.markdown(insights)

            st.markdown("---")
            st.info("💡 The full interactive EDA report is saved as `outputs/eda_report.html`. Open it in your browser for best experience!")

            if st.button("🌐 Open EDA Report in Browser"):
                import webbrowser
                webbrowser.open(str(eda_path.absolute()))
        else:
            st.warning("⚠️ EDA report not found. Run the pipeline first.")

    # Tab 3: Model Performance
    with tabs[2]:
        model_card_path = OUTPUT_DIR / 'model_card.md'
        confusion_matrix_path = OUTPUT_DIR / 'confusion_matrix.png'
        roc_curve_path = OUTPUT_DIR / 'roc_curve.png'
        feature_importance_path = OUTPUT_DIR / 'feature_importance.png'

        if model_card_path.exists():
            st.markdown("### 🤖 Model Performance")

            # Show visualizations
            col1, col2, col3 = st.columns(3)

            with col1:
                if confusion_matrix_path.exists():
                    st.image(str(confusion_matrix_path), caption="Confusion Matrix", use_container_width=True)

            with col2:
                if roc_curve_path.exists():
                    st.image(str(roc_curve_path), caption="ROC Curve", use_container_width=True)

            with col3:
                if feature_importance_path.exists():
                    st.image(str(feature_importance_path), caption="Feature Importance", use_container_width=True)

            st.markdown("---")

            # Show model card
            with st.expander("📄 View Full Model Card", expanded=False):
                with open(model_card_path, 'r') as f:
                    model_card = f.read()
                st.markdown(model_card)
        else:
            st.warning("⚠️ Model results not found. Run the pipeline first.")

    # Tab 4: All Files
    with tabs[3]:
        st.markdown("### 📁 Download Files")

        if OUTPUT_DIR.exists():
            for file_path in OUTPUT_DIR.rglob('*'):
                if file_path.is_file():
                    rel_path = file_path.relative_to(OUTPUT_DIR)
                    file_size = os.path.getsize(file_path) / 1024  # KB

                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.text(f"📄 {rel_path}")
                        st.caption(f"Size: {file_size:.1f} KB")
                    with col2:
                        with open(file_path, 'rb') as f:
                            st.download_button(
                                label="Download",
                                data=f,
                                file_name=file_path.name,
                                key=str(file_path)
                            )


def main():
    """Main app with sidebar navigation."""

    # Sidebar
    st.sidebar.markdown("# 🛒 Navigation")

    page = st.sidebar.radio(
        "Go to",
        ["🏠 Home", "⚙️ Configuration", "🚀 Run Pipeline", "📊 Results"],
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📚 Quick Links")
    st.sidebar.markdown("- [Project README](README.md)")
    st.sidebar.markdown("- [Setup Guide](SETUP_GUIDE.md)")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ About")
    st.sidebar.info("""
    **Retail Churn Prediction**

    University Final Project

    Powered by CrewAI Flow

    Version 1.0
    """)

    # Route to pages
    if page == "🏠 Home":
        page_home()
    elif page == "⚙️ Configuration":
        page_configuration()
    elif page == "🚀 Run Pipeline":
        page_run_pipeline()
    elif page == "📊 Results":
        page_results()


if __name__ == "__main__":
    main()
