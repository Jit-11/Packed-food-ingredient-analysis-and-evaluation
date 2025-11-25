import streamlit as st
from PIL import Image
import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
from config import (
    PAGE_TITLE, PAGE_ICON, LAYOUT, SUPPORTED_FORMATS,
    ERROR_MESSAGES, SUCCESS_MESSAGES
)
from utils import (
    extract_text_from_image,process_image_with_visual_and_llm, analyze_ingredients_with_llm,
    get_health_score_color, get_consumption_level_color,
    format_ingredient_list, sanitize_text, list_available_gemini_models
)

# Set page config must be the first Streamlit command
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT
)

# Simple, theme-aware CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .step-container {
        background-color: var(--background-color);
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid var(--border-color);
        margin: 0.5rem 0;
    }
    .result-box {
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    .safe-box {
        border-left-color: #28a745;
        background-color: rgba(40, 167, 69, 0.1);
    }
    .harmful-box {
        border-left-color: #dc3545;
        background-color: rgba(220, 53, 69, 0.1);
    }
    .info-box {
        border-left-color: #17a2b8;
        background-color: rgba(23, 162, 184, 0.1);
    }
</style>
""", unsafe_allow_html=True)

def display_results(analysis_result, raw_text):
    """Display the analysis results in a user-friendly format"""
    
    # Display raw extracted text
    st.markdown("### 📝 Extracted Ingredients")
    cleaned_text = sanitize_text(raw_text)
    st.text_area("Raw OCR Text", cleaned_text, height=300, disabled=True)
    
    if not analysis_result:
        st.error("Failed to analyze ingredients. Please try again.")
        return
    
    # Create columns for better layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Health Score
        st.markdown("### ⭐ Health Score")
        health_score = analysis_result.get("health_score", 0)
        score_color = get_health_score_color(health_score)
        st.metric("Overall Score", f"{score_color} {health_score}/10")
        
        # Consumption level
        st.markdown("### 📊 Consumption Level")
        consumption_level = analysis_result.get("consumption_level", "unknown")
        level_color = get_consumption_level_color(consumption_level)
        level_display = consumption_level.replace('_', ' ').title()
        st.info(f"{level_color} **{level_display}**")
    
    with col2:
        # Overall assessment
        st.markdown("### 📋 Overall Assessment")
        assessment = analysis_result.get("overall_assessment", "No assessment available.")
        st.info(assessment)
        
        # Recommendation
        st.markdown("### 💡 Recommendation")
        recommendation = analysis_result.get("recommendation", "No recommendation available.")
        st.info(recommendation)
    
    # Safe ingredients
    st.markdown("### ✅ Safe Ingredients")
    safe_ingredients, safe_truncated = format_ingredient_list(
        analysis_result.get("safe_ingredients", [])
    )
    
    if safe_ingredients:
        for ingredient in safe_ingredients:
            st.success(f"🟢 {ingredient}")
        if safe_truncated:
            st.info("... and more safe ingredients")
    else:
        st.info("No safe ingredients identified.")
    
    # Harmful ingredients
    st.markdown("### ⚠️ Potentially Harmful Ingredients")
    harmful_ingredients, harmful_truncated = format_ingredient_list(
        analysis_result.get("harmful_ingredients", [])
    )
    
    if harmful_ingredients:
        for item in harmful_ingredients:
            if isinstance(item, dict) and 'ingredient' in item and 'reason' in item:
                st.error(f"🔴 **{item['ingredient']}**: {item['reason']}")
            else:
                st.error(f"🔴 {item}")
        if harmful_truncated:
            st.info("... and more harmful ingredients")
    else:
        st.success("🎉 No harmful ingredients detected!")

def main():
    # Enhanced header using native Streamlit components
    st.markdown("## 🍎 Packaged Food Ingredient Analyzer")
    st.markdown("*Upload an image of ingredient list to get instant AI-powered health insights*")
    
    # Sidebar for configuration
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        st.info("Make sure you have:")
        st.markdown("• Tesseract OCR installed")
        st.markdown("• API key set in .env file")
        
        # Debug section for Gemini
        if st.checkbox("🔧 Debug Gemini Models"):
            st.markdown("### Available Gemini Models:")
            try:
                available_models = list_available_gemini_models()
                if available_models:
                    for model in available_models[:5]:  # Show first 5 models
                        st.text(f"• {model}")
                    if len(available_models) > 5:
                        st.text(f"... and {len(available_models) - 5} more")
                else:
                    st.error("No Gemini models available")
            except Exception as e:
                st.error(f"Error listing models: {str(e)}")
        
        # File upload section
        st.markdown("### 📁 Upload Image")
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=SUPPORTED_FORMATS,
            help="Upload a clear image of ingredient list"
        )
    
    # Main content area
    if uploaded_file is not None:
        # Display the uploaded image
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("### 📸 Uploaded Image")
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
        
        with col2:
            st.markdown("### 🔍 Processing Status")
            
            # Extract text using OCR
            with st.spinner("Extracting text using OCR..."):
                try:
                    # Run detection + LLM
                    # result = process_image_with_visual_and_llm(image)

                    # Print detected ingredients
                    # print("Detected Ingredients:", result["found_ingredients"])
                    # st.image(result["annotated_image"], caption="Detected Ingredients", use_container_width=True)
                    extracted_text = extract_text_from_image(image)
                    if extracted_text:
                        st.success(SUCCESS_MESSAGES["ocr_completed"])
                        
                        # Show preview of extracted text
                        preview_text = extracted_text[:150] + "..." if len(extracted_text) > 150 else extracted_text
                        st.text_area("Extracted Text Preview", preview_text, height=150, disabled=True)
                        
                        # Analyze with LLM
                        if st.button("🤖 Analyze with AI", type="primary", use_container_width=True):
                            with st.spinner("Analyzing ingredients with AI..."):
                                try:
                                    analysis_result = analyze_ingredients_with_llm(extracted_text)
                                    if analysis_result:
                                        st.success(SUCCESS_MESSAGES["ai_analysis_completed"])
                                        
                                        # Display results in main area
                                        st.markdown("---")
                                        display_results(analysis_result, extracted_text)
                                    else:
                                        st.error("❌ AI analysis returned no results. Please try again.")
                                except Exception as e:
                                    st.error(f"❌ {str(e)}")
                    else:
                        st.error(ERROR_MESSAGES["ocr_failed"])
                except Exception as e:
                    st.error(f"❌ {str(e)}")
    
    else:
        # Show instructions when no file is uploaded
        st.markdown("---")
        
        # Step cards using native Streamlit components
        col1, col2, col3 = st.columns(3)
        
        with col1:
            with st.container():
                st.markdown("### 📱 **Step 1: Upload Image**")
                st.markdown("Take a clear photo of the ingredient list on any packaged food product.")
        
        with col2:
            with st.container():
                st.markdown("### 🔍 **Step 2: OCR Processing**")
                st.markdown("Our AI will extract and read all the text from your ingredient list.")
        
        with col3:
            with st.container():
                st.markdown("### 🤖 **Step 3: AI Analysis**")
                st.markdown("Get detailed insights about ingredient safety and health recommendations.")
        
        st.markdown("---")
        
        # Tips section
        st.markdown("### 💡 **Tips for Best Results:**")
        tips_col1, tips_col2 = st.columns(2)
        
        with tips_col1:
            st.markdown("• Ensure good lighting when taking the photo")
            st.markdown("• Make sure the ingredient list text is clearly visible and readable")
        
        with tips_col2:
            st.markdown("• Avoid shadows or glare on the packaging")
            st.markdown("• Focus on the ingredient list section")
        
        # Demo section
        st.markdown("---")
        st.markdown("### 🧪 **Try It Out:**")
        st.markdown("1. Upload any image of ingredient list")
        st.markdown("2. Watch the OCR magic happen in real-time")
        st.markdown("3. Get instant AI-powered ingredient analysis")
        st.markdown("4. Make informed decisions about your food choices!")

if __name__ == "__main__":
    main()
