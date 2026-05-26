import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix

# 1. Load your data
df = pd.read_csv('D:\Fruits\database\eval_results_apiNo2.csv')

# 2. Define the exact order of your grades
labels = ['Prime', 'Mature', 'Near Expiry', 'Spoiled']

# 3. Create the confusion matrix
cm = confusion_matrix(df['true_grade'], df['pred_grade'], labels=labels)

# 4. Plot it using seaborn
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
            xticklabels=labels, yticklabels=labels,
            annot_kws={"size": 14}) # Makes the numbers bigger

# 5. Add academic titles and labels
plt.title('Confusion Matrix of Freshness Grading', fontsize=16, pad=20)
plt.ylabel('True Freshness Grade', fontsize=14, fontweight='bold')
plt.xlabel('AI Predicted Grade', fontsize=14, fontweight='bold')
plt.xticks(fontsize=12)
plt.yticks(fontsize=12, rotation=0)

# 6. Save the image to your computer
plt.tight_layout()
plt.savefig('confusion_matrix_heatmap.png', dpi=300) # dpi=300 makes it high quality for printing
print("✅ Heatmap saved successfully as 'confusion_matrix_heatmap.png'!")