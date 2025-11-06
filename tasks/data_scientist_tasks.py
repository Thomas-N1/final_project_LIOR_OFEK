"""
Data Scientist Crew Tasks - defines tasks for feature engineering, model training, and evaluation.
"""
from crewai import Task
from agents.data_scientist_agents import (
    create_feature_engineering_agent,
    create_model_training_agent,
    create_model_evaluation_agent,
    create_model_documentation_agent
)


def create_feature_engineering_task(agent) -> Task:
    """
    Create task for engineering features for churn prediction.

    Args:
        agent: The feature engineering agent

    Returns:
        Task: Configured feature engineering task
    """
    return Task(
        description="""Engineer comprehensive features for customer churn prediction from the
        clean retail dataset located at: outputs/clean_data/clean_data.csv

        You must also validate the dataset contract at: outputs/dataset_contract.json

        Your feature engineering should include:

        1. RFM Features (Recency, Frequency, Monetary):
           - Recency: Days since last purchase (as of dataset end date)
           - Frequency: Number of purchases/transactions per customer
           - Monetary: Total amount spent per customer
           - Create RFM score combinations

        2. Behavioral Features:
           - Average days between purchases (purchase gap)
           - Purchase velocity (trend in purchase frequency)
           - Average basket size (items per transaction)
           - Average transaction value
           - Total number of products purchased
           - Product diversity (number of unique products)

        3. Temporal Features:
           - Day of week preference
           - Month of year patterns
           - Time since first purchase (customer lifetime)
           - Purchase consistency score

        4. Geographic Features:
           - Country (encode appropriately)
           - If country is major market (UK) or other

        5. Target Variable:
           - Define churn as: No purchase in final X days of dataset
           - Calculate appropriate threshold based on data
           - Create binary churn label (1 = churned, 0 = active)

        Important considerations:
        - Handle the time-based nature of data properly
        - Avoid data leakage (don't use future information)
        - Normalize/scale features appropriately
        - Handle any remaining missing values
        - Document all feature engineering decisions

        Describe the features you would create and their expected predictive value.""",
        expected_output="""A comprehensive feature engineering report containing:

        1. Feature Inventory:
           - Complete list of all engineered features (at least 12-15 features)
           - Description of each feature and its calculation
           - Data type and value range for each feature

        2. Target Variable Definition:
           - Clear definition of churn
           - Threshold used (e.g., 90 days without purchase)
           - Class distribution (churned vs. active customers)
           - Rationale for the definition

        3. Feature Engineering Decisions:
           - How RFM scores were calculated
           - How missing values were handled
           - How categorical variables were encoded
           - Any feature scaling/normalization applied

        4. Feature Quality Assessment:
           - Expected predictive value of each feature
           - Correlation with target variable
           - Feature distributions
           - Any multicollinearity concerns

        5. Data Split Strategy:
           - Recommendation for train/test split
           - Consideration for temporal ordering
           - Final dataset shape ready for modeling

        Confirmation that feature-engineered dataset is ready for model training.""",
        agent=agent
    )


def create_model_training_task(agent, context) -> Task:
    """
    Create task for training classification models.

    Args:
        agent: The model training agent
        context: Context from previous task (feature engineering)

    Returns:
        Task: Configured model training task
    """
    return Task(
        description="""Train classification models to predict customer churn using the
        feature-engineered dataset.

        Follow this systematic approach:

        1. Data Preparation:
           - Load the feature-engineered data
           - Verify features and target variable
           - Split into train (80%) and test (20%) sets
           - Handle class imbalance if present

        2. Baseline Model:
           - Start with Logistic Regression as baseline
           - Evaluate baseline performance

        3. Advanced Models:
           - Train Random Forest Classifier
           - Train XGBoost Classifier
           - Use appropriate hyperparameters

        4. Model Training Best Practices:
           - Set random_state=42 for reproducibility
           - Use cross-validation on training set
           - Handle class imbalance (class_weight='balanced' or SMOTE)
           - Tune key hyperparameters

        5. Model Selection:
           - Compare models on validation set
           - Select best performing model
           - Consider both performance and interpretability

        6. Final Training:
           - Train final model on full training set
           - Save model to outputs/model.pkl

        Important: Ensure reproducibility by setting all random seeds.
        Document all training decisions and hyperparameters used.""",
        expected_output="""A detailed model training report containing:

        1. Data Preparation Summary:
           - Training set size
           - Test set size
           - Feature count
           - Class distribution
           - Any imbalance handling applied

        2. Models Trained:
           - List of all models attempted
           - Hyperparameters for each model
           - Training time for each model

        3. Model Comparison:
           - Performance metrics for each model:
             * Accuracy
             * Precision
             * Recall
             * F1 Score
             * ROC-AUC
           - Rationale for final model selection

        4. Final Model Details:
           - Model type and architecture
           - Final hyperparameters
           - Training configuration
           - Random seed used

        5. Model Artifacts:
           - Confirmation that model.pkl has been saved to outputs/
           - Model file size
           - Model signature (input features, output type)

        6. Next Steps:
           - Model is ready for evaluation
           - List of evaluation tasks to perform""",
        agent=agent,
        context=context
    )


def create_model_evaluation_task(agent, context) -> Task:
    """
    Create task for evaluating the trained model.

    Args:
        agent: The model evaluation agent
        context: Context from previous task (model training)

    Returns:
        Task: Configured model evaluation task
    """
    return Task(
        description="""Comprehensively evaluate the trained churn prediction model and create
        visualizations. The model is located at: outputs/model.pkl

        Your evaluation must include:

        1. Performance Metrics:
           - Accuracy
           - Precision (how many predicted churners actually churned)
           - Recall (how many actual churners we caught)
           - F1 Score (harmonic mean of precision and recall)
           - ROC-AUC Score
           - Classification report by class

        2. Visualizations to Create:
           - Confusion Matrix (save as outputs/confusion_matrix.png)
           - ROC Curve (save as outputs/roc_curve.png)
           - Feature Importance Plot (save as outputs/feature_importance.png)

        3. Model Analysis:
           - Which features are most important?
           - Where does the model make mistakes?
           - Are there any bias concerns?
           - What is the optimal probability threshold?

        4. Business Impact:
           - What percentage of churners can we identify?
           - What is the false positive rate (incorrectly flagged customers)?
           - How can this model be used in practice?

        5. Limitations:
           - What are the model's weaknesses?
           - When might it fail?
           - What data would improve it?

        Provide detailed analysis that will inform the model card.""",
        expected_output="""A comprehensive model evaluation report containing:

        1. Performance Summary:
           - Overall accuracy score
           - Precision: [value] (interpretation)
           - Recall: [value] (interpretation)
           - F1 Score: [value]
           - ROC-AUC: [value]
           - Best probability threshold

        2. Confusion Matrix Analysis:
           - True Positives: [count]
           - True Negatives: [count]
           - False Positives: [count] (Type I error)
           - False Negatives: [count] (Type II error)
           - Interpretation of errors

        3. Feature Importance:
           - Top 10 most important features
           - Interpretation of feature importance
           - Insights about what drives churn

        4. Visualization Confirmations:
           - ✓ confusion_matrix.png created
           - ✓ roc_curve.png created
           - ✓ feature_importance.png created

        5. Business Recommendations:
           - How to use this model in production
           - Which customers to target for retention
           - Expected return on investment

        6. Model Limitations:
           - Known weaknesses
           - Situations where model may fail
           - Suggestions for improvement

        All information needed for model card documentation.""",
        agent=agent,
        context=context
    )


def create_model_documentation_task(agent, context) -> Task:
    """
    Create task for documenting the model in a model card.

    Args:
        agent: The model documentation agent
        context: Context from previous tasks

    Returns:
        Task: Configured documentation task
    """
    return Task(
        description="""Create a comprehensive Model Card documenting the churn prediction model.
        The model card should follow industry best practices and be saved as: outputs/model_card.md

        The model card must include these sections:

        1. Model Overview:
           - Model name and version
           - Model type and algorithm
           - Purpose and intended use
           - Date created

        2. Model Details:
           - Architecture/algorithm description
           - Input features (list all)
           - Output (prediction type)
           - Hyperparameters
           - Training configuration

        3. Training Data:
           - Dataset description
           - Size and split
           - Date range
           - Key statistics

        4. Performance Metrics:
           - All evaluation metrics
           - Confusion matrix summary
           - ROC-AUC score
           - Performance by customer segment (if available)

        5. Feature Importance:
           - Top features and their importance scores
           - Interpretation of key drivers

        6. Model Behavior:
           - How the model makes predictions
           - Confidence calibration
           - Threshold recommendations

        7. Limitations and Biases:
           - Known limitations
           - Potential biases
           - Edge cases

        8. Ethical Considerations:
           - Fair treatment of customers
           - Privacy considerations
           - Responsible use guidelines

        9. Deployment Recommendations:
           - How to deploy the model
           - Monitoring recommendations
           - Retraining frequency
           - Integration guidelines

        10. References:
            - Data sources
            - Methods used
            - Related documentation

        Use clear, professional markdown formatting.""",
        expected_output="""A complete model card (model_card.md) with all sections filled out:

        ✓ Model Overview - clear description of purpose and use
        ✓ Model Details - technical specifications
        ✓ Training Data - dataset information
        ✓ Performance Metrics - all evaluation results
        ✓ Feature Importance - top features documented
        ✓ Model Behavior - how predictions are made
        ✓ Limitations - honestly documented
        ✓ Ethical Considerations - responsible AI guidelines
        ✓ Deployment Recommendations - practical guidance
        ✓ References - citations and links

        The model card should be:
        - Comprehensive yet readable
        - Technically accurate
        - Useful for both technical and business audiences
        - Following industry standards
        - Professional in tone and formatting

        Confirmation that model_card.md has been saved to outputs/""",
        agent=agent,
        context=context
    )
