import json
import PyPDF2
import uuid
from datetime import datetime

def extract_text_from_pdf(file):
    """Extract text from uploaded PDF file"""
    text = ""
    try:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        raise e
    return text.strip()

def process_upload(file, resources_collection, genai):
    """Process uploaded file, extract data using Gemini AI, and save to MongoDB"""
    if file.filename == "":
        raise ValueError("No file selected")
    if not file.filename.lower().endswith('.pdf'):
        raise ValueError("Only PDF files are allowed")

    print(f"Processing file: {file.filename}")
    pdf_text = extract_text_from_pdf(file)
    if not pdf_text:
        raise ValueError("No text found in PDF")

    print("PDF text extracted successfully")

    # Prompt for Gemini
    prompt = f"""
Extract the following details from the text and return ONLY valid JSON format without any extra text:
{{
  "resource_id": "AUTO_GENERATED",
  "name": "",
  "role": "",
  "type": "",
  "location": "",
  "timezone": "",
  "skills": [
    {{ "name": "", "proficiency": "" }}
  ],
  "capacity_hours_per_week": 0,
  "current_commitments": [
    {{ "project_id": "", "allocation_percent": 0 }}
  ],
  "availability_start_date": "",
  "compliance": {{
    "nda_signed": false,
    "geo_restricted": false
  }},
  "cost_info": {{
    "hourly_rate": 0,
    "currency": "USD"
  }},
  "staffing_needs": [
    {{
      "role": "",
      "skill": "",
      "count": 0,
      "seniority": "",
      "no_longer_needed": false
    }}
  ],
  "assigned_resources": [
    {{
      "resource_id": "",
      "allocation_percent": 0,
      "relocation_required": false,
      "relocation_from": "",
      "relocation_to": "",
      "role_assigned": ""
    }}
  ],
  "filename": "{file.filename}"
}}

PDF content:
{pdf_text[:3000]}
"""

    print("Sending to Gemini API...")
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    ai_text = response.text.strip()
    print("Gemini Response received")

    # Clean JSON
    if ai_text.startswith("```json"):
        ai_text = ai_text[7:]
    if ai_text.startswith("```"):
        ai_text = ai_text[3:]
    if ai_text.endswith("```"):
        ai_text = ai_text[:-3]

    try:
        extracted_data = json.loads(ai_text)
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        raise ValueError(f"Failed to parse Gemini response: {ai_text}")

    # Add extra metadata
    extracted_data["resource_id"] = str(uuid.uuid4())
    extracted_data["upload_timestamp"] = str(datetime.utcnow())

    # Save to MongoDB
    result = resources_collection.insert_one(extracted_data)
    extracted_data["_id"] = str(result.inserted_id)

    print("Data saved to MongoDB successfully")
    return extracted_data


def process_project_upload(file, projects_collection, genai):
    if file.filename == "":
        raise ValueError("No file selected")
    if not file.filename.lower().endswith('.pdf'):
        raise ValueError("Only PDF files are allowed")

    pdf_text = extract_text_from_pdf(file)
    if not pdf_text:
        raise ValueError("No text found in PDF")

    prompt = f"""
Extract the following project details from the text and return ONLY valid JSON format without any extra text:
{{
  "project_id": "AUTO_GENERATED",
  "name": "",
  "client_type": "",
  "start_date": "",
  "end_date": "",
  "milestones": [
    {{ "name": "", "due_date": "" }}
  ],
  "staffing_needs": [
    {{
      "role": "",
      "skill": "",
      "count": 0,
      "seniority": "",
      "no_longer_needed": false
    }}
  ],
  "constraints": {{
    "priority": "",
    "budget_cap": 0,
    "nda_required": false,
    "geo_restriction": ""
  }},
  "status": "active",
  "assigned_resources": [
    {{
      "resource_id": "",
      "role": "",
      "skill": "",
      "allocated_at": ""
    }}
  ],
  "created_at": "{str(datetime.utcnow())}",
  "filename": "{file.filename}"
}}

PDF content:
{pdf_text[:3000]}
"""

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    ai_text = response.text.strip()

    # Clean JSON
    if ai_text.startswith("```json"): ai_text = ai_text[7:]
    if ai_text.startswith("```"): ai_text = ai_text[3:]
    if ai_text.endswith("```"): ai_text = ai_text[:-3]

    extracted_data = json.loads(ai_text)

    extracted_data["project_id"] = str(uuid.uuid4())
    extracted_data["created_at"] = str(datetime.utcnow())

    result = projects_collection.insert_one(extracted_data)
    extracted_data["_id"] = str(result.inserted_id)

    return extracted_data