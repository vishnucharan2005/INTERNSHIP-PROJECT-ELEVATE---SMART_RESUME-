import streamlit as st
import fitz  # PyMuPDF
import docx
import re
import json
import os

# ---------- TEXT EXTRACTION ----------

def extract_text_from_pdf(file):
    text = ""
    pdf = fitz.open(stream=file.read(), filetype="pdf")
    for page in pdf:
        text += page.get_text()
    return text


def extract_text_from_docx(file):
    doc = docx.Document(file)
    return "\n".join([p.text for p in doc.paragraphs])


# ---------- DATA EXTRACTION ----------

def extract_email(text):
    match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    return match.group() if match else "Not Found"


def extract_phone(text):
    match = re.search(r"\+?\d[\d\s\-]{8,15}", text)
    return match.group() if match else "Not Found"


def extract_name(text):
    lines = text.split("\n")
    return lines[0] if lines else "Not Found"


def extract_skills(text):
    skills_db = [
        "python", "java", "c", "c++", "sql", "html", "css",
        "javascript", "flask", "django", "streamlit",
        "pandas", "numpy", "excel", "power bi"
    ]
    found = []
    text = text.lower()
    for skill in skills_db:
        if skill in text:
            found.append(skill)
    return list(set(found))


# ---------- STREAMLIT UI ----------

st.set_page_config(page_title="Smart Resume Parser")
st.title("📄 Smart Resume Parser")

uploaded_file = st.file_uploader("Upload Resume (PDF / DOCX)", type=["pdf", "docx"])

if uploaded_file:
    if uploaded_file.type == "application/pdf":
        text = extract_text_from_pdf(uploaded_file)
    else:
        text = extract_text_from_docx(uploaded_file)

    data = {
        "Name": extract_name(text),
        "Email": extract_email(text),
        "Phone": extract_phone(text),
        "Skills": extract_skills(text)
    }

    st.subheader("✅ Extracted Information")
    st.json(data)

    os.makedirs("output", exist_ok=True)
    with open("output/parsed_data.json", "w") as f:
        json.dump(data, f, indent=4)

    st.success("Data saved to output/parsed_data.json")