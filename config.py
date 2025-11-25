

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LLM Provider Selection
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()  # "openai" | "openrouter" | "gemini"

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_TOKENS = 800
TEMPERATURE = 0.1

# OpenRouter Configuration (alternative provider)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/anthropic/claude-3.5-sonnet")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Tesseract Configuration
TESSERACT_PATH = os.getenv("TESSERACT_PATH")
DEFAULT_TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Streamlit Configuration
PAGE_TITLE = "Packaged Food Quality Checker"
PAGE_ICON = "🍎"
LAYOUT = "wide"

# Supported Image Formats
SUPPORTED_FORMATS = ['png', 'jpg', 'jpeg']

# Health Score Thresholds
HEALTH_SCORE_THRESHOLDS = {
    "excellent": 8,
    "good": 6,
    "moderate": 4,
    "poor": 1
}

# Consumption Level Colors
CONSUMPTION_LEVEL_COLORS = {
    "safe_daily": "🟢",
    "moderate": "🟡", 
    "occasional": "🟠",
    "avoid": "🔴"
}

# LLM Prompt Template - optimized for efficiency and accuracy
INGREDIENT_ANALYSIS_PROMPT = """
You are a food safety expert. Analyze this ingredient list and provide a health assessment.

INGREDIENTS: {ingredients_text}

TASK: Return ONLY valid JSON in this exact format:
{{
    "safe_ingredients": ["natural ingredient1", "natural ingredient2"],
    "harmful_ingredients": [
        {{
            "ingredient": "problematic_ingredient",
            "reason": "specific health concern (max 15 words)"
        }}
    ],
    "consumption_level": "safe_daily|moderate|occasional|avoid",
    "health_score": 1-10,
    "recommendation": "specific actionable advice",
    "overall_assessment": "brief health summary"
}}

ANALYSIS RULES:
1. RED FLAGS (score 1-4): Artificial colors (E-numbers), trans fats, hydrogenated oils, high-fructose corn syrup, sodium benzoate, BHT/BHA, nitrites, MSG, aspartame, excessive sodium (>500mg per serving)
2. CONCERNS (score 5-6): Preservatives, artificial sweeteners, processed oils, refined sugars, food dyes
3. NEUTRAL (score 7-8): Natural preservatives, moderate processing, some additives
4. EXCELLENT (score 9-10): Whole foods, minimal processing, organic ingredients, no artificial additives

SCORING CRITERIA:
- Count red flags: 0=9-10, 1-2=7-8, 3-4=5-6, 5+=1-4
- Natural ingredients boost score
- Processing level affects score
- Allergen warnings are neutral

CONSUMPTION LEVELS:
- safe_daily: Score 8-10, minimal concerns
- moderate: Score 6-7, some processed ingredients
- occasional: Score 4-5, multiple concerns
- avoid: Score 1-3, many red flags

Return only JSON. Be precise and evidence-based.
"""

# System Message for OpenAI
SYSTEM_MESSAGE = "You are a food safety expert specializing in ingredient analysis. Provide evidence-based health assessments with specific scoring criteria. Focus on safety, processing level, and nutritional quality."

# Error Messages
ERROR_MESSAGES = {
    "ocr_failed": "Failed to extract text from image. Please try a clearer image.",
    "llm_failed": "AI analysis failed. Please check your API key and try again.",
    "json_parse_failed": "Failed to parse LLM response. Please try again.",
    "api_key_missing": "OpenAI API key not found. Please check your .env file.",
    "openrouter_key_missing": "OpenRouter API key not found. Set OPENROUTER_API_KEY in .env.",
    "gemini_key_missing": "Gemini API key not found. Set GEMINI_API_KEY in .env."
}

# Success Messages
SUCCESS_MESSAGES = {
    "ocr_completed": "✅ OCR completed successfully!",
    "ai_analysis_completed": "✅ AI analysis completed!"
}
