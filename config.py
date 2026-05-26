"""
=============================================================================
 Backend Configuration
 Loads settings from environment variables (.env file)
=============================================================================
"""

import os
from dotenv import load_dotenv

load_dotenv()

# == Qwen3-VL via DashScope API ================================================

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
DASHSCOPE_BASE_URL = os.getenv(
    "DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"
)
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-vl-max-latest")
MAX_TOKENS = 1024
TEMPERATURE = 0.1

# == JWT Authentication ========================================================

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fruits-app-jwt-secret-change-this")
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440")
)

# == Database ==================================================================

DATABASE_URL = "sqlite:///./freshness_app.db"

# == Freshness Grading ========================================================

FRESHNESS_GRADES = {
    "Prime":       {"min_score": 86, "max_score": 100, "color": "#2ecc71"},
    "Mature":      {"min_score": 61, "max_score": 85,  "color": "#f39c12"},
    "Near Expiry": {"min_score": 36, "max_score": 60,  "color": "#e67e22"},
    "Spoiled":     {"min_score": 0,  "max_score": 35,  "color": "#e74c3c"},
}

# == Dynamic Pricing Rules ====================================================

PRICING_RULES = {
    "Prime":       {"discount_min": 0,   "discount_max": 0,   "label": "Full Price"},
    "Mature":      {"discount_min": 10,  "discount_max": 15,  "label": "Small Discount"},
    "Near Expiry": {"discount_min": 30,  "discount_max": 50,  "label": "Significant Discount"},
    "Spoiled":     {"discount_min": 100, "discount_max": 100, "label": "Remove from Sale"},
}

# == Default Base Prices (IDR) ================================================

DEFAULT_BASE_PRICES = {
    "Banana":       15_000,
    "Tomato":       12_000,
    "Leafy Greens": 10_000,
    "Unknown":      10_000,
}

# == Supported Produce Types ==================================================

SUPPORTED_PRODUCE = ["Banana", "Tomato", "Leafy Greens"]

# == Application ===============================================================

APP_TITLE = "Freshness-Based Dynamic Pricing System"
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
