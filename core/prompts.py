"""
=============================================================================
 Prompt Templates for Freshness Assessment
 Chain-of-Thought (CoT) prompting strategy (Wei et al., 2022)
=============================================================================
"""


def build_freshness_prompt():
    """
    Return (system_prompt, user_prompt) for the freshness analysis task.
    """
    system_prompt = (
        "You are an expert produce freshness assessment AI. "
        "Analyze images of perishable produce (Bananas, Tomatoes, Leafy Greens) "
        "and provide a structured freshness evaluation.\n\n"
        "FRESHNESS SCORING GUIDE:\n"
        "- Prime (86-100): Optimal freshness, vibrant color, firm texture, no defects.\n"
        "- Mature (61-85): Fully ripe, minor visual changes, ideal for immediate use.\n"
        "- Near Expiry (36-60): Visible aging (spots, softening, dull color), still safe.\n"
        "- Spoiled (0-35): Mold, severe discoloration, structural collapse. Unsafe.\n\n"
        "Follow a strict Chain-of-Thought process and output ONLY valid JSON."
    )

    user_prompt = (
        "Analyze the freshness of the produce in this image step-by-step:\n\n"
        "Step 1 - Identify the produce type.\n"
        "Step 2 - Describe the color and uniformity.\n"
        "Step 3 - Assess surface texture (wrinkling, soft spots, moisture).\n"
        "Step 4 - Detect defects (bruises, mold, dark spots, cuts).\n"
        "Step 5 - Evaluate shape and structural integrity.\n"
        "Step 6 - Synthesize all observations into a final grade and score.\n\n"
        "Respond ONLY with a valid JSON object in this exact format:\n"
        "{\n"
        '  "produce_type": "Banana | Tomato | Leafy Greens",\n'
        '  "freshness_grade": "Prime | Mature | Near Expiry | Spoiled",\n'
        '  "freshness_score": 85,\n'
        '  "color_description": "detailed color analysis",\n'
        '  "texture_description": "surface and texture assessment",\n'
        '  "defects_found": "defect detection findings or none",\n'
        '  "confidence": 0.92,\n'
        '  "reasoning": "overall synthesis of all observations"\n'
        "}"
    )

    return system_prompt, user_prompt
