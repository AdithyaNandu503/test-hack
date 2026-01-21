import streamlit as st
from PIL import Image
import pytesseract
import openai
import json

# ----------------------
# Initialize session state
# ----------------------
if "records" not in st.session_state:
    st.session_state.records = []

if "current_record" not in st.session_state:
    st.session_state.current_record = None

# ----------------------
# Add dummy record so trend chart shows immediately
# ----------------------
if not st.session_state.records:
    st.session_state.records.append({
        "patient_name": "Test Patient",
        "age": 50,
        "vitals": {"bp": "120/80"},
        "lab_results": {"fasting_sugar": 110},
        "visit_date": "2026-01-21",
        "notes": "Sample note"
    })

# ----------------------
# Tesseract OCR setup
# ----------------------
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ----------------------
# OpenAI API key
# ----------------------
openai.api_key = ""  # Replace with your key safely

# ----------------------
# Streamlit title
# ----------------------
st.title("📄 Medical Record Digitization (Demo)")

# ----------------------
# File uploader
# ----------------------
uploaded_file = st.file_uploader("Upload medical document image", type=["jpg", "png"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Document")

    # ----------------------
    # OCR extraction
    # ----------------------
    extracted_text = pytesseract.image_to_string(image)
    st.subheader("📝 Extracted Text")
    st.text(extracted_text)

    # ----------------------
    # AI function to structure text
    # ----------------------
    def structure_medical_data(text):
        prompt = f"""
You are a medical data extraction assistant.
Do NOT diagnose or recommend.
Return ONLY valid JSON — no extra text.

Fields:
- patient_name
- age
- vitals
- lab_results
- visit_date
- notes

Text:
{text}
"""
        response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
)

        return response.choices[0].message.content

    # ----------------------
    # Button: Convert to structured record
    # ----------------------
    if st.button("🔍 Convert to Structured Record"):
        st.session_state.current_record = structure_medical_data(extracted_text)
        st.subheader("📊 Structured Patient Record")
        st.code(st.session_state.current_record, language="json")

    # ----------------------
    # Button: Save record
    # ----------------------
    if st.button("💾 Save Record"):
        if st.session_state.current_record:
            try:
                structured_json = json.loads(st.session_state.current_record)
                st.session_state.records.append(structured_json)
                st.success("Record saved successfully ✅")
            except json.JSONDecodeError:
                st.error("Failed to parse AI output. Here is what GPT returned:")
                st.code(st.session_state.current_record)
        else:
            st.warning("Please convert the record first by clicking 🔍 Convert to Structured Record")

# ----------------------
# Show patient history
# ----------------------
st.subheader("📚 Patient History")
st.json(st.session_state.records)

# ----------------------
# Trend chart (detects any sugar field)
# ----------------------
sugar_values = []

for r in st.session_state.records:
    if "lab_results" in r:
        for key, value in r["lab_results"].items():
            if "sugar" in key.lower() and isinstance(value, (int, float)):
                sugar_values.append(value)

if sugar_values:
    st.subheader("📈 Trend Summary")
    st.write("Fasting Sugar Values Over Time")
    st.line_chart(sugar_values)
else:
    st.info("No trend data available yet")
