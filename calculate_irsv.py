import pandas as pd

# 1. Load both runs
try:
    run1 = pd.read_csv('D:\\Fruits\\database\\eval_results_apiNo1.csv')
    run2 = pd.read_csv('D:\\Fruits\\database\\eval_results_apiNo2.csv')
except FileNotFoundError:
    print("Error: Make sure both eval_results_apiNo1.csv and eval_results_apiNo2.csv are in the folder.")
    exit()

matches = (run1['pred_grade'] == run2['pred_grade']).sum()
total_images = len(run1)

consistency_rate = (matches / total_images) * 100
variance = 100 - consistency_rate

print(f"Total Images Compared: {total_images}")
print(f"Exact Matches between Run 1 and Run 2: {matches}")
print(f"\n✅ INTER-RUN CONSISTENCY RATE: {consistency_rate:.2f}%")
print(f"📉 CONSISTENCY VARIANCE (How often it changed its mind): {variance:.2f}%")