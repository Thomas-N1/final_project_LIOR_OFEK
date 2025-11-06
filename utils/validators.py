"""
Validators for data quality and contract validation between crews.
"""
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd
from pydantic import BaseModel, Field, validator


class DataQualityMetrics(BaseModel):
    """Data quality metrics for validation."""
    total_rows: int = Field(..., description="Total number of rows")
    total_columns: int = Field(..., description="Total number of columns")
    missing_values: Dict[str, int] = Field(default_factory=dict, description="Missing values per column")
    duplicate_rows: int = Field(..., description="Number of duplicate rows")
    memory_usage_mb: float = Field(..., description="Memory usage in MB")


class DatasetSchema(BaseModel):
    """Schema definition for dataset."""
    columns: List[str] = Field(..., description="List of column names")
    dtypes: Dict[str, str] = Field(..., description="Data types of columns")
    shape: Tuple[int, int] = Field(..., description="Shape of dataset (rows, cols)")

    class Config:
        arbitrary_types_allowed = True


class DatasetContract(BaseModel):
    """Complete dataset contract for handoff between crews."""
    schema: DatasetSchema
    quality_metrics: DataQualityMetrics
    file_path: str = Field(..., description="Path to the clean data file")
    created_at: str = Field(..., description="Timestamp of creation")
    validation_passed: bool = Field(default=True, description="Whether validation passed")

    class Config:
        arbitrary_types_allowed = True


def validate_file_exists(file_path: str) -> bool:
    """
    Validate that a file exists.

    Args:
        file_path: Path to the file to validate

    Returns:
        bool: True if file exists, False otherwise
    """
    return os.path.exists(file_path) and os.path.isfile(file_path)


def validate_directory_exists(dir_path: str) -> bool:
    """
    Validate that a directory exists.

    Args:
        dir_path: Path to the directory to validate

    Returns:
        bool: True if directory exists, False otherwise
    """
    return os.path.exists(dir_path) and os.path.isdir(dir_path)


def validate_dataframe(df: pd.DataFrame, min_rows: int = 100) -> Tuple[bool, Optional[str]]:
    """
    Validate a pandas DataFrame meets minimum requirements.

    Args:
        df: DataFrame to validate
        min_rows: Minimum number of rows required

    Returns:
        Tuple of (is_valid, error_message)
    """
    if df is None:
        return False, "DataFrame is None"

    if df.empty:
        return False, "DataFrame is empty"

    if len(df) < min_rows:
        return False, f"DataFrame has {len(df)} rows, minimum required is {min_rows}"

    if df.columns.empty:
        return False, "DataFrame has no columns"

    return True, None


def validate_dataset_contract(contract_path: str) -> Tuple[bool, Optional[str], Optional[DatasetContract]]:
    """
    Validate a dataset contract JSON file.

    Args:
        contract_path: Path to the contract JSON file

    Returns:
        Tuple of (is_valid, error_message, contract_object)
    """
    if not validate_file_exists(contract_path):
        return False, f"Contract file not found: {contract_path}", None

    try:
        with open(contract_path, 'r') as f:
            contract_data = json.load(f)

        # Validate contract structure
        contract = DatasetContract(**contract_data)

        # Validate that the referenced data file exists
        if not validate_file_exists(contract.file_path):
            return False, f"Data file referenced in contract not found: {contract.file_path}", None

        return True, None, contract

    except json.JSONDecodeError as e:
        return False, f"Invalid JSON in contract file: {str(e)}", None
    except Exception as e:
        return False, f"Error validating contract: {str(e)}", None


def create_dataset_contract(
    df: pd.DataFrame,
    file_path: str,
    output_path: str
) -> str:
    """
    Create a dataset contract from a DataFrame.

    Args:
        df: DataFrame to create contract for
        file_path: Path where the data file is saved
        output_path: Path where to save the contract JSON

    Returns:
        str: Path to the created contract file
    """
    from datetime import datetime

    # Calculate quality metrics
    missing_values = df.isnull().sum().to_dict()
    missing_values = {k: int(v) for k, v in missing_values.items() if v > 0}

    quality_metrics = DataQualityMetrics(
        total_rows=len(df),
        total_columns=len(df.columns),
        missing_values=missing_values,
        duplicate_rows=int(df.duplicated().sum()),
        memory_usage_mb=float(df.memory_usage(deep=True).sum() / 1024 / 1024)
    )

    # Create schema
    schema = DatasetSchema(
        columns=df.columns.tolist(),
        dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
        shape=df.shape
    )

    # Create contract
    contract = DatasetContract(
        schema=schema,
        quality_metrics=quality_metrics,
        file_path=file_path,
        created_at=datetime.now().isoformat(),
        validation_passed=True
    )

    # Save contract
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(contract.model_dump(), f, indent=2)

    return output_path


def validate_model_outputs(outputs_dir: str) -> Tuple[bool, List[str]]:
    """
    Validate that all required model outputs exist.

    Args:
        outputs_dir: Directory containing model outputs

    Returns:
        Tuple of (all_valid, list_of_missing_files)
    """
    required_files = [
        'model.pkl',
        'model_card.md',
        'feature_importance.png',
        'confusion_matrix.png',
        'roc_curve.png'
    ]

    missing_files = []
    for file in required_files:
        file_path = os.path.join(outputs_dir, file)
        if not validate_file_exists(file_path):
            missing_files.append(file)

    return len(missing_files) == 0, missing_files


def validate_crew1_outputs(outputs_dir: str) -> Tuple[bool, List[str]]:
    """
    Validate that all required Data Analyst Crew outputs exist.

    Args:
        outputs_dir: Directory containing outputs

    Returns:
        Tuple of (all_valid, list_of_missing_files)
    """
    required_files = [
        'clean_data/clean_data.csv',
        'dataset_contract.json',
        'eda_report.html',
        'insights.md'
    ]

    missing_files = []
    for file in required_files:
        file_path = os.path.join(outputs_dir, file)
        if not validate_file_exists(file_path):
            missing_files.append(file)

    return len(missing_files) == 0, missing_files
