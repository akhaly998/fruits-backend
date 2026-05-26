import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report
import numpy as np

# 1. Load Data
df = pd.read_csv('D:\Fruits\database\eval_results_apiNo2.csv')
total_images = len(df)
print(f"Total N = {total_images}\n")

# 2. Sample Size & Accuracy per Grade (Point 2)
print("--- Distribution and Accuracy by Grade ---")
grade_metrics = df.groupby('true_grade')['grade_correct'].agg(['count', 'mean'])
grade_metrics['mean'] = grade_metrics['mean'] * 100
for index, row in grade_metrics.iterrows():
    print(f"{index}: N={int(row['count'])}, Accuracy={row['mean']:.2f}%")

# 3. Precision, Recall, F1-Score (Point 3)
print("\n--- Classification Report (Precision, Recall, F1) ---")
# This automatically calculates everything based on true vs predicted
print(classification_report(df['true_grade'], df['pred_grade']))

# 4. Confusion Matrix (Point 1)
print("\n--- Confusion Matrix ---")
labels = ['Prime', 'Mature', 'Near Expiry', 'Spoiled']
cm = confusion_matrix(df['true_grade'], df['pred_grade'], labels=labels)
cm_df = pd.DataFrame(cm, index=[f"True_{l}" for l in labels], columns=[f"Pred_{l}" for l in labels])
print(cm_df)

# 5. Score MAE (Point 4)
print("\n--- Mean Absolute Error (MAE) ---")
# Reference midpoints defined in your Chapter 3
midpoints = {'Prime': 92, 'Mature': 72, 'Near Expiry': 47, 'Spoiled': 17}

# Map the true grades to their numerical midpoints
df['true_score_midpoint'] = df['true_grade'].map(midpoints)

# Check if you have a predicted score column from Qwen
if 'pred_score' in df.columns:
    df['pred_score'] = pd.to_numeric(df['pred_score'], errors='coerce')
    mae = np.abs(df['true_score_midpoint'] - df['pred_score']).mean()
    print(f"Overall MAE: {mae:.2f}")
else:
    print("Column 'pred_score' not found in CSV. Cannot calculate MAE.")

print(f"Overall Accuracy: {207/234*100:.2f}%")

# From your confusion matrix
mature_total = 66
near_expiry_total = 55

# Correctly identified as Mature OR Near Expiry (not spoiled, not misclassified as Prime)
mature_correctly_flagged = 48  # True Mature predicted as Mature
near_expiry_correctly_flagged = 51  # True Near Expiry predicted as Near Expiry

# Some definitions also count adjacent-grade detections — adjust if needed
total_transitional = mature_total + near_expiry_total
correctly_flagged = mature_correctly_flagged + near_expiry_correctly_flagged

TMR = (correctly_flagged / total_transitional) * 100
print(f"TMR: {TMR:.2f}%")



near_expiry_recall = 51 / 55          # 0.9273
revenue_recovered_per_item = 1 - 0.40  # 0.60 (60% of base price)

RRR = near_expiry_recall * revenue_recovered_per_item * 100
print(f"RRR: {RRR:.2f}%")