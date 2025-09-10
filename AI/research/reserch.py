# from fastapi import FastAPI
# from controllers.project_controller import recommend_resources
# from pydantic import BaseModel

# app = FastAPI()

# class ProjectInput(BaseModel):
#     name: str
#     start_date: str
#     staffing_needs: list
#     constraints: dict

# @app.post("/projects")
# def create_project(project: ProjectInput):
#     # Save project to MongoDB (omitted for brevity)
#     recommendations = recommend_resources(project)
#     return {"project": project.model_dump(), "recommendations": recommendations}
# import os
# import google.generativeai as genai
# import PyPDF2
# from flask import Flask, request, jsonify
# from pymongo import MongoClient
# import json

# app = Flask(__name__)

# # Load API key
# genai.configure(api_key=os.getenv("QaZmadpb_SOOL0Es5MuX6Nmcg_XL7LR995bCzLXj5clVlv3au0cUA"))

# # MongoDB connection
# client = MongoClient("mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/mernproject?retryWrites=true&w=majority")  # update if remote
# db = client["hackpro"]
# resources_collection = db["resources"]

# # PDF text extractor
# def extract_text_from_pdf(file_path):
#     text = ""
#     with open(file_path, "rb") as f:
#         reader = PyPDF2.PdfReader(f)
#         for page in reader.pages:
#             text += page.extract_text() + "\n"
#     return text

# @app.route("/upload-project", methods=["POST"])
# def upload_project():
#     if "file" not in request.files:
#         return jsonify({"error": "No file provided"}), 400

#     file = request.files["file"]
#     file_path = os.path.join("uploads", file.filename)
#     os.makedirs("uploads", exist_ok=True)
#     file.save(file_path)

#     pdf_text = extract_text_from_pdf(file_path)

#     model = genai.GenerativeModel("gemini-1.5-flash")
#     prompt = f"""
#     Extract the following details from the text and return only valid JSON:
#     {{
#       "resource_id": "",
#       "name": "",
#       "role": "",
#       "type": "",
#       "location": "",
#       "timezone": "",
#       "skills": [
#         {{ "name": "", "proficiency": "" }}
#       ],
#       "capacity_hours_per_week": 0,
#       "current_commitments": [
#         {{ "project_id": "", "allocation_percent": 0 }}
#       ],
#       "availability_start_date": "",
#       "compliance": {{
#         "nda_signed": false,
#         "geo_restricted": false
#       }},
#       "cost_info": {{
#         "hourly_rate": 0,
#         "currency": ""
#       }}
#     }}

#     PDF content:
#     {pdf_text}
#     """

#     response = model.generate_content(prompt)
#     extracted_data = json.loads(response.text)  # Convert Gemini response to dict

#     # Save to MongoDB
#     resources_collection.insert_one(extracted_data)

#     return jsonify({"message": "Resource saved successfully", "data": extracted_data})
# import os
# import json
# import google.generativeai as genai
# import PyPDF2
# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from pymongo import MongoClient

# app = Flask(__name__)
# CORS(app, origins=["http://localhost:3000"])

# # 🔹 Configure Gemini API (use environment variable for security)
# genai.configure(api_key="M2k15rp2RA4u6fM1ktOcyzGVju0o7HwZoWGGqca0uzjT3BlbkFJkE8MFhT9Ftw9PNqBpkatY")

# # 🔹 MongoDB Atlas connection
# MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority")
# client = MongoClient(MONGO_URI)
# db = client["hackpro"]
# resources_collection = db["resources"]

# # 🔹 PDF text extractor
# def extract_text_from_pdf(file_path):
#     text = ""
#     with open(file_path, "rb") as f:
#         reader = PyPDF2.PdfReader(f)
#         for page in reader.pages:
#             page_text = page.extract_text()
#             if page_text:
#                 text += page_text + "\n"
#     return text.strip()

# # 🔹 Upload & Process API
# @app.route("/upload-project", methods=["POST"])
# def upload_project():
#     if "file" not in request.files:
#         return jsonify({"error": "No file provided"}), 400

#     file = request.files["file"]
#     file_path = os.path.join("uploads", file.filename)
#     os.makedirs("uploads", exist_ok=True)
#     file.save(file_path)

#     # Extract text from PDF
#     pdf_text = extract_text_from_pdf(file_path)

#     # Call Gemini to extract structured JSON
#     model = genai.GenerativeModel("gemini-1.5-flash")
#     prompt = f"""
#     Extract the following details from the text and return only valid JSON:
#     {{
#       "resource_id": "",
#       "name": "",
#       "role": "",
#       "type": "",
#       "location": "",
#       "timezone": "",
#       "skills": [
#         {{ "name": "", "proficiency": "" }}
#       ],
#       "capacity_hours_per_week": 0,
#       "current_commitments": [
#         {{ "project_id": "", "allocation_percent": 0 }}
#       ],
#       "availability_start_date": "",
#       "compliance": {{
#         "nda_signed": false,
#         "geo_restricted": false
#       }},
#       "cost_info": {{
#         "hourly_rate": 0,
#         "currency": ""
#       }}
#     }}

#     PDF content:
#     {pdf_text}
#     """

#     response = model.generate_content(prompt)

#     try:
#         extracted_data = json.loads(response.text)  # Ensure valid JSON
#     except json.JSONDecodeError:
#         return jsonify({"error": "Gemini did not return valid JSON", "raw": response.text}), 500

#     # Save to MongoDB
#     resources_collection.insert_one(extracted_data)

#     return jsonify({"message": "Resource saved successfully", "data": extracted_data})

# if __name__ == "__main__":
#     app.run(debug=True, port=5000)
