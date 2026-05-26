import pandas as pd
import numpy as np

try:
    runs = []
    for i in range(1, 6):
        # حرف r قبل المسار يحل مشكلة الـ \F
        df = pd.read_csv(fr'D:\Fruits\database\eval_results_api_IRSV{i}.csv') 
        
        # نستخدم المسار الكامل (image_path) بدلاً من قص اسم الملف!
        df = df[['image_path', 'pred_score']].rename(columns={'pred_score': f'score_run{i}'})
        runs.append(df)

    # دمج الملفات الخمسة في جدول واحد بناءً على المسار الكامل
    merged_df = runs[0]
    for i in range(1, 5):
        merged_df = pd.merge(merged_df, runs[i], on='image_path')

    # التأكد من أن الأرقام صحيحة رياضياً
    score_cols = [f'score_run{i}' for i in range(1, 6)]
    for col in score_cols:
        merged_df[col] = pd.to_numeric(merged_df[col], errors='coerce')

    # حساب الانحراف المعياري (Standard Deviation) لكل صورة عبر الـ 5 محاولات
    merged_df['std_dev'] = merged_df[score_cols].std(axis=1)

    # حساب متوسط الانحراف المعياري (Mean Standard Deviation)
    mean_std = merged_df['std_dev'].mean()

    print(f"Total Unique Images Evaluated: {len(merged_df)}")
    print(f"✅ True Inter-Run Consistency Variance (IRSV): {mean_std:.2f}")
    
    if mean_std < 5.0:
        print("Conclusion: System is RELIABLE (< 5.0)")
    else:
        print("Conclusion: Variance is > 5.0, address as limitation.")

except Exception as e:
    print(f"Error: {e}")