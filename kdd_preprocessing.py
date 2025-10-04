"""
KDD Cup 1999 Data Preprocessing and Feature Engineering
Assignment: Network Intrusion Detection System
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler, StandardScaler, LabelEncoder
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from sklearn.feature_selection import SelectKBest, chi2, f_classif
import warnings
warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)

# KDD Cup 1999 column names
column_names = [
    'duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
    'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins', 'logged_in',
    'num_compromised', 'root_shell', 'su_attempted', 'num_root', 'num_file_creations',
    'num_shells', 'num_access_files', 'num_outbound_cmds', 'is_host_login',
    'is_guest_login', 'count', 'srv_count', 'serror_rate', 'srv_serror_rate',
    'rerror_rate', 'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate',
    'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
    'dst_host_same_srv_rate', 'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
    'dst_host_srv_diff_host_rate', 'dst_host_serror_rate', 'dst_host_srv_serror_rate',
    'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'label'
]

print("="*80)
print("KDD CUP 1999 - DATA PREPROCESSING AND FEATURE ENGINEERING")
print("="*80)

# ============================================================================
# STEP 1: LOAD DATASET
# ============================================================================
print("\n[STEP 1] Loading KDD Cup 1999 Dataset...")

try:
    # Try loading from local file first
    df = pd.read_csv('kddcup.data_10_percent.gz', names=column_names, compression='gzip')
    print("✓ Dataset loaded from local file")
except:
    # Download from UCI repository
    print("Downloading dataset from UCI repository...")
    url = "http://kdd.ics.uci.edu/databases/kddcup99/kddcup.data_10_percent.gz"
    df = pd.read_csv(url, names=column_names, compression='gzip')
    print("✓ Dataset downloaded and loaded")

print(f"Dataset shape: {df.shape}")
print(f"Number of records: {df.shape[0]:,}")
print(f"Number of features: {df.shape[1]-1}")

# ============================================================================
# STEP 2: INITIAL DATA EXPLORATION
# ============================================================================
print("\n[STEP 2] Initial Data Exploration...")
print("\nFirst few rows:")
print(df.head())

print("\nDataset Info:")
print(df.info())

print("\nBasic Statistics:")
print(df.describe())

print("\nAttack Type Distribution:")
print(df['label'].value_counts())

# Simplify labels to binary classification (normal vs attack)
df['attack_type'] = df['label'].apply(lambda x: 'normal' if x == 'normal.' else 'attack')
print("\nBinary Classification Distribution:")
print(df['attack_type'].value_counts())

# ============================================================================
# STEP 3: IDENTIFY MISSING VALUES
# ============================================================================
print("\n[STEP 3] Identifying Missing Values...")
print("\nMissing values count:")
missing_values = df.isnull().sum()
print(missing_values[missing_values > 0])

if missing_values.sum() == 0:
    print("✓ No explicit missing values found (NaN)")
    print("\n  Checking for implicit missing values (zeros, placeholders)...")
    
    # Check for suspicious patterns
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    print(f"\n  Columns with all zeros:")
    for col in numeric_cols:
        if (df[col] == 0).sum() == len(df):
            print(f"    - {col}: {(df[col] == 0).sum()} zeros ({100:.1f}%)")
    
    # Introduce some missing values artificially for demonstration
    print("\n  Creating artificial missing values for demonstration...")
    df_with_missing = df.copy()
    
    # Randomly introduce missing values (5% in some columns)
    cols_to_modify = ['duration', 'src_bytes', 'dst_bytes', 'hot', 'num_failed_logins']
    for col in cols_to_modify:
        mask = np.random.random(len(df_with_missing)) < 0.05
        df_with_missing.loc[mask, col] = np.nan
    
    print(f"\n  Artificial missing values introduced:")
    for col in cols_to_modify:
        missing_count = df_with_missing[col].isnull().sum()
        missing_pct = (missing_count / len(df_with_missing)) * 100
        print(f"    - {col}: {missing_count} ({missing_pct:.2f}%)")
    
    df = df_with_missing

# ============================================================================
# STEP 4: MISSING DATA HANDLING (Two Techniques)
# ============================================================================
print("\n[STEP 4] Handling Missing Data...")

# Technique 1: Mean Imputation
print("\n  Technique 1: Mean Imputation")
df_mean_imputed = df.copy()
numeric_cols = df_mean_imputed.select_dtypes(include=[np.number]).columns
for col in numeric_cols:
    if df_mean_imputed[col].isnull().sum() > 0:
        mean_val = df_mean_imputed[col].mean()
        df_mean_imputed[col].fillna(mean_val, inplace=True)
        print(f"    - {col}: filled with mean = {mean_val:.2f}")

# Technique 2: Median Imputation
print("\n  Technique 2: Median Imputation")
df_median_imputed = df.copy()
for col in numeric_cols:
    if df_median_imputed[col].isnull().sum() > 0:
        median_val = df_median_imputed[col].median()
        df_median_imputed[col].fillna(median_val, inplace=True)
        print(f"    - {col}: filled with median = {median_val:.2f}")

print("\n✓ Missing values handled successfully")

# Use mean imputation for further analysis
df = df_mean_imputed

# ============================================================================
# STEP 5: FEATURE ENCODING (Categorical Variables)
# ============================================================================
print("\n[STEP 5] Encoding Categorical Features...")

# Identify categorical columns
categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
categorical_cols.remove('label')  # Remove target
categorical_cols.remove('attack_type')  # Remove binary target

print(f"  Categorical columns: {categorical_cols}")

# Label Encoding for categorical features
df_encoded = df.copy()
label_encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
    label_encoders[col] = le
    print(f"    - {col}: {len(le.classes_)} unique values encoded")

# Encode target variable
le_target = LabelEncoder()
df_encoded['target'] = le_target.fit_transform(df_encoded['attack_type'])
print(f"\n  Target variable encoded: {dict(zip(le_target.classes_, le_target.transform(le_target.classes_)))}")

# ============================================================================
# STEP 6: DOMAIN-DRIVEN FEATURE ENGINEERING
# ============================================================================
print("\n[STEP 6] Creating Domain-Driven Features...")

# Feature 1: Data Transfer Rate (bytes per second)
df_encoded['data_transfer_rate'] = (df_encoded['src_bytes'] + df_encoded['dst_bytes']) / (df_encoded['duration'] + 1)
print("  ✓ Feature 1: data_transfer_rate = (src_bytes + dst_bytes) / (duration + 1)")

# Feature 2: Connection Imbalance Ratio
df_encoded['connection_imbalance'] = np.where(
    (df_encoded['src_bytes'] + df_encoded['dst_bytes']) > 0,
    np.abs(df_encoded['src_bytes'] - df_encoded['dst_bytes']) / (df_encoded['src_bytes'] + df_encoded['dst_bytes'] + 1),
    0
)
print("  ✓ Feature 2: connection_imbalance = |src_bytes - dst_bytes| / (src_bytes + dst_bytes)")

# Feature 3: Service Concentration Rate
df_encoded['service_concentration'] = df_encoded['same_srv_rate'] * df_encoded['srv_count'] / (df_encoded['count'] + 1)
print("  ✓ Feature 3: service_concentration = same_srv_rate * srv_count / count")

# Feature 4: Error Rate Ratio
df_encoded['error_rate_ratio'] = (df_encoded['serror_rate'] + df_encoded['rerror_rate']) / 2
print("  ✓ Feature 4: error_rate_ratio = (serror_rate + rerror_rate) / 2")

# Feature 5: Host Activity Score
df_encoded['host_activity_score'] = (
    df_encoded['dst_host_count'] * df_encoded['dst_host_same_srv_rate'] * 
    (1 - df_encoded['dst_host_serror_rate'])
)
print("  ✓ Feature 5: host_activity_score = dst_host_count * dst_host_same_srv_rate * (1 - dst_host_serror_rate)")

# ============================================================================
# STEP 7: INTERACTION FEATURES
# ============================================================================
print("\n[STEP 7] Creating Interaction Features...")

# Interaction 1: Duration x Count
df_encoded['duration_count_interaction'] = df_encoded['duration'] * df_encoded['count']
print("  ✓ Interaction 1: duration_count_interaction = duration * count")

# Interaction 2: Failed logins x Root shell attempts
df_encoded['security_risk_score'] = df_encoded['num_failed_logins'] * (df_encoded['root_shell'] + df_encoded['su_attempted'])
print("  ✓ Interaction 2: security_risk_score = num_failed_logins * (root_shell + su_attempted)")

# Interaction 3: Error rates product
df_encoded['combined_error_rate'] = df_encoded['serror_rate'] * df_encoded['rerror_rate']
print("  ✓ Interaction 3: combined_error_rate = serror_rate * rerror_rate")

# ============================================================================
# STEP 8: PREPARE DATA FOR MODELING (BEFORE NORMALIZATION)
# ============================================================================
print("\n[STEP 8] Preparing Data for Modeling...")

# Select features for modeling
feature_cols = [col for col in df_encoded.columns 
                if col not in ['label', 'attack_type', 'target']]

X_before = df_encoded[feature_cols].copy()
y = df_encoded['target'].copy()

print(f"  Features shape: {X_before.shape}")
print(f"  Target shape: {y.shape}")

# Split data
X_train_before, X_test_before, y_train, y_test = train_test_split(
    X_before, y, test_size=0.3, random_state=42, stratify=y
)

print(f"  Training set: {X_train_before.shape[0]:,} samples")
print(f"  Testing set: {X_test_before.shape[0]:,} samples")

# ============================================================================
# STEP 9: NORMALIZATION TECHNIQUES
# ============================================================================
print("\n[STEP 9] Applying Normalization Techniques...")

# Technique 1: Min-Max Normalization
print("\n  Technique 1: Min-Max Normalization (scaling to [0, 1])")
minmax_scaler = MinMaxScaler()
X_train_minmax = pd.DataFrame(
    minmax_scaler.fit_transform(X_train_before),
    columns=X_train_before.columns,
    index=X_train_before.index
)
X_test_minmax = pd.DataFrame(
    minmax_scaler.transform(X_test_before),
    columns=X_test_before.columns,
    index=X_test_before.index
)
print("  ✓ Min-Max normalization applied")

# Technique 2: Z-Score Standardization
print("\n  Technique 2: Z-Score Standardization (mean=0, std=1)")
standard_scaler = StandardScaler()
X_train_standard = pd.DataFrame(
    standard_scaler.fit_transform(X_train_before),
    columns=X_train_before.columns,
    index=X_train_before.index
)
X_test_standard = pd.DataFrame(
    standard_scaler.transform(X_test_before),
    columns=X_test_before.columns,
    index=X_test_before.index
)
print("  ✓ Z-Score standardization applied")

# ============================================================================
# STEP 10: DIMENSIONALITY REDUCTION (PCA - BONUS)
# ============================================================================
print("\n[STEP 10] Applying Dimensionality Reduction (PCA)...")

# Apply PCA to reduce dimensions while retaining 95% variance
pca = PCA(n_components=0.95, random_state=42)
X_train_pca = pca.fit_transform(X_train_standard)
X_test_pca = pca.transform(X_test_standard)

print(f"  Original dimensions: {X_train_standard.shape[1]}")
print(f"  Reduced dimensions: {X_train_pca.shape[1]}")
print(f"  Variance explained: {pca.explained_variance_ratio_.sum():.4f}")

# ============================================================================
# STEP 11: MODEL TRAINING AND EVALUATION
# ============================================================================
print("\n[STEP 11] Training Models and Comparing Performance...")

def evaluate_model(model, X_train, X_test, y_train, y_test, model_name):
    """Train and evaluate a model"""
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    results = {
        'Model': model_name,
        'Accuracy': accuracy_score(y_test, y_pred),
        'Precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
        'Recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
        'F1-Score': f1_score(y_test, y_pred, average='weighted', zero_division=0)
    }
    return results

# Models to compare
models = [
    (RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1), "Random Forest"),
    (DecisionTreeClassifier(random_state=42, max_depth=10), "Decision Tree")
]

results_list = []

print("\n  Evaluating models with different preprocessing approaches...")

for model, model_name in models:
    print(f"\n  {model_name}:")
    
    # Before normalization
    print("    - Before normalization...")
    results = evaluate_model(
        model.__class__(**model.get_params()),
        X_train_before, X_test_before, y_train, y_test,
        f"{model_name} (Before)"
    )
    results_list.append(results)
    
    # After Min-Max normalization
    print("    - After Min-Max normalization...")
    results = evaluate_model(
        model.__class__(**model.get_params()),
        X_train_minmax, X_test_minmax, y_train, y_test,
        f"{model_name} (Min-Max)"
    )
    results_list.append(results)
    
    # After Z-Score standardization
    print("    - After Z-Score standardization...")
    results = evaluate_model(
        model.__class__(**model.get_params()),
        X_train_standard, X_test_standard, y_train, y_test,
        f"{model_name} (Z-Score)"
    )
    results_list.append(results)
    
    # After PCA
    print("    - After PCA...")
    results = evaluate_model(
        model.__class__(**model.get_params()),
        X_train_pca, X_test_pca, y_train, y_test,
        f"{model_name} (PCA)"
    )
    results_list.append(results)

# ============================================================================
# STEP 12: RESULTS SUMMARY
# ============================================================================
print("\n[STEP 12] Results Summary...")

results_df = pd.DataFrame(results_list)
print("\nPerformance Comparison:")
print(results_df.to_string(index=False))

# Save results to CSV
results_df.to_csv('model_performance_results.csv', index=False)
print("\n✓ Results saved to 'model_performance_results.csv'")

# ============================================================================
# STEP 13: VISUALIZATION
# ============================================================================
print("\n[STEP 13] Generating Visualizations...")

# Create visualizations
fig, axes = plt.subplots(2, 2, figsize=(15, 12))

# Plot 1: Model Accuracy Comparison
ax1 = axes[0, 0]
results_df_sorted = results_df.sort_values('Accuracy')
ax1.barh(results_df_sorted['Model'], results_df_sorted['Accuracy'])
ax1.set_xlabel('Accuracy')
ax1.set_title('Model Accuracy Comparison')
ax1.set_xlim([0.9, 1.0])
for i, v in enumerate(results_df_sorted['Accuracy']):
    ax1.text(v, i, f' {v:.4f}', va='center')

# Plot 2: F1-Score Comparison
ax2 = axes[0, 1]
results_df_sorted = results_df.sort_values('F1-Score')
ax2.barh(results_df_sorted['Model'], results_df_sorted['F1-Score'])
ax2.set_xlabel('F1-Score')
ax2.set_title('Model F1-Score Comparison')
ax2.set_xlim([0.9, 1.0])
for i, v in enumerate(results_df_sorted['F1-Score']):
    ax2.text(v, i, f' {v:.4f}', va='center')

# Plot 3: Attack Type Distribution
ax3 = axes[1, 0]
attack_counts = df['attack_type'].value_counts()
ax3.pie(attack_counts, labels=attack_counts.index, autopct='%1.1f%%', startangle=90)
ax3.set_title('Attack vs Normal Distribution')

# Plot 4: Feature Importance (Random Forest)
ax4 = axes[1, 1]
rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf_model.fit(X_train_standard, y_train)
feature_importance = pd.DataFrame({
    'feature': X_train_standard.columns,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False).head(15)

ax4.barh(feature_importance['feature'], feature_importance['importance'])
ax4.set_xlabel('Importance')
ax4.set_title('Top 15 Feature Importance (Random Forest)')
ax4.invert_yaxis()

plt.tight_layout()
plt.savefig('preprocessing_results.png', dpi=300, bbox_inches='tight')
print("✓ Visualizations saved to 'preprocessing_results.png'")

# ============================================================================
# STEP 14: DETAILED STATISTICS FOR REPORT
# ============================================================================
print("\n[STEP 14] Generating Detailed Statistics...")

# Save correlation matrix of new features
new_features = ['data_transfer_rate', 'connection_imbalance', 'service_concentration',
                'error_rate_ratio', 'host_activity_score', 'duration_count_interaction',
                'security_risk_score', 'combined_error_rate']

correlation_matrix = df_encoded[new_features + ['target']].corr()
print("\nCorrelation of new features with target:")
print(correlation_matrix['target'].sort_values(ascending=False))

# Save feature statistics
feature_stats = df_encoded[new_features].describe()
feature_stats.to_csv('feature_statistics.csv')
print("\n✓ Feature statistics saved to 'feature_statistics.csv'")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print(f"✓ Dataset processed: {len(df):,} records")
print(f"✓ Original features: 41")
print(f"✓ New engineered features: 8")
print(f"✓ Total features after engineering: {X_before.shape[1]}")
print(f"✓ Features after PCA: {X_train_pca.shape[1]}")
print(f"\n✓ Best performing model: {results_df.loc[results_df['Accuracy'].idxmax(), 'Model']}")
print(f"  - Accuracy: {results_df['Accuracy'].max():.4f}")
print(f"  - F1-Score: {results_df.loc[results_df['Accuracy'].idxmax(), 'F1-Score']:.4f}")
print("\n" + "="*80)
print("All analysis complete! Check the following files:")
print("  - model_performance_results.csv")
print("  - preprocessing_results.png")
print("  - feature_statistics.csv")
print("="*80)
