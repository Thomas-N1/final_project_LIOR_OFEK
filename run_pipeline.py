"""
Simplified pipeline runner that executes crews sequentially without Flow decorators
"""
import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from crews.data_analyst_crew import DataAnalystCrew
from crews.data_scientist_crew import DataScientistCrew
from utils.validators import validate_crew1_outputs, validate_model_outputs

def print_header(title):
    """Print a formatted header."""
    print("\n" + "="*80)
    print(title)
    print("="*80)

def main():
    """Main pipeline execution."""
    print("""
    ╔══════════════════════════════════════════════════════════════════════════╗
    ║                                                                          ║
    ║         🛒 RETAIL CUSTOMER CHURN PREDICTION PIPELINE 🤖                 ║
    ║                                                                          ║
    ║         Powered by CrewAI                                               ║
    ║         University Final Project                                        ║
    ║                                                                          ║
    ╚══════════════════════════════════════════════════════════════════════════╝
    """)

    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Configuration
    project_root = Path(__file__).parent
    data_dir = project_root / 'data'
    output_dir = project_root / 'outputs'

    # Find data file
    possible_data_files = [
        data_dir / 'online_retail.xlsx',
        data_dir / 'onlineretail.csv',
        data_dir / 'data.csv',
        data_dir / 'online_retail.csv',
        data_dir / 'OnlineRetail.csv'
    ]

    data_file = None
    for file_path in possible_data_files:
        if file_path.exists():
            data_file = str(file_path)
            break

    if not data_file:
        print("\n❌ ERROR: No data file found!")
        print(f"   Looked in: {data_dir}")
        sys.exit(1)

    print(f"\n✅ Data file found: {data_file}")
    file_size = os.path.getsize(data_file) / (1024 * 1024)
    print(f"   Size: {file_size:.1f} MB")

    # Check API key
    if not os.getenv('OPENAI_API_KEY'):
        print("\n❌ ERROR: OPENAI_API_KEY not found!")
        print("   Please set it in your .env file")
        sys.exit(1)

    print("✅ OpenAI API Key: Configured")

    try:
        # ===== STEP 1: DATA ANALYST CREW =====
        print_header("📊 STEP 1: RUNNING DATA ANALYST CREW")
        print("\nThis will:")
        print("  - Load and clean the data")
        print("  - Perform exploratory data analysis")
        print("  - Generate insights and visualizations")
        print("  - Create dataset contract")
        print("\nEstimated time: 3-5 minutes")
        print("\nStarting...\n")

        analyst_crew = DataAnalystCrew(
            data_path=data_file,
            output_dir=str(output_dir)
        )

        analyst_result = analyst_crew.run()

        if analyst_result['status'] != 'success':
            print("\n❌ Data Analyst Crew failed!")
            print(f"   Error: {analyst_result.get('error', 'Unknown error')}")
            sys.exit(1)

        print("\n✅ Data Analyst Crew completed successfully!")

        # Validate outputs
        print("\n🔍 Validating Data Analyst outputs...")
        all_valid, missing_files = validate_crew1_outputs(str(output_dir))

        if not all_valid:
            print("⚠️  Some files are missing:")
            for file in missing_files:
                print(f"   - {file}")
        else:
            print("✅ All Data Analyst outputs validated!")

        # ===== STEP 2: DATA SCIENTIST CREW =====
        print_header("🤖 STEP 2: RUNNING DATA SCIENTIST CREW")
        print("\nThis will:")
        print("  - Engineer features for ML")
        print("  - Train multiple models")
        print("  - Evaluate model performance")
        print("  - Generate model card and visualizations")
        print("\nEstimated time: 2-4 minutes")
        print("\nStarting...\n")

        clean_data_path = output_dir / 'clean_data' / 'clean_data.csv'

        if not clean_data_path.exists():
            print(f"\n❌ ERROR: Clean data not found at {clean_data_path}")
            sys.exit(1)

        scientist_crew = DataScientistCrew(
            clean_data_path=str(clean_data_path),
            output_dir=str(output_dir)
        )

        scientist_result = scientist_crew.run()

        if scientist_result['status'] != 'success':
            print("\n❌ Data Scientist Crew failed!")
            print(f"   Error: {scientist_result.get('error', 'Unknown error')}")
            sys.exit(1)

        print("\n✅ Data Scientist Crew completed successfully!")

        # Validate outputs
        print("\n🔍 Validating final outputs...")
        all_valid, missing_files = validate_model_outputs(str(output_dir))

        if not all_valid:
            print("⚠️  Some model files are missing:")
            for file in missing_files:
                print(f"   - {file}")
        else:
            print("✅ All model outputs validated!")

        # ===== COMPLETION =====
        print_header("🎉 PIPELINE COMPLETED SUCCESSFULLY")

        print("\n📊 Summary:")
        print("  ✅ Data Analyst Crew: Success")
        print("  ✅ Data Scientist Crew: Success")

        if scientist_result.get('evaluation'):
            eval_metrics = scientist_result['evaluation']
            print("\n📈 Model Performance:")
            print(f"   - Accuracy:  {eval_metrics.get('accuracy', 0):.4f}")
            print(f"   - Precision: {eval_metrics.get('precision', 0):.4f}")
            print(f"   - Recall:    {eval_metrics.get('recall', 0):.4f}")
            print(f"   - F1 Score:  {eval_metrics.get('f1', 0):.4f}")
            print(f"   - ROC-AUC:   {eval_metrics.get('roc_auc', 0):.4f}")

        print(f"\n📁 Outputs saved to: {output_dir}")
        print("\n🎯 Next Steps:")
        print("   1. Open outputs/eda_report.html in your browser")
        print("   2. Review outputs/insights.md for business insights")
        print("   3. Check outputs/model_card.md for model details")

        print(f"\n⏰ Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\n" + "="*80)

        return 0

    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        return 1
    except Exception as e:
        print(f"\n\n❌ CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
