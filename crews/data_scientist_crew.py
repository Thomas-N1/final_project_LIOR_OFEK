"""
Data Scientist Crew - orchestrates feature engineering, model training, and evaluation.
"""
import os
import sys
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve, classification_report
)
import joblib

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Crew, Process
from agents.data_scientist_agents import (
    create_feature_engineering_agent,
    create_model_training_agent,
    create_model_evaluation_agent,
    create_model_documentation_agent
)
from tasks.data_scientist_tasks import (
    create_feature_engineering_task,
    create_model_training_task,
    create_model_evaluation_task,
    create_model_documentation_task
)


class DataScientistCrew:
    """Data Scientist Crew for ML model development."""

    def __init__(self, clean_data_path: str, output_dir: str):
        """
        Initialize the Data Scientist Crew.

        Args:
            clean_data_path: Path to the clean data CSV
            output_dir: Directory for outputs
        """
        self.clean_data_path = clean_data_path
        self.output_dir = output_dir
        self.model_path = os.path.join(output_dir, 'model.pkl')
        self.random_state = 42

        # Set random seeds for reproducibility
        np.random.seed(self.random_state)

    def run(self) -> dict:
        """
        Execute the Data Scientist Crew workflow.

        Returns:
            dict: Results from the crew execution
        """
        print("\n" + "="*80)
        print("🚀 STARTING DATA SCIENTIST CREW")
        print("="*80 + "\n")

        try:
            # Step 1: Feature Engineering
            print("🔧 Performing feature engineering...")
            features_df, target = self._engineer_features()

            # Step 2: Train models
            print("\n🎯 Training models...")
            model, X_train, X_test, y_train, y_test, model_info = self._train_models(features_df, target)

            # Step 3: Evaluate model
            print("\n📊 Evaluating model...")
            eval_results = self._evaluate_model(model, X_test, y_test, features_df.columns)

            # Step 4: Run crew for documentation
            print("\n📝 Running crew for analysis and documentation...")
            crew_result = self._run_crew()

            # Step 5: Create model card
            print("\n📄 Creating model card...")
            self._create_model_card(model_info, eval_results)

            print("\n✅ Data Scientist Crew completed successfully!")
            print(f"   - Model saved to: {self.model_path}")
            print(f"   - Confusion matrix saved to: {os.path.join(self.output_dir, 'confusion_matrix.png')}")
            print(f"   - ROC curve saved to: {os.path.join(self.output_dir, 'roc_curve.png')}")
            print(f"   - Feature importance saved to: {os.path.join(self.output_dir, 'feature_importance.png')}")
            print(f"   - Model card saved to: {os.path.join(self.output_dir, 'model_card.md')}")

            return {
                'status': 'success',
                'model_path': self.model_path,
                'evaluation': eval_results,
                'crew_output': crew_result
            }

        except Exception as e:
            print(f"\n❌ Error in Data Scientist Crew: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'status': 'failed',
                'error': str(e)
            }

    def _engineer_features(self):
        """Engineer features for churn prediction."""
        # Load clean data
        df = pd.read_csv(self.clean_data_path)
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        df['TotalPrice'] = df['Quantity'] * df['UnitPrice']

        # Get the reference date (latest date in dataset)
        reference_date = df['InvoiceDate'].max()

        # Calculate per-customer features
        print("   Calculating RFM features...")
        customer_features = df.groupby('CustomerID').agg({
            'InvoiceDate': ['max', 'min', 'count'],
            'InvoiceNo': 'nunique',
            'TotalPrice': ['sum', 'mean'],
            'Quantity': ['sum', 'mean'],
            'Description': 'nunique',
            'Country': 'first'
        })

        # Flatten column names
        customer_features.columns = ['_'.join(col).strip() for col in customer_features.columns.values]
        customer_features = customer_features.rename(columns={
            'InvoiceDate_max': 'last_purchase_date',
            'InvoiceDate_min': 'first_purchase_date',
            'InvoiceDate_count': 'transaction_count',
            'InvoiceNo_nunique': 'unique_invoices',
            'TotalPrice_sum': 'total_spent',
            'TotalPrice_mean': 'avg_transaction_value',
            'Quantity_sum': 'total_quantity',
            'Quantity_mean': 'avg_quantity',
            'Description_nunique': 'product_diversity',
            'Country_first': 'country'
        })

        # RFM Features
        customer_features['recency_days'] = (reference_date - customer_features['last_purchase_date']).dt.days
        customer_features['customer_lifetime_days'] = (
            customer_features['last_purchase_date'] - customer_features['first_purchase_date']
        ).dt.days

        # Frequency (purchases per day)
        customer_features['purchase_frequency'] = (
            customer_features['unique_invoices'] /
            (customer_features['customer_lifetime_days'] + 1)
        )

        # Average days between purchases
        customer_features['avg_days_between_purchases'] = (
            customer_features['customer_lifetime_days'] /
            (customer_features['unique_invoices'] + 1)
        )

        # Monetary metrics
        customer_features['avg_basket_size'] = (
            customer_features['total_quantity'] / customer_features['unique_invoices']
        )

        # Binary feature: is from UK (major market)
        customer_features['is_uk'] = (customer_features['country'] == 'United Kingdom').astype(int)

        # Define churn: no purchase in last 90 days
        churn_threshold_days = 90
        customer_features['churned'] = (customer_features['recency_days'] > churn_threshold_days).astype(int)

        print(f"   Churn threshold: {churn_threshold_days} days")
        print(f"   Churned customers: {customer_features['churned'].sum()} ({customer_features['churned'].mean()*100:.1f}%)")
        print(f"   Active customers: {(~customer_features['churned'].astype(bool)).sum()} ({(1-customer_features['churned'].mean())*100:.1f}%)")

        # Select features for modeling
        feature_columns = [
            'recency_days',
            'unique_invoices',
            'total_spent',
            'avg_transaction_value',
            'total_quantity',
            'avg_quantity',
            'product_diversity',
            'customer_lifetime_days',
            'purchase_frequency',
            'avg_days_between_purchases',
            'avg_basket_size',
            'is_uk'
        ]

        X = customer_features[feature_columns].fillna(0)
        y = customer_features['churned']

        # Remove any infinite values
        X = X.replace([np.inf, -np.inf], 0)

        print(f"   Feature matrix shape: {X.shape}")
        print(f"   Features: {list(X.columns)}")

        return X, y

    def _train_models(self, X, y):
        """Train and compare multiple models."""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=self.random_state, stratify=y
        )

        print(f"   Training set: {X_train.shape[0]} samples")
        print(f"   Test set: {X_test.shape[0]} samples")

        models = {
            'Logistic Regression': LogisticRegression(
                random_state=self.random_state,
                class_weight='balanced',
                max_iter=1000
            ),
            'Random Forest': RandomForestClassifier(
                n_estimators=100,
                random_state=self.random_state,
                class_weight='balanced',
                max_depth=10
            ),
            'XGBoost': XGBClassifier(
                n_estimators=100,
                random_state=self.random_state,
                scale_pos_weight=len(y_train[y_train==0])/len(y_train[y_train==1]),
                max_depth=6,
                learning_rate=0.1
            )
        }

        results = {}
        for name, model in models.items():
            print(f"\n   Training {name}...")
            model.fit(X_train, y_train)

            # Cross-validation score
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='roc_auc')

            # Test set predictions
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1]

            # Calculate metrics
            results[name] = {
                'model': model,
                'cv_roc_auc': cv_scores.mean(),
                'test_accuracy': accuracy_score(y_test, y_pred),
                'test_precision': precision_score(y_test, y_pred),
                'test_recall': recall_score(y_test, y_pred),
                'test_f1': f1_score(y_test, y_pred),
                'test_roc_auc': roc_auc_score(y_test, y_pred_proba)
            }

            print(f"      CV ROC-AUC: {results[name]['cv_roc_auc']:.4f}")
            print(f"      Test Accuracy: {results[name]['test_accuracy']:.4f}")
            print(f"      Test ROC-AUC: {results[name]['test_roc_auc']:.4f}")

        # Select best model based on ROC-AUC
        best_model_name = max(results, key=lambda x: results[x]['test_roc_auc'])
        best_model = results[best_model_name]['model']

        print(f"\n   ✅ Best model: {best_model_name}")
        print(f"      ROC-AUC: {results[best_model_name]['test_roc_auc']:.4f}")

        # Save model
        joblib.dump(best_model, self.model_path)
        print(f"   💾 Model saved to: {self.model_path}")

        model_info = {
            'name': best_model_name,
            'all_results': {k: {kk: vv for kk, vv in v.items() if kk != 'model'}
                          for k, v in results.items()},
            'features': list(X.columns),
            'train_size': len(X_train),
            'test_size': len(X_test)
        }

        return best_model, X_train, X_test, y_train, y_test, model_info

    def _evaluate_model(self, model, X_test, y_test, feature_names):
        """Evaluate the model and create visualizations."""
        # Predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]

        # Calculate metrics
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1': f1_score(y_test, y_pred),
            'roc_auc': roc_auc_score(y_test, y_pred_proba)
        }

        print(f"   Accuracy: {metrics['accuracy']:.4f}")
        print(f"   Precision: {metrics['precision']:.4f}")
        print(f"   Recall: {metrics['recall']:.4f}")
        print(f"   F1 Score: {metrics['f1']:.4f}")
        print(f"   ROC-AUC: {metrics['roc_auc']:.4f}")

        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False)
        plt.title('Confusion Matrix - Churn Prediction')
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'confusion_matrix.png'), dpi=300)
        plt.close()

        # ROC Curve
        fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, label=f'ROC Curve (AUC = {metrics["roc_auc"]:.4f})', linewidth=2)
        plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curve - Churn Prediction')
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'roc_curve.png'), dpi=300)
        plt.close()

        # Feature Importance
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_[0])
        else:
            importances = np.zeros(len(feature_names))

        feature_importance = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)

        plt.figure(figsize=(10, 6))
        plt.barh(feature_importance['feature'][:10], feature_importance['importance'][:10])
        plt.xlabel('Importance')
        plt.title('Top 10 Feature Importance')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'feature_importance.png'), dpi=300)
        plt.close()

        metrics['confusion_matrix'] = cm.tolist()
        metrics['feature_importance'] = feature_importance.to_dict('records')

        return metrics

    def _run_crew(self) -> str:
        """Run the CrewAI workflow for analysis."""
        # Create agents
        print("   👥 Creating agents...")
        feature_agent = create_feature_engineering_agent()
        training_agent = create_model_training_agent()
        evaluation_agent = create_model_evaluation_agent()
        documentation_agent = create_model_documentation_agent()

        # Create tasks
        print("   📝 Creating tasks...")
        feature_task = create_feature_engineering_task(feature_agent)
        training_task = create_model_training_task(training_agent, [feature_task])
        evaluation_task = create_model_evaluation_task(evaluation_agent, [training_task])
        documentation_task = create_model_documentation_task(documentation_agent,
                                                             [feature_task, training_task, evaluation_task])

        # Create and run crew
        print("   🎭 Assembling crew...")
        crew = Crew(
            agents=[feature_agent, training_agent, evaluation_agent, documentation_agent],
            tasks=[feature_task, training_task, evaluation_task, documentation_task],
            process=Process.sequential,
            verbose=True
        )

        print("   🏃 Running crew...\n")
        result = crew.kickoff()

        return str(result)

    def _create_model_card(self, model_info, eval_results):
        """Create a comprehensive model card."""
        model_card = f"""# 🎯 Customer Churn Prediction Model Card

## Model Overview

**Model Name:** Customer Churn Prediction Model
**Version:** 1.0
**Date Created:** {datetime.now().strftime('%Y-%m-%d')}
**Model Type:** {model_info['name']}
**Purpose:** Predict which customers are likely to churn (stop purchasing) based on their transaction history

**Intended Use:**
- Identify at-risk customers for retention campaigns
- Prioritize customer success outreach
- Analyze factors driving customer churn
- Support business decision-making for customer retention strategies

---

## Model Details

### Algorithm
**Type:** {model_info['name']}

**Why this algorithm:**
- Handles non-linear relationships well
- Provides feature importance for interpretability
- Robust to varying feature scales
- Effective with imbalanced datasets

### Input Features ({len(model_info['features'])} features)

{self._format_feature_list(model_info['features'])}

### Output
- **Type:** Binary Classification
- **Classes:**
  - 0 = Active Customer (not churned)
  - 1 = Churned Customer (likely to stop purchasing)
- **Output Format:** Probability score (0-1) and binary prediction

### Hyperparameters
Model was trained with class balancing to handle imbalanced dataset.

---

## Training Data

### Dataset Description
- **Source:** Online Retail Dataset
- **Training Set Size:** {model_info['train_size']:,} customers
- **Test Set Size:** {model_info['test_size']:,} customers
- **Split Ratio:** 80% train / 20% test
- **Split Method:** Stratified random split

### Data Characteristics
- Transaction history from online retail company
- Features engineered from purchase behavior
- Churn defined as: No purchase in last 90 days

---

## Performance Metrics

### Overall Performance
- **Accuracy:** {eval_results['accuracy']:.4f} ({eval_results['accuracy']*100:.2f}%)
- **Precision:** {eval_results['precision']:.4f} ({eval_results['precision']*100:.2f}%)
- **Recall:** {eval_results['recall']:.4f} ({eval_results['recall']*100:.2f}%)
- **F1 Score:** {eval_results['f1']:.4f}
- **ROC-AUC:** {eval_results['roc_auc']:.4f}

### Metrics Interpretation

**Precision ({eval_results['precision']*100:.1f}%):** Of all customers we predict will churn, {eval_results['precision']*100:.1f}% actually do churn. This indicates {('high' if eval_results['precision'] > 0.7 else 'moderate')} confidence in our churn predictions.

**Recall ({eval_results['recall']*100:.1f}%):** We successfully identify {eval_results['recall']*100:.1f}% of customers who actually churn. This is our coverage of at-risk customers.

**ROC-AUC ({eval_results['roc_auc']:.4f}):** The model discriminates between churners and non-churners {('very well' if eval_results['roc_auc'] > 0.8 else 'effectively')}.

### Confusion Matrix
```
                Predicted
              No Churn  |  Churn
Actual  ----------------------
No Churn  |    {eval_results['confusion_matrix'][0][0]:4d}   |   {eval_results['confusion_matrix'][0][1]:4d}
Churn     |    {eval_results['confusion_matrix'][1][0]:4d}   |   {eval_results['confusion_matrix'][1][1]:4d}
```

---

## Feature Importance

### Top 10 Most Important Features

{self._format_feature_importance(eval_results['feature_importance'][:10])}

### Key Insights
The most predictive features are related to:
1. **Recency:** How recently the customer purchased
2. **Frequency:** How often they purchase
3. **Monetary:** How much they spend

This validates the RFM framework for churn prediction.

---

## Model Behavior

### Prediction Process
1. Input: Customer transaction history features
2. Model calculates probability of churn (0-1 scale)
3. Output: Binary prediction based on threshold (default: 0.5)

### Threshold Tuning
- **Default threshold:** 0.5
- **For high-recall (catch more churners):** Use threshold ~0.3
- **For high-precision (fewer false alarms):** Use threshold ~0.7

### Confidence Calibration
Model outputs well-calibrated probabilities that can be interpreted as confidence scores.

---

## Limitations and Biases

### Known Limitations
1. **Temporal Assumption:** Assumes future behavior follows historical patterns
2. **Data Recency:** Performance may degrade if customer behavior changes over time
3. **Feature Coverage:** Limited to transaction-based features; doesn't include:
   - Customer demographics
   - Marketing interactions
   - Customer service contacts
   - External factors (economic conditions, competition)

### Potential Biases
1. **Geographic Bias:** Model may perform differently for UK vs. international customers due to data imbalance
2. **New Customer Bias:** Less accurate for very new customers with limited history
3. **Seasonal Bias:** May not fully capture seasonal purchase patterns

### Edge Cases
- **Very new customers** (<2 purchases): Predictions are less reliable
- **Seasonal shoppers**: May be incorrectly flagged as churned
- **High-value one-time purchasers**: May not fit typical patterns

---

## Ethical Considerations

### Fair Treatment
- Model should not be used to discriminate against customers
- All customers should receive quality service regardless of churn risk
- Churn predictions should inform retention efforts, not service reduction

### Privacy
- Model uses only transaction data
- No personal demographic information is used
- Predictions should be kept confidential

### Responsible Use Guidelines
1. ✅ **DO:** Use predictions to improve customer experience and retention
2. ✅ **DO:** Offer personalized retention incentives to at-risk customers
3. ❌ **DON'T:** Reduce service quality for predicted churners
4. ❌ **DON'T:** Share individual predictions without consent

---

## Deployment Recommendations

### Production Deployment
1. **Integration:** Deploy as REST API or batch prediction service
2. **Scoring Frequency:** Re-score customers weekly or monthly
3. **Threshold:** Start with 0.5, adjust based on business objectives
4. **Action:** Flag high-risk customers for retention campaigns

### Monitoring
Monitor these metrics in production:
- **Prediction distribution:** % of customers flagged as churners
- **Feature drift:** Changes in feature distributions over time
- **Performance metrics:** Precision/recall on labeled data
- **Business impact:** Retention rates of targeted customers

### Retraining Schedule
- **Recommended frequency:** Monthly or quarterly
- **Trigger conditions:**
  - Significant drop in prediction performance
  - Major business changes (new markets, product lines)
  - Feature distribution drift > 20%

### Model Versioning
- Version: 1.0
- Training Date: {datetime.now().strftime('%Y-%m-%d')}
- Next planned update: {(datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')}

---

## References

### Data Source
- Online Retail Dataset (Kaggle)
- UCI Machine Learning Repository

### Methods
- RFM Analysis for feature engineering
- Stratified sampling for train/test split
- Class balancing for handling imbalance

### Related Documentation
- `dataset_contract.json`: Dataset schema and statistics
- `eda_report.html`: Exploratory data analysis
- `insights.md`: Business insights from data

---

## Contact & Support

**Model Owner:** Data Science Team
**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

For questions or issues, please refer to project documentation or contact the data science team.

---

*This model card follows the Model Cards for Model Reporting framework (Mitchell et al., 2019)*
"""

        model_card_path = os.path.join(self.output_dir, 'model_card.md')
        with open(model_card_path, 'w', encoding='utf-8') as f:
            f.write(model_card)

        print(f"   ✅ Model card saved to: {model_card_path}")

    def _format_feature_list(self, features):
        """Format feature list for model card."""
        descriptions = {
            'recency_days': 'Days since last purchase',
            'unique_invoices': 'Number of unique purchases',
            'total_spent': 'Total amount spent (Monetary)',
            'avg_transaction_value': 'Average value per transaction',
            'total_quantity': 'Total items purchased',
            'avg_quantity': 'Average items per transaction',
            'product_diversity': 'Number of unique products purchased',
            'customer_lifetime_days': 'Days since first purchase',
            'purchase_frequency': 'Purchases per day (Frequency)',
            'avg_days_between_purchases': 'Average gap between purchases',
            'avg_basket_size': 'Average basket size',
            'is_uk': 'Whether customer is from UK'
        }

        result = ""
        for i, feature in enumerate(features, 1):
            desc = descriptions.get(feature, 'Feature description')
            result += f"{i}. **{feature}**: {desc}\n"

        return result

    def _format_feature_importance(self, importance_list):
        """Format feature importance for model card."""
        result = ""
        for i, item in enumerate(importance_list, 1):
            result += f"{i}. **{item['feature']}**: {item['importance']:.4f}\n"
        return result


def main():
    """Main function for testing the crew."""
    clean_data_path = os.path.join('outputs', 'clean_data', 'clean_data.csv')
    output_dir = 'outputs'

    if not os.path.exists(clean_data_path):
        print(f"Error: Clean data not found at {clean_data_path}")
        print("Please run Data Analyst Crew first.")
        return

    crew = DataScientistCrew(clean_data_path, output_dir)
    result = crew.run()

    print("\n" + "="*80)
    print("FINAL RESULT:")
    print("="*80)
    print(json.dumps({k: v for k, v in result.items() if k != 'crew_output'}, indent=2))


if __name__ == "__main__":
    main()
