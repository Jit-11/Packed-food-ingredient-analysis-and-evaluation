# 🍎 Packaged Food Quality Checker

An intelligent application that uses OCR (Optical Character Recognition) and Large Language Models (LLM) to analyze packaged food ingredients and provide health assessments.

## ✨ Features

- **📸 Image Upload**: Support for JPG, PNG, and JPEG image formats
- **🔍 OCR Processing**: Uses Tesseract OCR to extract text from ingredient images
- **🤖 AI Analysis**: Leverages OpenAI GPT to analyze ingredient safety and health impact
- **📊 Structured Results**: Clear categorization of safe vs. harmful ingredients
- **⭐ Health Scoring**: Numerical health score (1-10) with consumption recommendations
- **🎨 Modern UI**: Beautiful Streamlit interface with intuitive user experience

## 🚀 Project Flow

1. **Upload Image**: User uploads a clear image of packaged food ingredients
2. **OCR Extraction**: Tesseract extracts readable text from the image
3. **AI Analysis**: OpenAI GPT analyzes the ingredients for health impact
4. **Results Display**: Structured results showing safety levels and recommendations

## 🛠️ Tech Stack

- **Python 3.8+**
- **Streamlit** - Modern web application framework
- **pytesseract** - Python wrapper for Tesseract OCR
- **Pillow (PIL)** - Image processing library
- **OpenAI API** - GPT model for ingredient analysis
- **python-dotenv** - Environment variable management

## 📋 Prerequisites

Before running this application, you need:

1. **Python 3.8 or higher**
2. **Tesseract OCR** installed on your system
3. **OpenAI API key** for ingredient analysis

## 🔧 Installation

### 1. Clone or Download the Project
```bash
git clone <repository-url>
cd PackedFoodAssesment
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Tesseract OCR

#### Windows:
1. Download Tesseract installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location: `C:\Program Files\Tesseract-OCR\`
3. Add to system PATH or update the path in `app.py`

#### macOS:
```bash
brew install tesseract
```

#### Linux (Ubuntu/Debian):
```bash
sudo apt-get install tesseract-ocr
```

### 4. Set Up OpenAI API Key

1. Create a `.env` file in the project root:
```bash
# Copy the example file
cp env_example.txt .env
```

2. Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_actual_api_key_here
```

**⚠️ Important**: Never commit your actual API key to version control!

## 🚀 Running the Application

### Start the Streamlit App
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## 📱 How to Use

1. **Open the App**: Launch the Streamlit application
2. **Upload Image**: Use the sidebar to upload a clear image of food ingredients
3. **OCR Processing**: Wait for the text extraction to complete
4. **AI Analysis**: Click "Analyze with AI" to get health insights
5. **Review Results**: Examine the structured analysis and recommendations

## 🎯 Understanding Results

### ✅ Safe Ingredients
- Natural, wholesome ingredients
- Essential nutrients and vitamins
- Common food components

### ⚠️ Potentially Harmful Ingredients
- Artificial additives and preservatives
- High sugar/salt/fat content
- Allergens and problematic chemicals

### 📊 Consumption Levels
- **Safe Daily**: Can be consumed regularly
- **Moderate**: Limited consumption recommended
- **Occasional**: Only on special occasions
- **Avoid**: Best to stay away from

### ⭐ Health Score (1-10)
- **8-10**: Excellent, very healthy
- **6-7**: Good, generally safe
- **4-5**: Moderate, some concerns
- **1-3**: Poor, many harmful ingredients

## 🔧 Configuration

### Tesseract Path
If Tesseract is not in your system PATH, uncomment and modify this line in `app.py`:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### OpenAI Model
You can change the GPT model by modifying this line in `app.py`:
```python
model="gpt-3.5-turbo"  # Change to "gpt-4" for better analysis
```

## 📸 Tips for Best Results

- **Good Lighting**: Ensure the image is well-lit
- **Clear Text**: Make sure ingredient text is readable
- **Avoid Glare**: Prevent shadows or reflections
- **Focus**: Center the ingredient list in the image
- **High Resolution**: Use clear, high-quality images

## 🐛 Troubleshooting

### OCR Issues
- Verify Tesseract is properly installed
- Check the Tesseract path in `app.py`
- Ensure image quality is good

### API Issues
- Verify your OpenAI API key is correct
- Check your OpenAI account has sufficient credits
- Ensure internet connectivity

### Streamlit Issues
- Update Streamlit: `pip install --upgrade streamlit`
- Clear browser cache
- Check console for error messages

## 📁 Project Structure

```
PackedFoodAssesment/
├── app.py              # Main application file
├── requirements.txt    # Python dependencies
├── env_example.txt    # Environment variables template
├── README.md          # This file
└── .env               # Your API keys (create this)
```

## 🤝 Contributing

Feel free to contribute to this project by:
- Reporting bugs
- Suggesting new features
- Improving the UI/UX
- Enhancing the AI analysis

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **Tesseract OCR** for text extraction capabilities
- **OpenAI** for powerful language model APIs
- **Streamlit** for the excellent web framework
- **Pillow** for image processing capabilities

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Review the error messages in the console
3. Ensure all prerequisites are properly installed
4. Verify your API keys are correct

---

**Happy Healthy Eating! 🥗✨**
