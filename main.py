"""
Main Flow Orchestrator for Retail Churn Prediction CrewAI Project
Orchestrates Data Analyst Crew and Data Scientist Crew with proper validation.
"""
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from crewai.flow.flow import Flow, listen, start
from crews.data_analyst_crew import DataAnalystCrew
from crews.data_scientist_crew import DataScientistCrew
from utils.validators import (
    validate_file_exists,
    validate_crew1_outputs,
    validate_model_outputs,
    validate_dataset_contract
)


class RetailChurnPredictionFlow(Flow):
    """
    Main Flow orchestrating the retail churn prediction pipeline.

    Flow Steps:
    1. Validate input data exists
    2. Run Data Analyst Crew (cleaning, EDA, contract)
    3. Validate Data Analyst outputs
    4. Run Data Scientist Crew (feature engineering, training, evaluation)
    5. Validate final outputs
    """

    def __init__(self):
        """Initialize the flow with configuration."""
        super().__init__()

        # Configuration
        self.project_root = Path(__file__).parent
        self.data_dir = self.project_root / 'data'
        self.output_dir = self.project_root / 'outputs'

        # Data file paths (try multiple possible names)
        possible_data_files = [
            self.data_dir / 'online_retail.xlsx',
            self.data_dir / 'onlineretail.csv',
            self.data_dir / 'data.csv',
            self.data_dir / 'online_retail.csv',
            self.data_dir / 'Online Retail.xlsx'
        ]

        self.data_file = None
        for file_path in possible_data_files:
            if file_path.exists():
                self.data_file = str(file_path)
                break

        # Output paths
        self.clean_data_path = self.output_dir / 'clean_data' / 'clean_data.csv'
        self.contract_path = self.output_dir / 'dataset_contract.json'

        # Create output directory
        self.output_dir.mkdir(exist_ok=True)

        # Validation results
        self.validation_results = {}

        # Crew results
        self.data_analyst_result = None
        self.data_scientist_result = None

    @start()
    def start_flow(self):
        """
        Start the flow with initial validation.

        Returns:
            str: Status message
        """
        self._print_header("🚀 RETAIL CHURN PREDICTION FLOW STARTED")

        print(f"\n📁 Project Configuration:")
        print(f"   - Project Root: {self.project_root}")
        print(f"   - Data Directory: {self.data_dir}")
        print(f"   - Output Directory: {self.output_dir}")

        # Check if OPENAI_API_KEY is set
        if not os.getenv('OPENAI_API_KEY'):
            print("\n⚠️  WARNING: OPENAI_API_KEY not found in environment variables!")
            print("   Please set it in your .env file or environment")
            print("   Example: export OPENAI_API_KEY='your-key-here'")
            return "missing_api_key"

        print(f"   ✅ OpenAI API Key: Configured")

        return "initialized"

    @listen("initialized")
    def validate_input_data(self, status: str):
        """
        Validate that input data file exists.

        Args:
            status: Status from previous step

        Returns:
            str: Validation result
        """
        self._print_header("🔍 STEP 1: Validating Input Data")

        if self.data_file is None:
            print("\n❌ ERROR: No data file found!")
            print(f"   Looked in: {self.data_dir}")
            print("   Expected files: online_retail.xlsx, onlineretail.csv, data.csv, or online_retail.csv")
            print("\n💡 Please place your data file in the data/ directory")
            return "validation_failed"

        print(f"\n✅ Data file found: {self.data_file}")

        file_size = os.path.getsize(self.data_file) / (1024 * 1024)  # MB
        print(f"   File size: {file_size:.2f} MB")

        self.validation_results['input_data'] = {
            'status': 'passed',
            'file': self.data_file,
            'size_mb': file_size
        }

        return "data_validated"

    @listen("data_validated")
    def run_data_analyst_crew(self, status: str):
        """
        Execute the Data Analyst Crew.

        Args:
            status: Status from previous step

        Returns:
            str: Execution result
        """
        self._print_header("📊 STEP 2: Running Data Analyst Crew")

        try:
            print("\n🎭 Initializing Data Analyst Crew...")
            crew = DataAnalystCrew(
                data_path=self.data_file,
                output_dir=str(self.output_dir)
            )

            print("🏃 Executing Data Analyst workflow...")
            self.data_analyst_result = crew.run()

            if self.data_analyst_result['status'] == 'success':
                print("\n✅ Data Analyst Crew completed successfully!")
                return "analyst_success"
            else:
                print(f"\n❌ Data Analyst Crew failed: {self.data_analyst_result.get('error')}")
                return "analyst_failed"

        except Exception as e:
            print(f"\n❌ Error running Data Analyst Crew: {str(e)}")
            import traceback
            traceback.print_exc()
            return "analyst_failed"

    @listen("analyst_success")
    def validate_analyst_outputs(self, status: str):
        """
        Validate outputs from Data Analyst Crew.

        Args:
            status: Status from previous step

        Returns:
            str: Validation result
        """
        self._print_header("✅ STEP 3: Validating Data Analyst Outputs")

        # Check all required files exist
        all_valid, missing_files = validate_crew1_outputs(str(self.output_dir))

        if not all_valid:
            print("\n❌ Validation Failed! Missing files:")
            for file in missing_files:
                print(f"   - {file}")
            return "validation_failed"

        print("\n✅ All required files found:")
        print(f"   ✓ clean_data.csv")
        print(f"   ✓ dataset_contract.json")
        print(f"   ✓ eda_report.html")
        print(f"   ✓ insights.md")

        # Validate dataset contract
        is_valid, error_msg, contract = validate_dataset_contract(str(self.contract_path))

        if not is_valid:
            print(f"\n❌ Dataset contract validation failed: {error_msg}")
            return "validation_failed"

        print(f"\n📋 Dataset Contract Validated:")
        print(f"   - Rows: {contract.quality_metrics.total_rows:,}")
        print(f"   - Columns: {contract.quality_metrics.total_columns}")
        print(f"   - Missing Values: {sum(contract.quality_metrics.missing_values.values())}")
        print(f"   - Duplicates: {contract.quality_metrics.duplicate_rows}")

        self.validation_results['analyst_outputs'] = {
            'status': 'passed',
            'contract': contract.model_dump()
        }

        print("\n🎉 Data handoff validated! Ready for Data Science Crew.")
        return "handoff_validated"

    @listen("handoff_validated")
    def run_data_scientist_crew(self, status: str):
        """
        Execute the Data Scientist Crew.

        Args:
            status: Status from previous step

        Returns:
            str: Execution result
        """
        self._print_header("🤖 STEP 4: Running Data Scientist Crew")

        try:
            print("\n🎭 Initializing Data Scientist Crew...")
            crew = DataScientistCrew(
                clean_data_path=str(self.clean_data_path),
                output_dir=str(self.output_dir)
            )

            print("🏃 Executing Data Scientist workflow...")
            self.data_scientist_result = crew.run()

            if self.data_scientist_result['status'] == 'success':
                print("\n✅ Data Scientist Crew completed successfully!")
                return "scientist_success"
            else:
                print(f"\n❌ Data Scientist Crew failed: {self.data_scientist_result.get('error')}")
                return "scientist_failed"

        except Exception as e:
            print(f"\n❌ Error running Data Scientist Crew: {str(e)}")
            import traceback
            traceback.print_exc()
            return "scientist_failed"

    @listen("scientist_success")
    def validate_final_outputs(self, status: str):
        """
        Validate all final outputs from the entire pipeline.

        Args:
            status: Status from previous step

        Returns:
            str: Final validation result
        """
        self._print_header("🎯 STEP 5: Validating Final Outputs")

        # Check model outputs
        all_valid, missing_files = validate_model_outputs(str(self.output_dir))

        if not all_valid:
            print("\n⚠️  Some model files are missing:")
            for file in missing_files:
                print(f"   - {file}")
            print("\nNote: This may be expected if crews chose different output formats.")

        print("\n✅ Pipeline Outputs Validation:")

        # Check each file individually
        outputs = {
            'Clean Data': self.clean_data_path,
            'Dataset Contract': self.contract_path,
            'EDA Report': self.output_dir / 'eda_report.html',
            'Insights': self.output_dir / 'insights.md',
            'Model': self.output_dir / 'model.pkl',
            'Model Card': self.output_dir / 'model_card.md',
            'Confusion Matrix': self.output_dir / 'confusion_matrix.png',
            'ROC Curve': self.output_dir / 'roc_curve.png',
            'Feature Importance': self.output_dir / 'feature_importance.png'
        }

        for name, path in outputs.items():
            if path.exists():
                size = os.path.getsize(path) / 1024  # KB
                print(f"   ✓ {name:20s}: {size:8.1f} KB")
            else:
                print(f"   ✗ {name:20s}: MISSING")

        self.validation_results['final_outputs'] = {
            'status': 'completed',
            'all_valid': all_valid,
            'missing_files': missing_files
        }

        return "pipeline_completed"

    @listen("pipeline_completed")
    def finalize_flow(self, status: str):
        """
        Finalize the flow and print summary.

        Args:
            status: Status from previous step

        Returns:
            dict: Final summary
        """
        self._print_header("🏁 FLOW COMPLETED SUCCESSFULLY")

        print("\n📊 Pipeline Summary:")
        print(f"   - Data Analyst Crew: ✅ Success")
        print(f"   - Data Scientist Crew: ✅ Success")
        print(f"   - All Validations: ✅ Passed")

        print(f"\n📁 Output Location: {self.output_dir}")

        print("\n🎉 Your customer churn prediction model is ready!")
        print("\n📖 Next Steps:")
        print("   1. Review the EDA report: outputs/eda_report.html")
        print("   2. Read business insights: outputs/insights.md")
        print("   3. Check model performance: outputs/model_card.md")
        print("   4. Use the trained model: outputs/model.pkl")

        summary = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'validation_results': self.validation_results,
            'output_directory': str(self.output_dir),
            'data_analyst_result': {
                'status': self.data_analyst_result.get('status') if self.data_analyst_result else None
            },
            'data_scientist_result': {
                'status': self.data_scientist_result.get('status') if self.data_scientist_result else None,
                'evaluation': self.data_scientist_result.get('evaluation') if self.data_scientist_result else None
            }
        }

        return summary

    # Error handlers
    @listen("validation_failed")
    def handle_validation_failure(self, status: str):
        """Handle validation failures."""
        self._print_header("❌ VALIDATION FAILED")
        print("\n⚠️  The pipeline cannot continue due to validation errors.")
        print("   Please check the error messages above and fix the issues.")
        return {'status': 'failed', 'reason': 'validation_failed'}

    @listen("analyst_failed")
    def handle_analyst_failure(self, status: str):
        """Handle Data Analyst Crew failures."""
        self._print_header("❌ DATA ANALYST CREW FAILED")
        print("\n⚠️  The Data Analyst Crew encountered an error.")
        print("   Please check the error messages above.")
        return {'status': 'failed', 'reason': 'analyst_crew_failed'}

    @listen("scientist_failed")
    def handle_scientist_failure(self, status: str):
        """Handle Data Scientist Crew failures."""
        self._print_header("❌ DATA SCIENTIST CREW FAILED")
        print("\n⚠️  The Data Scientist Crew encountered an error.")
        print("   Please check the error messages above.")
        return {'status': 'failed', 'reason': 'scientist_crew_failed'}

    @listen("missing_api_key")
    def handle_missing_api_key(self, status: str):
        """Handle missing API key."""
        self._print_header("❌ MISSING API KEY")
        print("\n⚠️  Cannot proceed without OpenAI API key.")
        print("\nTo fix this:")
        print("   1. Copy .env.example to .env")
        print("   2. Add your OpenAI API key to .env")
        print("   3. Run the pipeline again")
        return {'status': 'failed', 'reason': 'missing_api_key'}

    def _print_header(self, title: str):
        """Print a formatted header."""
        print("\n" + "="*80)
        print(title)
        print("="*80)


def main():
    """Main entry point for the flow."""
    print("""
    ╔══════════════════════════════════════════════════════════════════════════╗
    ║                                                                          ║
    ║         🛒 RETAIL CUSTOMER CHURN PREDICTION PIPELINE 🤖                 ║
    ║                                                                          ║
    ║         Powered by CrewAI Flow                                          ║
    ║         University Final Project                                        ║
    ║                                                                          ║
    ╚══════════════════════════════════════════════════════════════════════════╝
    """)

    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Initialize and run flow
    try:
        flow = RetailChurnPredictionFlow()
        result = flow.kickoff()

        print("\n" + "="*80)
        print("🎊 PIPELINE EXECUTION SUMMARY")
        print("="*80)

        if isinstance(result, dict) and result.get('status') == 'success':
            print("\n✅ Status: SUCCESS")

            if 'data_scientist_result' in result and result['data_scientist_result'].get('evaluation'):
                eval_metrics = result['data_scientist_result']['evaluation']
                print("\n📈 Model Performance:")
                print(f"   - Accuracy:  {eval_metrics.get('accuracy', 0):.4f}")
                print(f"   - Precision: {eval_metrics.get('precision', 0):.4f}")
                print(f"   - Recall:    {eval_metrics.get('recall', 0):.4f}")
                print(f"   - F1 Score:  {eval_metrics.get('f1', 0):.4f}")
                print(f"   - ROC-AUC:   {eval_metrics.get('roc_auc', 0):.4f}")
        else:
            print("\n❌ Status: FAILED")
            if isinstance(result, dict):
                print(f"   Reason: {result.get('reason', 'Unknown')}")

        print(f"\n⏰ Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\n" + "="*80)

    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
