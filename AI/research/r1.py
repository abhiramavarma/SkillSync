import os
import json
import PyPDF2
from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import google.generativeai as genai
import uuid
from datetime import datetime

app = Flask(__name__)

# Enable CORS for React frontend
CORS(app, origins=["http://localhost:3000"])

# MongoDB Atlas connection
MONGO_URI = "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority"
client = MongoClient(MONGO_URI)
db = client["hackpro"]
resources_collection = db["resources"]

# ✅ Configure Gemini API key
genai.configure(api_key="AIzaSyAn8z-CzYtetGeiSHKf9WPvpt6PE05_PdM")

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

@app.route("/upload-project", methods=["POST", "OPTIONS"])
def upload_project():
    # Handle preflight request
    if request.method == "OPTIONS":
        return jsonify({"message": "OK"}), 200
    
    try:
        # Check if file exists in request
        if "file" not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files["file"]
        
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({"error": "Only PDF files are allowed"}), 400

        print(f"Processing file: {file.filename}")

        # Extract text from PDF
        pdf_text = extract_text_from_pdf(file)
        
        if not pdf_text:
            return jsonify({"error": "No text found in PDF"}), 400

        print("PDF text extracted successfully")

        # ✅ Prepare prompt for Gemini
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
  "filename": "{file.filename}"
}}

PDF content:
{pdf_text[:3000]}
"""

        # ✅ Call Gemini
        print("Sending to Gemini API...")
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)

        ai_text = response.text.strip()
        print("Gemini Response received")

        # Clean up response (if wrapped in ```json)
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:]
        if ai_text.startswith("```"):
            ai_text = ai_text[3:]
        if ai_text.endswith("```"):
            ai_text = ai_text[:-3]

        # Parse JSON
        try:
            extracted_data = json.loads(ai_text)
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Gemini response: {ai_text}")
            return jsonify({
                "error": "Failed to parse Gemini response as JSON",
                "raw_response": ai_text
            }), 500

        # Generate unique resource ID
        extracted_data["resource_id"] = str(uuid.uuid4())
        extracted_data["upload_timestamp"] = str(datetime.utcnow())

        # Save to MongoDB
        result = resources_collection.insert_one(extracted_data)
        extracted_data["_id"] = str(result.inserted_id)
        
        print("Data saved to MongoDB successfully")

        return jsonify({
            "message": "Resource processed and saved successfully",
            "data": extracted_data
        }), 200

    except Exception as e:
        print(f"Error processing upload: {e}")
        return jsonify({
            "error": f"Server error: {str(e)}"
        }), 500

@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "OK", "message": "Server is running"}), 200

if __name__ == "__main__":
    print("Starting Flask server...")
    print("MongoDB connection:", "✓" if client.admin.command('ping') else "✗")
    app.run(debug=True, host="0.0.0.0", port=5000)
