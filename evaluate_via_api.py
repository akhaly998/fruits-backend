import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from tqdm import tqdm

# --- Configuration ---
API_BASE_URL = "http://127.0.0.1:8000"
MANIFEST_PATH = Path(r"D:\Fruits\database\test_IRSV1.csv")
RESULTS_PATH = Path(r"D:\Fruits\database\eval_results_api_IRSV5.csv")

# You need a valid user account in your database for this to work
USERNAME = "test"
PASSWORD = "test123"
EMAIL = "test@example.com"


def get_auth_token() -> str:
    print("Authenticating with API...")
    login_data = {"username": USERNAME, "password": PASSWORD}
    response = requests.post(f"{API_BASE_URL}/auth/login", json=login_data)

    if response.status_code == 200:
        return response.json().get("access_token")

    print("User not found, attempting to register...")
    reg_data = {"username": USERNAME, "email": EMAIL, "password": PASSWORD}
    reg_response = requests.post(f"{API_BASE_URL}/auth/register", json=reg_data)

    if reg_response.status_code == 201:
        response = requests.post(f"{API_BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            return response.json().get("access_token")

    print(f"Failed to authenticate. Status: {response.status_code}\n{response.text}")
    sys.exit(1)


def evaluate_api() -> None:
    if not MANIFEST_PATH.exists():
        print(f"Error: Could not find manifest at {MANIFEST_PATH}")
        sys.exit(1)

    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}

    print(f"Loading test manifest from {MANIFEST_PATH}...")
    df_manifest = pd.read_csv(MANIFEST_PATH)
    base_dir = MANIFEST_PATH.parent

    results = []

    for _, row in tqdm(
        df_manifest.iterrows(),
        total=len(df_manifest),
        desc="Evaluating via API",
    ):
        img_path = str(row.get("image_path", row.get("filepath", ""))).strip()
        true_produce_type = str(
            row.get("true_produce_type", row.get("true_type", "Unknown"))
        ).strip()
        true_grade = str(
            row.get("true_freshness_grade", row.get("true_grade", "Unknown"))
        ).strip()
        base_price = float(row.get("base_price", 0)) if "base_price" in row else 0.0
        true_final_price = (
            float(row.get("true_final_price", 0)) if "true_final_price" in row else 0.0
        )

        record = {
            "image_path": img_path,
            "true_type": true_produce_type,
            "pred_type": None,
            "type_correct": 0,
            "true_grade": true_grade,
            "pred_grade": None,
            "grade_correct": 0,
            "pred_score": None,
            "confidence": None,
            "base_price": base_price,
            "true_final_price": true_final_price,
            "pred_final_price": None,
            "price_error": None,
            "latency_ms": None,
            "error": None,
        }

        if img_path and not os.path.isabs(img_path):
            img_path = str(base_dir / img_path)

        if not img_path or not os.path.exists(img_path):
            record["error"] = "File not found"
            results.append(record)
            continue

        try:
            with open(img_path, "rb") as f:
                files = {"image": (os.path.basename(img_path), f, "image/jpeg")}
                start_time = time.time()
                response = requests.post(
                    f"{API_BASE_URL}/analyze/",
                    headers=headers,
                    files=files,
                )
                req_latency = (time.time() - start_time) * 1000

            if response.status_code == 200:
                data = response.json()
                freshness = data.get("freshness", {})
                pricing = data.get("pricing", {})

                record["pred_type"] = freshness.get("produce_type")
                record["pred_grade"] = freshness.get("freshness_grade")
                record["pred_score"] = freshness.get("freshness_score")
                record["confidence"] = freshness.get("confidence")
                record["pred_final_price"] = pricing.get("final_price")
                record["latency_ms"] = data.get("latency_ms", req_latency)

                if record["true_type"] and record["pred_type"]:
                    record["type_correct"] = (
                        1
                        if record["true_type"].lower()
                        == record["pred_type"].lower()
                        else 0
                    )
                if record["true_grade"] and record["pred_grade"]:
                    record["grade_correct"] = (
                        1
                        if record["true_grade"].lower()
                        == record["pred_grade"].lower()
                        else 0
                    )
                if record["pred_final_price"] is not None:
                    record["price_error"] = abs(
                        record["true_final_price"] - record["pred_final_price"]
                    )
            else:
                record["error"] = f"API Error {response.status_code}: {response.text}"

        except Exception as exc:
            record["error"] = str(exc)

        results.append(record)

    df_results = pd.DataFrame(results)

    valid_results = df_results[df_results["error"].isnull()]
    if not valid_results.empty:
        grade_accuracy = valid_results["grade_correct"].mean() * 100
        type_accuracy = valid_results["type_correct"].mean() * 100
        print("\n==== API Evaluation Complete ====")
        print(
            f"Total Attempted: {len(df_results)} | Successful Calls: {len(valid_results)}"
        )
        print(
            "Type Classification Accuracy: "
            f"{type_accuracy:.1f}% | Grade-Level Agreement: {grade_accuracy:.1f}%"
        )

    df_results.to_csv(RESULTS_PATH, index=False)
    print(f"\nDetailed API results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    evaluate_api()
