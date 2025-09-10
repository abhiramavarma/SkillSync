# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from pymongo import MongoClient
# import google.generativeai as genai
# from fileupload import process_upload
# app = Flask(__name__)
# CORS(app, origins=["http://localhost:3000"])
# MONGO_URI = "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority"
# client = MongoClient(MONGO_URI)
# db = client["hackpro"]
# resources_collection = db["resources"]
# projects_collection = db["projects"]
# genai.configure(api_key="AIzaSyAn8z-CzYtetGeiSHKf9WPvpt6PE05_PdM")
# @app.route("/upload-resources", methods=["POST", "OPTIONS"])
# def upload_resource():
#     if request.method == "OPTIONS":
#         return jsonify({"message": "OK"}), 200
#     try:
#         if "file" not in request.files:
#             return jsonify({"error": "No file provided"}), 400
#         file = request.files["file"]
#         extracted_data = process_upload(file, resources_collection, genai)
#         return jsonify({
#             "message": "Resource processed and saved successfully",
#             "data": extracted_data
#         }), 200
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
    
# @app.route("/upload-projects", methods=["POST", "OPTIONS"])    
# def upload_project():
#     if request.method == "OPTIONS":
#         return jsonify({"message": "OK"}), 200
#     try:
#         if "file" not in request.files:
#             return jsonify({"error": "No file provided"}), 400
#         file = request.files["file"]
#         extracted_data = process_upload(file, projects_collection, genai)
#         return jsonify({
#             "message": "Resource processed and saved successfully",
#             "data": extracted_data
#         }), 200
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
# if __name__ == "__main__":
#     app.run(debug=True, host="0.0.0.0", port=5000)
# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from pymongo import MongoClient
# import google.generativeai as genai
# import json
# import PyPDF2
# import uuid
# from datetime import datetime
# import io

# app = Flask(__name__)
# CORS(app, origins=["http://localhost:3000"])

# # MongoDB Configuration
# MONGO_URI = "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority"
# client = MongoClient(MONGO_URI)
# db = client["hackpro"]
# resources_collection = db["resources"]
# projects_collection = db["projects"]

# # Gemini AI Configuration
# genai.configure(api_key="AIzaSyAn8z-CzYtetGeiSHKf9WPvpt6PE05_PdM")

# def extract_text_from_pdf(file):
#     """Extract text from uploaded PDF file"""
#     text = ""
#     try:
#         # Reset file pointer to beginning
#         file.seek(0)
        
#         # Use BytesIO to handle the file properly
#         pdf_file = io.BytesIO(file.read())
#         reader = PyPDF2.PdfReader(pdf_file)
        
#         for page in reader.pages:
#             page_text = page.extract_text()
#             if page_text:
#                 text += page_text + "\n"
                
#         print(f"Extracted text length: {len(text)}")
        
#     except Exception as e:
#         print(f"Error extracting PDF text: {e}")
#         raise e
    
#     return text.strip()

# def process_resource_upload(file, resources_collection, genai):
#     """Process uploaded file, extract resource data using Gemini AI, and save to MongoDB"""
#     if file.filename == "":
#         raise ValueError("No file selected")
#     if not file.filename.lower().endswith('.pdf'):
#         raise ValueError("Only PDF files are allowed")

#     print(f"Processing resource file: {file.filename}")
#     pdf_text = extract_text_from_pdf(file)
#     if not pdf_text:
#         raise ValueError("No text found in PDF")

#     print("PDF text extracted successfully")

#     # Enhanced prompt for resource extraction
#     prompt = f"""
# Extract resource/employee information from the following text and return ONLY valid JSON format without any extra text or markdown:

# {{
#   "name": "",
#   "role": "",
#   "type": "employee",
#   "location": "",
#   "timezone": "",
#   "skills": [
#     {{ "name": "", "proficiency": "intermediate" }}
#   ],
#   "capacity_hours_per_week": 40,
#   "current_commitments": [],
#   "availability_start_date": "",
#   "compliance": {{
#     "nda_signed": false,
#     "geo_restricted": false
#   }},
#   "cost_info": {{
#     "hourly_rate": 0,
#     "currency": "USD"
#   }},
#   "experience_years": 0,
#   "seniority_level": "",
#   "contact_info": {{
#     "email": "",
#     "phone": ""
#   }}
# }}

# Instructions:
# - Extract name, role, location, skills, experience, hourly rate, and contact information
# - If hourly rate is not mentioned, set to 0
# - For skills, extract technical skills mentioned
# - Set seniority_level as: Junior (0-2 years), Mid (2-5 years), Senior (5+ years)
# - Return only the JSON, no other text

# PDF content:
# {pdf_text[:3000]}
# """

#     print("Sending to Gemini API...")
#     try:
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(prompt)
#         ai_text = response.text.strip()
#         print("Gemini Response received")

#         # Clean JSON response
#         if ai_text.startswith("```json"):
#             ai_text = ai_text[7:]
#         if ai_text.startswith("```"):
#             ai_text = ai_text[3:]
#         if ai_text.endswith("```"):
#             ai_text = ai_text[:-3]

#         # Parse JSON
#         extracted_data = json.loads(ai_text.strip())
        
#         # Add metadata
#         extracted_data["resource_id"] = str(uuid.uuid4())
#         extracted_data["upload_timestamp"] = datetime.utcnow()
#         extracted_data["filename"] = file.filename
#         extracted_data["status"] = "active"

#         # Save to MongoDB
#         result = resources_collection.insert_one(extracted_data)
#         extracted_data["_id"] = str(result.inserted_id)
        
#         print(f"Resource saved to MongoDB with ID: {result.inserted_id}")
#         print(extracted_data)
#         return extracted_data

#     except json.JSONDecodeError as e:
#         print(f"JSON parsing error: {e}")
#         print(f"Raw AI response: {ai_text}")
#         raise ValueError(f"Failed to parse AI response as JSON: {str(e)}")
#     except Exception as e:
#         print(f"Error in process_resource_upload: {e}")
#         raise e

# def process_project_upload(file, projects_collection, genai):
#     """Process uploaded project PDF and extract project data"""
#     if file.filename == "":
#         raise ValueError("No file selected")
#     if not file.filename.lower().endswith('.pdf'):
#         raise ValueError("Only PDF files are allowed")

#     print(f"Processing project file: {file.filename}")
#     pdf_text = extract_text_from_pdf(file)
#     if not pdf_text:
#         raise ValueError("No text found in PDF")

#     # Enhanced prompt for project extraction
#     prompt = f"""
# Extract project information from the following text and return ONLY valid JSON format without any extra text or markdown:

# {{
#   "name": "",
#   "client_type": "",
#   "start_date": "",
#   "end_date": "",
#   "description": "",
#   "milestones": [
#     {{ "name": "", "due_date": "" }}
#   ],
#   "staffing_needs": [
#     {{
#       "role": "",
#       "skill": "",
#       "count": 1,
#       "seniority": "",
#       "no_longer_needed": false
#     }}
#   ],
#   "constraints": {{
#     "priority": "medium",
#     "budget_cap": 0,
#     "nda_required": false,
#     "geo_restriction": ""
#   }},
#   "status": "active",
#   "assigned_resources": []
# }}

# Instructions:
# - Extract project name, client type, dates, requirements, and constraints
# - For staffing_needs, extract required roles, skills, and counts
# - Set priority as: high, medium, or low
# - Extract budget information if available
# - Parse dates in YYYY-MM-DD format
# - Return only the JSON, no other text

# PDF content:
# {pdf_text[:3000]}
# """

#     try:
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(prompt)
#         ai_text = response.text.strip()

#         # Clean JSON response
#         if ai_text.startswith("```json"):
#             ai_text = ai_text[7:]
#         if ai_text.startswith("```"):
#             ai_text = ai_text[3:]
#         if ai_text.endswith("```"):
#             ai_text = ai_text[:-3]

#         # Parse JSON
#         extracted_data = json.loads(ai_text.strip())

#         # Add metadata
#         extracted_data["project_id"] = str(uuid.uuid4())
#         extracted_data["created_at"] = datetime.utcnow()
#         extracted_data["filename"] = file.filename

#         # Save to MongoDB
#         result = projects_collection.insert_one(extracted_data)
#         extracted_data["_id"] = str(result.inserted_id)

#         print(f"Project saved to MongoDB with ID: {result.inserted_id}")
#         return extracted_data

#     except json.JSONDecodeError as e:
#         print(f"JSON parsing error: {e}")
#         print(f"Raw AI response: {ai_text}")
#         raise ValueError(f"Failed to parse AI response as JSON: {str(e)}")
#     except Exception as e:
#         print(f"Error in process_project_upload: {e}")
#         raise e

# @app.route("/upload-resources", methods=["POST", "OPTIONS"])
# def upload_resource():
#     if request.method == "OPTIONS":
#         return jsonify({"message": "OK"}), 200
    
#     try:
#         print("Received upload-resources request")
        
#         if "file" not in request.files:
#             return jsonify({"error": "No file provided"}), 400
        
#         file = request.files["file"]
#         if file.filename == "":
#             return jsonify({"error": "No file selected"}), 400
            
#         print(f"Processing file: {file.filename}")
        
#         # Test MongoDB connection
#         try:
#             client.admin.command('ping')
#             print("MongoDB connection successful")
#         except Exception as e:
#             print(f"MongoDB connection failed: {e}")
#             return jsonify({"error": "Database connection failed"}), 500
        
#         extracted_data = process_resource_upload(file, resources_collection, genai)
        
#         # Convert datetime objects to strings for JSON serialization
#         if 'upload_timestamp' in extracted_data:
#             extracted_data['upload_timestamp'] = extracted_data['upload_timestamp'].isoformat()
#         if 'created_at' in extracted_data:
#             extracted_data['created_at'] = extracted_data['created_at'].isoformat()
        
#         return jsonify({
#             "message": "Resource processed and saved successfully",
#             "data": extracted_data
#         }), 200
        
#     except ValueError as ve:
#         print(f"Validation error: {ve}")
#         return jsonify({"error": str(ve)}), 400
#     except Exception as e:
#         print(f"Server error: {e}")
#         return jsonify({"error": f"Server error: {str(e)}"}), 500

# @app.route("/upload-projects", methods=["POST", "OPTIONS"])    
# def upload_project():
#     if request.method == "OPTIONS":
#         return jsonify({"message": "OK"}), 200
    
#     try:
#         print("Received upload-projects request")
        
#         if "file" not in request.files:
#             return jsonify({"error": "No file provided"}), 400
        
#         file = request.files["file"]
#         if file.filename == "":
#             return jsonify({"error": "No file selected"}), 400
            
#         print(f"Processing project file: {file.filename}")
        
#         # Test MongoDB connection
#         try:
#             client.admin.command('ping')
#             print("MongoDB connection successful")
#         except Exception as e:
#             print(f"MongoDB connection failed: {e}")
#             return jsonify({"error": "Database connection failed"}), 500
        
#         extracted_data = process_project_upload(file, projects_collection, genai)
        
#         # Convert datetime objects to strings for JSON serialization
#         if 'created_at' in extracted_data:
#             extracted_data['created_at'] = extracted_data['created_at'].isoformat()
        
#         return jsonify({
#             "message": "Project processed and saved successfully", 
#             "data": extracted_data
#         }), 200
        
#     except ValueError as ve:
#         print(f"Validation error: {ve}")
#         return jsonify({"error": str(ve)}), 400
#     except Exception as e:
#         print(f"Server error: {e}")
#         return jsonify({"error": f"Server error: {str(e)}"}), 500

# # Test endpoint to verify MongoDB connection
# @app.route("/test-db", methods=["GET"])
# def test_db():
#     try:
#         client.admin.command('ping')
#         count = resources_collection.count_documents({})
#         return jsonify({
#             "message": "Database connection successful",
#             "resources_count": count
#         }), 200
#     except Exception as e:
#         return jsonify({"error": f"Database connection failed: {str(e)}"}), 500

# # Get all resources endpoint
# @app.route("/resources", methods=["GET"])
# def get_resources():
#     try:
#         resources = list(resources_collection.find({}))
#         # Convert ObjectId to string for JSON serialization
#         for resource in resources:
#             resource["_id"] = str(resource["_id"])
#             if 'upload_timestamp' in resource:
#                 if isinstance(resource['upload_timestamp'], datetime):
#                     resource['upload_timestamp'] = resource['upload_timestamp'].isoformat()
        
#         return jsonify({
#             "resources": resources,
#             "count": len(resources)
#         }), 200
#     except Exception as e:
#         return jsonify({"error": f"Error fetching resources: {str(e)}"}), 500

# # Get all projects endpoint  
# @app.route("/projects", methods=["GET"])
# def get_projects():
#     try:
#         projects = list(projects_collection.find({}))
#         # Convert ObjectId to string for JSON serialization
#         for project in projects:
#             project["_id"] = str(project["_id"])
#             if 'created_at' in project:
#                 if isinstance(project['created_at'], datetime):
#                     project['created_at'] = project['created_at'].isoformat()
        
#         return jsonify({
#             "projects": projects,
#             "count": len(projects)
#         }), 200
#     except Exception as e:
#         return jsonify({"error": f"Error fetching projects: {str(e)}"}), 500

# if __name__ == "__main__":
#     print("Starting Flask server...")
#     print("Testing MongoDB connection...")
#     try:
#         client.admin.command('ping')
#         print("✅ MongoDB connected successfully")
#     except Exception as e:
#         print(f"❌ MongoDB connection failed: {e}")
    
#     app.run(debug=True, host="0.0.0.0", port=5000)


from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import google.generativeai as genai
import json
import PyPDF2
import uuid
from datetime import datetime
import io
import traceback

app = Flask(__name__)
CORS(app, origins="*", allow_headers="*", methods="*")

# MongoDB Configuration
MONGO_URI = "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority"
client = MongoClient(MONGO_URI)
db = client["hackpro"]
resources_collection = db["resources"]
projects_collection = db["projects"]

# Gemini AI Configuration
genai.configure(api_key="AIzaSyA9GCF4g_fWDzFuj3asYJ9I4TdYiSxLB7U")

def extract_text_from_pdf(file):
    """Extract text from uploaded PDF file"""
    text = ""
    try:
        print(f"Starting PDF extraction for file: {file.filename}")
        # Reset file pointer to beginning
        file.seek(0)
        
        # Use BytesIO to handle the file properly
        pdf_file = io.BytesIO(file.read())
        reader = PyPDF2.PdfReader(pdf_file)
        
        print(f"PDF has {len(reader.pages)} pages")
        
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
                print(f"Extracted text from page {i+1}: {len(page_text)} characters")
                
        print(f"Total extracted text length: {len(text)}")
        
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        print(f"Exception type: {type(e)}")
        traceback.print_exc()
        raise e
    
    return text.strip()

def process_resource_upload(file, resources_collection, genai):
    """Process uploaded file, extract resource data using Gemini AI, and save to MongoDB"""
    print(f"=== Starting resource upload process ===")
    
    if file.filename == "":
        raise ValueError("No file selected")
    if not file.filename.lower().endswith('.pdf'):
        raise ValueError("Only PDF files are allowed")

    print(f"Processing resource file: {file.filename}")
    pdf_text = extract_text_from_pdf(file)
    if not pdf_text:
        raise ValueError("No text found in PDF")

    print("PDF text extracted successfully")
    print(f"First 200 characters of extracted text: {pdf_text[:200]}...")

    # Enhanced prompt for resource extraction
    prompt = f"""
Extract resource/employee information from the following text and return ONLY valid JSON format without any extra text or markdown:

{{
  "name": "",
  "role": "",
  "type": "employee",
  "location": "",
  "timezone": "",
  "skills": [
    {{ "name": "", "proficiency": "intermediate" }}
  ],
  "capacity_hours_per_week": 40,
  "current_commitments": [],
  "availability_start_date": "",
  "compliance": {{
    "nda_signed": false,
    "geo_restricted": false
  }},
  "cost_info": {{
    "hourly_rate": 0,
    "currency": "USD"
  }},
  "experience_years": 0,
  "seniority_level": "",
  "contact_info": {{
    "email": "",
    "phone": ""
  }}
}}

Instructions:
- Extract name, role, location, skills, experience, hourly rate, and contact information
- If hourly rate is not mentioned, set to 0
- For skills, extract technical skills mentioned
- Set seniority_level as: Junior (0-2 years), Mid (2-5 years), Senior (5+ years)
- Return only the JSON, no other text

PDF content:
{pdf_text[:3000]}
"""

    print("Sending to Gemini API...")
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        ai_text = response.text.strip()
        print("Gemini Response received")
        print(f"Raw Gemini response: {ai_text[:500]}...")

        # Clean JSON response
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:]
        if ai_text.startswith("```"):
            ai_text = ai_text[3:]
        if ai_text.endswith("```"):
            ai_text = ai_text[:-3]

        print(f"Cleaned response: {ai_text[:300]}...")

        # Parse JSON
        extracted_data = json.loads(ai_text.strip())
        print("JSON parsed successfully")
        
        # Add metadata
        extracted_data["resource_id"] = str(uuid.uuid4())
        extracted_data["upload_timestamp"] = datetime.utcnow()
        extracted_data["filename"] = file.filename
        extracted_data["status"] = "active"

        print(f"About to save to MongoDB: {extracted_data}")

        # Save to MongoDB
        result = resources_collection.insert_one(extracted_data)
        extracted_data["_id"] = str(result.inserted_id)
        
        print(f"✅ Resource saved to MongoDB with ID: {result.inserted_id}")
        return extracted_data

    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error: {e}")
        print(f"Raw AI response that failed to parse: {ai_text}")
        raise ValueError(f"Failed to parse AI response as JSON: {str(e)}")
    except Exception as e:
        print(f"❌ Error in process_resource_upload: {e}")
        traceback.print_exc()
        raise e

def process_project_upload(file, projects_collection, genai):
    """Process uploaded project PDF and extract project data"""
    print(f"=== Starting project upload process ===")
    
    if file.filename == "":
        raise ValueError("No file selected")
    if not file.filename.lower().endswith('.pdf'):
        raise ValueError("Only PDF files are allowed")

    print(f"Processing project file: {file.filename}")
    pdf_text = extract_text_from_pdf(file)
    if not pdf_text:
        raise ValueError("No text found in PDF")

    print(f"First 200 characters of extracted text: {pdf_text[:200]}...")

    # Enhanced prompt for project extraction
    prompt = f"""
Extract project information from the following text and return ONLY valid JSON format without any extra text or markdown:

{{
  "name": "",
  "client_type": "",
  "start_date": "",
  "end_date": "",
  "description": "",
  "milestones": [
    {{ "name": "", "due_date": "" }}
  ],
  "staffing_needs": [
    {{
      "role": "",
      "skill": "",
      "count": 1,
      "seniority": "",
      "no_longer_needed": false
    }}
  ],
  "constraints": {{
    "priority": "medium",
    "budget_cap": 0,
    "nda_required": false,
    "geo_restriction": ""
  }},
  "status": "active",
  "assigned_resources": []
}}

Instructions:
- Extract project name, client type, dates, requirements, and constraints
- For staffing_needs, extract required roles, skills, and counts
- Set priority as: high, medium, or low
- Extract budget information if available
- Parse dates in YYYY-MM-DD format
- Return only the JSON, no other text

PDF content:
{pdf_text[:3000]}
"""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        ai_text = response.text.strip()
        print("Gemini Response received")
        print(f"Raw Gemini response: {ai_text[:500]}...")

        # Clean JSON response
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:]
        if ai_text.startswith("```"):
            ai_text = ai_text[3:]
        if ai_text.endswith("```"):
            ai_text = ai_text[:-3]

        # Parse JSON
        extracted_data = json.loads(ai_text.strip())
        print("JSON parsed successfully")

        # Add metadata
        extracted_data["project_id"] = str(uuid.uuid4())
        extracted_data["created_at"] = datetime.utcnow()
        extracted_data["filename"] = file.filename

        print(f"About to save project to MongoDB: {extracted_data}")

        # Save to MongoDB
        result = projects_collection.insert_one(extracted_data)
        extracted_data["_id"] = str(result.inserted_id)

        print(f"✅ Project saved to MongoDB with ID: {result.inserted_id}")
        return extracted_data

    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error: {e}")
        print(f"Raw AI response that failed to parse: {ai_text}")
        raise ValueError(f"Failed to parse AI response as JSON: {str(e)}")
    except Exception as e:
        print(f"❌ Error in process_project_upload: {e}")
        traceback.print_exc()
        raise e

@app.route("/upload-resources", methods=["POST", "OPTIONS"])
def upload_resource():
    print(f"\n🔵 Received {request.method} request to /upload-resources")
    print(f"Request headers: {dict(request.headers)}")
    print(f"Request files: {list(request.files.keys())}")
    
    if request.method == "OPTIONS":
        print("Handling OPTIONS request")
        return jsonify({"message": "OK"}), 200
    
    try:
        print("Processing POST request for resource upload")
        
        if "file" not in request.files:
            print("❌ No 'file' key in request.files")
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files["file"]
        print(f"File object: {file}")
        print(f"Filename: {file.filename}")
        print(f"Content type: {file.content_type}")
        
        if file.filename == "":
            print("❌ Empty filename")
            return jsonify({"error": "No file selected"}), 400
            
        print(f"Processing file: {file.filename}")
        
        # Test MongoDB connection
        try:
            client.admin.command('ping')
            print("✅ MongoDB connection verified")
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            return jsonify({"error": "Database connection failed"}), 500
        
        extracted_data = process_resource_upload(file, resources_collection, genai)
        
        # Convert datetime objects to strings for JSON serialization
        if 'upload_timestamp' in extracted_data:
            extracted_data['upload_timestamp'] = extracted_data['upload_timestamp'].isoformat()
        if 'created_at' in extracted_data:
            extracted_data['created_at'] = extracted_data['created_at'].isoformat()
        
        print("✅ Resource upload completed successfully")
        return jsonify({
            "message": "Resource processed and saved successfully",
            "data": extracted_data
        }), 200
        
    except ValueError as ve:
        print(f"❌ Validation error: {ve}")
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        print(f"❌ Server error: {e}")
        traceback.print_exc()
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route("/upload-projects", methods=["POST", "OPTIONS"])    
def upload_project():
    print(f"\n🟢 Received {request.method} request to /upload-projects")
    print(f"Request headers: {dict(request.headers)}")
    print(f"Request files: {list(request.files.keys())}")
    
    if request.method == "OPTIONS":
        print("Handling OPTIONS request")
        return jsonify({"message": "OK"}), 200
    
    try:
        print("Processing POST request for project upload")
        
        if "file" not in request.files:
            print("❌ No 'file' key in request.files")
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files["file"]
        print(f"File object: {file}")
        print(f"Filename: {file.filename}")
        print(f"Content type: {file.content_type}")
        
        if file.filename == "":
            print("❌ Empty filename")
            return jsonify({"error": "No file selected"}), 400
            
        print(f"Processing project file: {file.filename}")
        
        # Test MongoDB connection
        try:
            client.admin.command('ping')
            print("✅ MongoDB connection verified")
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            return jsonify({"error": "Database connection failed"}), 500
        
        extracted_data = process_project_upload(file, projects_collection, genai)
        
        # Convert datetime objects to strings for JSON serialization
        if 'created_at' in extracted_data:
            extracted_data['created_at'] = extracted_data['created_at'].isoformat()
        
        print("✅ Project upload completed successfully")
        return jsonify({
            "message": "Project processed and saved successfully", 
            "data": extracted_data
        }), 200
        
    except ValueError as ve:
        print(f"❌ Validation error: {ve}")
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        print(f"❌ Server error: {e}")
        traceback.print_exc()
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route("/chat", methods=["POST", "OPTIONS"])
def chat():
    print(f"\n🔵 Received {request.method} request to /chat")
    if request.method == "OPTIONS":
        print("Handling OPTIONS request for /chat")
        return jsonify({"message": "OK"}), 200

    try:
        print(f"Request JSON: {request.get_json(silent=True)}") # Log raw JSON
        data = request.get_json()
        user_query = data.get("query")
        session_id = data.get("session_id") # Not used in this simple example, but good for context

        if not user_query:
            print("❌ No query provided in request.")
            return jsonify({"error": "No query provided"}), 400

        print(f"Received query: '{user_query}' for session '{session_id}'")

        # Initialize Gemini model
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        # Generate content based on the user query
        try:
            response = model.generate_content(user_query)
            ai_response_text = response.text
            print(f"Gemini AI response: {ai_response_text}")
        except Exception as gemini_e:
            print(f"❌ Error generating content from Gemini API: {gemini_e}")
            traceback.print_exc()
            return jsonify({"error": f"AI generation error: {str(gemini_e)}"}), 500

        return jsonify({
            "message": ai_response_text,
            "recommendations": [], # Placeholder for future recommendations
            "intent": "general_query", # Placeholder for future intent analysis
            "analysis": {"query": user_query} # Placeholder for future analysis
        }), 200

    except Exception as e:
        print(f"❌ Error in /chat endpoint: {e}")
        traceback.print_exc()
        return jsonify({"error": f"Server error: {str(e)}"}), 500

# Test endpoint to verify MongoDB connection
@app.route("/test-db", methods=["GET"])
def test_db():
    try:
        client.admin.command('ping')
        count = resources_collection.count_documents({})
        project_count = projects_collection.count_documents({})
        return jsonify({
            "message": "Database connection successful",
            "resources_count": count,
            "projects_count": project_count
        }), 200
    except Exception as e:
        return jsonify({"error": f"Database connection failed: {str(e)}"}), 500

# Get all resources endpoint
@app.route("/resources", methods=["GET"])
def get_resources():
    try:
        resources = list(resources_collection.find({}))
        # Convert ObjectId to string for JSON serialization
        for resource in resources:
            resource["_id"] = str(resource["_id"])
            if 'upload_timestamp' in resource:
                if isinstance(resource['upload_timestamp'], datetime):
                    resource['upload_timestamp'] = resource['upload_timestamp'].isoformat()
        
        return jsonify({
            "resources": resources,
            "count": len(resources)
        }), 200
    except Exception as e:
        return jsonify({"error": f"Error fetching resources: {str(e)}"}), 500

# Get all projects endpoint
@app.route("/projects", methods=["GET"])
def get_projects():
    try:
        projects = list(projects_collection.find({}))
        # Convert ObjectId to string for JSON serialization
        for project in projects:
            project["_id"] = str(project["_id"])
            if 'created_at' in project:
                if isinstance(project['created_at'], datetime):
                    project['created_at'] = project['created_at'].isoformat()
        
        return jsonify({
            "projects": projects,
            "count": len(projects)
        }), 200
    except Exception as e:
        return jsonify({"error": f"Error fetching projects: {str(e)}"}), 500

# Add a simple test endpoint to check if server is working
@app.route("/test", methods=["GET"])
def test():
    return jsonify({"message": "Server is working!", "timestamp": datetime.utcnow().isoformat()}), 200

if __name__ == "__main__":
    print("Starting Flask server...")
    print("Testing MongoDB connection...")
    try:
        client.admin.command('ping')
        resource_count = resources_collection.count_documents({})
        project_count = projects_collection.count_documents({})
        print(f"✅ MongoDB connected successfully! Found {resource_count} resources and {project_count} projects.")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
    
    print("\nAvailable endpoints:")
    print("POST /upload-resources - Upload resource PDFs")
    print("POST /upload-projects - Upload project PDFs")
    print("POST /chat - Chat with AI assistant")
    print("GET /resources - Get all resources")
    print("GET /projects - Get all projects")
    print("GET /test-db - Test database connection")
    print("GET /test - Simple server test")
    
    app.run(debug=True, host="0.0.0.0", port=5001)