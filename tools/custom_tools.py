"""
Custom tools for CrewAI agents to perform specific tasks.
"""
import os
import json
from typing import Type, Any
from pydantic import BaseModel, Field
from crewai_tools import BaseTool
import pandas as pd


class DataLoadToolInput(BaseModel):
    """Input schema for DataLoadTool."""
    file_path: str = Field(..., description="Path to the data file to load")


class DataLoadTool(BaseTool):
    name: str = "Load Data File"
    description: str = (
        "Loads a data file (CSV or Excel) and returns basic information about it. "
        "Useful for ingesting data at the start of analysis."
    )
    args_schema: Type[BaseModel] = DataLoadToolInput

    def _run(self, file_path: str) -> str:
        """Load data file and return summary information."""
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                return f"Error: File not found at {file_path}"

            # Load based on file extension
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path, encoding='utf-8')
            elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                df = pd.read_excel(file_path)
            else:
                return f"Error: Unsupported file format. Use CSV or Excel files."

            # Generate summary
            summary = f"""
Data file loaded successfully from: {file_path}

Dataset Summary:
- Total Rows: {len(df):,}
- Total Columns: {len(df.columns)}
- Columns: {', '.join(df.columns.tolist())}
- Memory Usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB

Data Types:
{df.dtypes.to_string()}

Missing Values:
{df.isnull().sum().to_string()}

First few rows:
{df.head(3).to_string()}
"""
            return summary

        except Exception as e:
            return f"Error loading data: {str(e)}"


class DataSaveToolInput(BaseModel):
    """Input schema for DataSaveTool."""
    data_summary: str = Field(..., description="Summary of data to save")
    output_path: str = Field(..., description="Path where to save the data")


class DataSaveTool(BaseTool):
    name: str = "Save Data File"
    description: str = (
        "Saves processed data to a CSV file. "
        "Note: This is a placeholder - actual data saving should be done in code."
    )
    args_schema: Type[BaseModel] = DataSaveToolInput

    def _run(self, data_summary: str, output_path: str) -> str:
        """Acknowledge data save operation."""
        return f"Data save requested to: {output_path}. Summary: {data_summary[:100]}..."


class StatisticsCalculatorToolInput(BaseModel):
    """Input schema for StatisticsCalculatorTool."""
    file_path: str = Field(..., description="Path to the CSV file to analyze")


class StatisticsCalculatorTool(BaseTool):
    name: str = "Calculate Statistics"
    description: str = (
        "Calculates descriptive statistics for a dataset including mean, median, "
        "standard deviation, min, max, and quartiles for numerical columns."
    )
    args_schema: Type[BaseModel] = StatisticsCalculatorToolInput

    def _run(self, file_path: str) -> str:
        """Calculate descriptive statistics."""
        try:
            if not os.path.exists(file_path):
                return f"Error: File not found at {file_path}"

            df = pd.read_csv(file_path)

            # Get numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()

            if not numeric_cols:
                return "No numeric columns found in the dataset."

            # Calculate statistics
            stats = df[numeric_cols].describe()

            result = f"""
Descriptive Statistics for Numeric Columns:

{stats.to_string()}

Additional Insights:
- Numeric Columns: {len(numeric_cols)}
- Total Values per Column: {len(df)}
- Columns Analyzed: {', '.join(numeric_cols)}
"""
            return result

        except Exception as e:
            return f"Error calculating statistics: {str(e)}"


class DataQualityCheckToolInput(BaseModel):
    """Input schema for DataQualityCheckTool."""
    file_path: str = Field(..., description="Path to the CSV file to check")


class DataQualityCheckTool(BaseTool):
    name: str = "Check Data Quality"
    description: str = (
        "Performs comprehensive data quality checks including missing values, "
        "duplicates, data types, and potential data quality issues."
    )
    args_schema: Type[BaseModel] = DataQualityCheckToolInput

    def _run(self, file_path: str) -> str:
        """Perform data quality checks."""
        try:
            if not os.path.exists(file_path):
                return f"Error: File not found at {file_path}"

            df = pd.read_csv(file_path)

            # Quality checks
            total_rows = len(df)
            total_cols = len(df.columns)
            missing_count = df.isnull().sum()
            duplicate_count = df.duplicated().sum()

            # Find columns with issues
            cols_with_missing = missing_count[missing_count > 0]
            missing_pct = (cols_with_missing / total_rows * 100).round(2)

            result = f"""
Data Quality Report:

Overall Metrics:
- Total Rows: {total_rows:,}
- Total Columns: {total_cols}
- Duplicate Rows: {duplicate_count:,} ({duplicate_count/total_rows*100:.2f}%)
- Complete Rows: {df.dropna().shape[0]:,} ({df.dropna().shape[0]/total_rows*100:.2f}%)

Missing Values by Column:
{cols_with_missing.to_string() if len(cols_with_missing) > 0 else 'No missing values found!'}

Missing Value Percentages:
{missing_pct.to_string() if len(missing_pct) > 0 else 'No missing values!'}

Data Types:
{df.dtypes.value_counts().to_string()}

Recommendations:
"""
            # Add recommendations
            recommendations = []
            if duplicate_count > 0:
                recommendations.append(f"- Remove {duplicate_count} duplicate rows")
            if len(cols_with_missing) > 0:
                for col in cols_with_missing.index:
                    if missing_pct[col] > 50:
                        recommendations.append(f"- Consider dropping column '{col}' ({missing_pct[col]:.1f}% missing)")
                    else:
                        recommendations.append(f"- Handle missing values in '{col}' ({missing_pct[col]:.1f}% missing)")

            if recommendations:
                result += "\n".join(recommendations)
            else:
                result += "- Data quality looks good! No major issues found."

            return result

        except Exception as e:
            return f"Error checking data quality: {str(e)}"


class FileValidatorToolInput(BaseModel):
    """Input schema for FileValidatorTool."""
    file_path: str = Field(..., description="Path to the file to validate")


class FileValidatorTool(BaseTool):
    name: str = "Validate File Exists"
    description: str = (
        "Validates that a file exists at the specified path. "
        "Useful for checking if required files are present before processing."
    )
    args_schema: Type[BaseModel] = FileValidatorToolInput

    def _run(self, file_path: str) -> str:
        """Validate file existence."""
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            return f"✓ File exists at: {file_path} (Size: {file_size:,} bytes)"
        else:
            return f"✗ File NOT found at: {file_path}"
