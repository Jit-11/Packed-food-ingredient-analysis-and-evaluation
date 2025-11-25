"""
Utility functions for the Packaged Food Quality Checker application.
Contains helper functions for OCR, LLM analysis, and data processing.
"""

import pytesseract
from PIL import Image
import json
import re
import requests

import cv2
import numpy as np
from PIL import Image, ImageOps

from openai import OpenAI
import google.generativeai as genai

from config import (
    LLM_PROVIDER,
    OPENAI_API_KEY, OPENAI_MODEL, MAX_TOKENS, TEMPERATURE,
    OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_BASE_URL,
    GEMINI_API_KEY, GEMINI_MODEL,
    INGREDIENT_ANALYSIS_PROMPT, SYSTEM_MESSAGE,
    ERROR_MESSAGES, SUCCESS_MESSAGES, CONSUMPTION_LEVEL_COLORS,
    HEALTH_SCORE_THRESHOLDS
)

# Initialize clients conditionally
openai_client = None
if LLM_PROVIDER == "openai":
    openai_client = OpenAI(api_key=OPENAI_API_KEY)

if LLM_PROVIDER == "gemini":
    if not GEMINI_API_KEY:
        raise RuntimeError(ERROR_MESSAGES["gemini_key_missing"])
    genai.configure(api_key=GEMINI_API_KEY)

def configure_tesseract():
    """Configure Tesseract path if needed"""
    try:
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        try:
            pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False

def preprocess_image_for_ocr(pil_image, invert=False):
    # Convert PIL image to OpenCV format
    cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

    # Convert to grayscale
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

    # Resize if too small (helps Tesseract with tiny fonts)
    h, w = gray.shape
    if w < 600:
        scale = 600 / w
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)

    # Contrast enhancement (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    denoised = cv2.bilateralFilter(enhanced, 9, 75, 75)

    kernel = np.array([[0, -1, 0],
                       [-1, 5, -1],
                       [0, -1, 0]])
    sharpened = cv2.filter2D(denoised, -1, kernel)

    # Apply Otsu's thresholding (binarization)
    _, thresh = cv2.threshold(sharpened, 0, 255,
                              cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Morphological operations (remove noise, enhance text)
    kernel = np.ones((1, 1), np.uint8)
    processed = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    processed = cv2.morphologyEx(processed, cv2.MORPH_CLOSE, kernel)

    # Optional inversion (for white text on dark background)
    if invert:
        processed = cv2.bitwise_not(processed)

    # Convert back to PIL for pytesseract
    return Image.fromarray(processed)


def extract_text_from_image(image):
    """
    Extract text from image using OCR with preprocessing
    """
    try:
        if not configure_tesseract():
            raise Exception("Tesseract OCR not accessible. Please check installation.")

        if image.mode != 'RGB':
            image = image.convert('RGB')

        # ✅ Preprocess image before OCR
        processed_img = preprocess_image_for_ocr(image)

        # OCR
        text = pytesseract.image_to_string(processed_img, config="--psm 6")
        return text.strip()
    except Exception as e:
        raise Exception(f"Error during OCR: {str(e)}")

def _normalize_token(tok):
    if tok is None:
        return ""
    tok = str(tok).strip().lower()
    tok = re.sub(r'^[^\w]+|[^\w]+$', '', tok)  # remove punctuation around word
    return tok

def detect_ingredients_with_boxes(image, keywords=None):
    """
    Detect ingredient keywords from an image, draw bounding boxes, and return results.
    """

    if not configure_tesseract():
        raise Exception("Tesseract OCR not accessible. Please check installation.")

    if image.mode != "RGB":
        image = image.convert("RGB")

    # Preprocess image (Tesseract works better on cleaned images)
    processed_img = preprocess_image_for_ocr(image)

    # Convert to numpy arrays
    orig_np = np.array(image)
    proc_np = np.array(processed_img)

    # Use a color image for drawing
    cv_img = cv2.cvtColor(orig_np.copy(), cv2.COLOR_RGB2BGR)

    # OCR text with bounding boxes
    ocr_data = pytesseract.image_to_data(processed_img, output_type=pytesseract.Output.DICT)

    # Default keyword list
    if keywords is None:
        keywords = [
            "sugar", "salt", "oil", "milk", "gluten", "preservative", "flour",
            "corn", "wheat", "soy", "starch", "color", "flavor", "flavour",
            "additive", "honey", "cocoa", "butter", "cream"
        ]

    # Normalize keywords
    if isinstance(keywords, str):
        keywords = [keywords.lower()]
    keywords = set(k.lower() for k in keywords if k)

    found_ingredients = set()

    # Compute scaling factors (in case preprocessing resized the image)
    proc_h, proc_w = proc_np.shape[:2]
    orig_h, orig_w = orig_np.shape[:2]
    scale_x = orig_w / proc_w if proc_w else 1.0
    scale_y = orig_h / proc_h if proc_h else 1.0

    # Loop through OCR results
    for i, word in enumerate(ocr_data["text"]):
        token = _normalize_token(word)
        if not token:
            continue

        # Match keywords (partial match allowed)
        matched = None
        for k in keywords:
            if k in token or token in k:
                matched = k
                break
        if not matched:
            continue

        # Extract bounding box and scale to original image
        try:
            left = int(ocr_data["left"][i])
            top = int(ocr_data["top"][i])
            width = int(ocr_data["width"][i])
            height = int(ocr_data["height"][i])
        except Exception:
            continue

        x = int(round(left * scale_x))
        y = int(round(top * scale_y))
        w_ = int(round(width * scale_x))
        h_ = int(round(height * scale_y))

        # Clip coordinates
        x = max(0, min(x, orig_w - 1))
        y = max(0, min(y, orig_h - 1))
        w_ = max(1, min(w_, orig_w - x))
        h_ = max(1, min(h_, orig_h - y))

        # Draw green box + label background
        cv2.rectangle(cv_img, (x, y), (x + w_, y + h_), (0, 255, 0), 2)
        label = matched
        (tw, th), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        cv2.rectangle(cv_img, (x, max(0, y - th - 6)), (x + tw + 6, y), (0, 255, 0), -1)
        cv2.putText(cv_img, label, (x + 3, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)

        found_ingredients.add(matched)

    annotated_image = Image.fromarray(cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB))

    return {
        "found_ingredients": sorted(list(found_ingredients)),
        "annotated_image": annotated_image
    }

def process_image_with_visual_and_llm(image, keywords=None):
   
    try:
        # Step 1: Visual detection
        detection = detect_ingredients_with_boxes(image, keywords)
        found = detection["found_ingredients"]
        annotated_img = detection["annotated_image"]

        # Step 2: OCR text
        ocr_text = extract_text_from_image(image)

        # Step 3: LLM analysis
        llm_result = analyze_ingredients_with_llm(ocr_text)

        return {
            "found_ingredients": found,
            "annotated_image": annotated_img,
            "ocr_text": ocr_text,
            "llm_analysis": llm_result
        }

    except Exception as e:
        raise Exception(f"Error in visual + LLM pipeline: {str(e)}")


def call_openai(formatted_prompt):
    response = openai_client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_MESSAGE},
            {"role": "user", "content": formatted_prompt}
        ],
        max_tokens=MAX_TOKENS,
        temperature=TEMPERATURE
    )
    return response.choices[0].message.content

def call_openrouter(formatted_prompt):
    if not OPENROUTER_API_KEY:
        raise Exception(ERROR_MESSAGES["openrouter_key_missing"])
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost",
        "X-Title": "PackedFoodAssesment"
    }
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_MESSAGE},
            {"role": "user", "content": formatted_prompt}
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS
    }
    resp = requests.post(f"{OPENROUTER_BASE_URL}/chat/completions", headers=headers, json=payload, timeout=60)
    if resp.status_code != 200:
        raise Exception(f"OpenRouter error {resp.status_code}: {resp.text}")
    data = resp.json()
    return data["choices"][0]["message"]["content"]

def list_available_gemini_models():
    """List available Gemini models for debugging purposes"""
    try:
        models = genai.list_models()
        available_models = []
        for model in models:
            if 'generateContent' in model.supported_generation_methods:
                available_models.append(model.name.replace('models/', ''))
        return available_models
    except Exception as e:
        return [f"Error listing models: {str(e)}"]

def call_gemini(formatted_prompt):
    # Ensure GEMINI_MODEL does not include a leading "models/" prefix and try safe fallbacks
    requested = (GEMINI_MODEL or "gemini-1.5-flash").strip().replace("models/", "")

    candidates = [requested]
    # If a specific version is provided (e.g., -001/-002), also try the alias without version
    import re as _re
    if _re.search(r"-\d+$", requested):
        candidates.append(_re.sub(r"-\d+$", "", requested))
    
    # Updated fallback models - using currently available models
    fallback_models = [
        "gemini-2.5-flash",  # Latest flash model
        "gemini-1.5-flash",  # Previous generation flash
        "gemini-2.5-flash-lite-preview-06-17",  # Lite version
        "gemini-1.5-flash-8b"  # Smaller, faster model
    ]
    
    for alt in fallback_models:
        if alt not in candidates:
            candidates.append(alt)

    last_error = None
    for name in candidates:
        try:
            model = genai.GenerativeModel(name)
            full_prompt = f"System: {SYSTEM_MESSAGE}\n\nUser: {formatted_prompt}"
            response = model.generate_content(full_prompt)
            if response and hasattr(response, 'text') and response.text:
                return response.text
            last_error = Exception("Empty response from Gemini")
        except Exception as e:  # keep trying next candidate
            last_error = e
            continue

    # If all models failed, try to get available models for better error message
    try:
        available_models = list_available_gemini_models()
        available_str = ", ".join(available_models[:5])  # Show first 5 models
        raise Exception(f"Gemini failed after trying models: {candidates}. Last error: {last_error}. Available models: {available_str}")
    except Exception:
        raise Exception(f"Gemini failed after trying models: {candidates}. Last error: {last_error}")

def analyze_ingredients_with_llm(ingredients_text):
    """
    Analyze ingredients using the selected LLM provider
    """
    try:
        formatted_prompt = INGREDIENT_ANALYSIS_PROMPT.format(
            ingredients_text=ingredients_text
        )
        response_text = None

        provider = LLM_PROVIDER
        if provider == "openai":
            if not OPENAI_API_KEY:
                raise Exception(ERROR_MESSAGES["api_key_missing"])
            try:
                response_text = call_openai(formatted_prompt)
            except Exception:
                if OPENROUTER_API_KEY:
                    response_text = call_openrouter(formatted_prompt)
                else:
                    raise
        elif provider == "openrouter":
            response_text = call_openrouter(formatted_prompt)
        elif provider == "gemini":
            response_text = call_gemini(formatted_prompt)
        else:
            raise Exception(f"Unsupported LLM_PROVIDER: {provider}")

        result = parse_llm_response(response_text)
        try:
            result = calibrate_result_if_clearly_clean(ingredients_text, result)
        except Exception:
            pass
        return result
    except Exception as e:
        raise Exception(f"Error during LLM analysis: {str(e)}")

def _strip_keys(obj):
    """Recursively trim whitespace/newlines around dict keys."""
    if isinstance(obj, dict):
        new_obj = {}
        for k, v in obj.items():
            try:
                nk = str(k).strip()
            except Exception:
                nk = k
            new_obj[nk] = _strip_keys(v)
        return new_obj
    if isinstance(obj, list):
        return [_strip_keys(x) for x in obj]
    return obj

def parse_llm_response(response_text):
    """
    Parse JSON response from LLM (legacy schema)
    """
    try:
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            parsed_data = json.loads(json_str)
            if validate_analysis_result(parsed_data):
                return parsed_data
            else:
                raise ValueError("Invalid data structure in LLM response")
        else:
            raise ValueError("No JSON found in response")
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse LLM response: {str(e)}")
    except Exception as e:
        raise Exception(f"Error processing LLM response: {str(e)}")


def validate_analysis_result(data):
    required_fields = [
        "safe_ingredients", "harmful_ingredients", 
        "consumption_level", "health_score", 
        "recommendation", "overall_assessment"
    ]
    for field in required_fields:
        if field not in data:
            return False
    if not isinstance(data["safe_ingredients"], list):
        return False
    if not isinstance(data["harmful_ingredients"], list):
        return False
    if not isinstance(data["health_score"], (int, float)):
        return False
    if not (1 <= data["health_score"] <= 10):
        return False
    valid_levels = ["occasional", "avoid", "moderate", "safe_daily"]
    if data["consumption_level"] not in valid_levels:
        return False
    return True


def normalize_new_schema(data):
    """Attempt to coerce a near-correct object into the new schema types."""
    try:
        if not isinstance(data, dict):
            return None
        data = _strip_keys(data)
        # Alias mapping for common field names
        alias_map = {
            "overall_rating": ["overall_score", "rating", "score", "health_score"],
            "consumption_level": ["consumption", "level", "consumptionLevel"],
            "recommendation": ["advice", "suggestion"],
            "pros": ["positives", "good", "benefits"],
            "cons": ["negatives", "bad", "concerns", "harms"]
        }
        # Fill missing keys from aliases
        working = dict(data)
        for target, aliases in alias_map.items():
            if target not in working:
                for a in aliases:
                    if a in working:
                        working[target] = working[a]
                        break

        keys = set(working.keys())
        expected = {"overall_rating", "recommendation", "pros", "cons", "consumption_level"}
        if not expected.issubset(keys):
            return None
        normalized = dict(working)
        # Coerce overall_rating
        rating = normalized.get("overall_rating")
        if isinstance(rating, str):
            m = re.search(r"(\d+)", rating)
            if m:
                rating = int(m.group(1))
        if isinstance(rating, float):
            rating = int(round(rating))
        if not isinstance(rating, int):
            return None
        rating = max(1, min(10, rating))
        normalized["overall_rating"] = rating

        # Pros: ensure list of strings
        pros = normalized.get("pros")
        if isinstance(pros, list):
            pros = [str(p) for p in pros if p is not None]
        elif isinstance(pros, str) and pros.strip():
            pros = [pros.strip()]
        else:
            pros = []
        normalized["pros"] = pros

        # Cons: allow list of strings or dicts
        cons = normalized.get("cons")
        coerced_cons = []
        if isinstance(cons, list):
            for c in cons:
                if isinstance(c, dict) and "item" in c and "reason" in c:
                    coerced_cons.append({"item": str(c["item"]), "reason": str(c["reason"])})
                else:
                    coerced_cons.append({"item": str(c), "reason": "Potential concern"})
        elif isinstance(cons, str) and cons.strip():
            coerced_cons.append({"item": cons.strip(), "reason": "Potential concern"})
        normalized["cons"] = coerced_cons

        # consumption_level: normalize to allowed set
        level = str(normalized.get("consumption_level", "moderate")).lower().strip()
        mapping = {
            "safe daily": "safe_daily",
            "safe_daily": "safe_daily",
            "daily": "safe_daily",
            "moderate": "moderate",
            "occasionally": "occasional",
            "occasional": "occasional",
            "avoid": "avoid"
        }
        normalized["consumption_level"] = mapping.get(level, level if level in ["safe_daily","moderate","occasional","avoid"] else "moderate")
        return normalized
    except Exception:
        return None


def try_convert_legacy_schema(data):
    """Convert old schema to new schema if possible."""
    try:
        has_old = all(k in data for k in [
            "safe_ingredients", "harmful_ingredients", "consumption_level",
            "health_score", "recommendation", "overall_assessment"
        ])
        if not has_old:
            return None
        cons = []
        for item in data.get("harmful_ingredients", []):
            if isinstance(item, dict) and "ingredient" in item and "reason" in item:
                cons.append({"item": item["ingredient"], "reason": item["reason"]})
            else:
                cons.append({"item": str(item), "reason": "Potential concern"})
        pros = data.get("safe_ingredients", [])
        return {
            "overall_rating": data.get("health_score", 5),
            "recommendation": data.get("recommendation", ""),
            "pros": pros if isinstance(pros, list) else [],
            "cons": cons,
            "consumption_level": data.get("consumption_level", "moderate")
        }
    except Exception:
        return None

def calibrate_result_if_clearly_clean(ingredients_text, result):
    """
    Gently boost score and adjust level for obviously clean, short, natural ingredient lists.
    Does nothing if harmful items already detected or if score already high.
    """
    text = sanitize_text(ingredients_text).lower()
    if not text:
        return result

    # Heuristics: short list and mostly natural words
    separators = [',', ';', ' and ', ' & ']
    approx_items = [text]
    for sep in separators:
        approx_items = sum([s.split(sep) for s in approx_items], [])
    items = [i.strip() for i in approx_items if i.strip()]

    # If too long, skip calibration
    if len(items) > 12:
        return result

    red_flags = [
        'artificial', 'color', 'colour', 'preservative', 'sodium benzoate', 'potassium sorbate',
        'high fructose', 'hfcs', 'hydrogenated', 'trans fat', 'msg', 'monosodium glutamate',
        'aspartame', 'acesulfame', 'sucralose', 'saccharin', 'nitrite', 'nitrate', 'bht', 'bha',
        'propylene glycol', 'polysorbate', 'sulfite', 'sulphite', 'red 40', 'yellow 5', 'blue 1', 'e10'
    ]
    if any(flag in text for flag in red_flags):
        return result

    # Common natural terms
    natural_hits = 0
    natural_terms = [
        'water', 'salt', 'pepper', 'oats', 'rice', 'wheat', 'barley', 'corn', 'maize', 'millet',
        'almond', 'peanut', 'cashew', 'walnut', 'hazelnut', 'pistachio', 'nut', 'seed', 'flax', 'chia', 'sesame',
        'milk', 'yogurt', 'curd', 'butter', 'ghee', 'cream', 'cocoa', 'cacao', 'honey', 'date', 'dates', 'fruit',
        'banana', 'apple', 'orange', 'lemon', 'lime', 'tomato', 'onion', 'garlic', 'ginger', 'turmeric', 'spice',
        'herb', 'olive', 'canola', 'sunflower', 'safflower', 'mustard', 'coconut'
    ]
    for term in natural_terms:
        if term in text:
            natural_hits += 1

    score = result.get('health_score', 0)
    level = result.get('consumption_level', 'moderate')

    # If clearly natural and not many items, bump score into good/excellent band
    if natural_hits >= 2 and score < 8:
        score = min(10, max(score, 8))
        if level not in ['safe_daily', 'moderate']:
            level = 'moderate'

    result['health_score'] = score
    result['consumption_level'] = level
    return result

def get_health_score_color(score):
    if score >= HEALTH_SCORE_THRESHOLDS["excellent"]:
        return "🟢"
    elif score >= HEALTH_SCORE_THRESHOLDS["good"]:
        return "🟡"
    elif score >= HEALTH_SCORE_THRESHOLDS["moderate"]:
        return "🟠"
    else:
        return "🔴"

def get_consumption_level_color(level):
    return CONSUMPTION_LEVEL_COLORS.get(level, "⚪")

def format_ingredient_list(ingredients, max_display=5):
    if not ingredients:
        return [], False
    if len(ingredients) <= max_display:
        return ingredients, False
    formatted = ingredients[:max_display]
    return formatted, True

def sanitize_text(text):
    if not text:
        return ""
    cleaned = re.sub(r'\s+', ' ', text.strip())
    cleaned = re.sub(r'[^\w\s\-.,()]', '', cleaned)
    return cleaned
