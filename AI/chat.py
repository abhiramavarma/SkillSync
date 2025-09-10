from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from datetime import datetime, timedelta
import json
import re
from typing import Dict, List, Optional
import uuid
import os
from bson import ObjectId
import google.generativeai as genai

app = Flask(__name__)

# ✅ COMPREHENSIVE CORS CONFIGURATION
CORS(app, 
     resources={
         r"/*": {
             "origins": ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"],
             "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
             "allow_headers": ["Content-Type", "Authorization", "Accept", "Origin", "X-Requested-With"],
             "supports_credentials": True
         }
     })

GEMINI_API_KEY = 'AIzaSyAn8z-CzYtetGeiSHKf9WPvpt6PE05_PdM'

MONGODB_URI = "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority"
try:
    if GEMINI_API_KEY and GEMINI_API_KEY != 'AIzaSyAn8z-CzYtetGeiSHKf9WPvpt6PE05_PdM':
        genai.configure(api_key=GEMINI_API_KEY)
        gemini_model = genai.GenerativeModel('gemini-pro')
        GEMINI_ENABLED = True
        print("✅ Gemini AI initialized successfully")
    else:
        GEMINI_ENABLED = False
        print("⚠️  Gemini API key not set - using fallback responses")
except Exception as e:
    GEMINI_ENABLED = False
    print(f"⚠️  Gemini initialization failed: {e} - using fallback responses")

# MongoDB Atlas Configuration (with error handling)
try:
    if MONGODB_URI and MONGODB_URI != 'mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority':
        client = MongoClient(MONGODB_URI)
        db = client['hackpro']
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB Atlas connected successfully")
        
        # Collections
        resources_collection = db['resources']
        allocations_collection = db['allocations']
        projects_collection = db['projects']
        chat_history_collection = db['chat_history']
        MONGODB_ENABLED = True
    else:
        MONGODB_ENABLED = False
        print("⚠️  MongoDB URI not set - using mock data")
except Exception as e:
    MONGODB_ENABLED = False
    print(f"⚠️  MongoDB connection failed: {e} - using mock data")

# ✅ EXPLICIT CORS HEADERS FOR ALL RESPONSES
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,Accept,Origin,X-Requested-With')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

# ✅ HANDLE PREFLIGHT REQUESTS
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = jsonify({'status': 'OK'})
        response.status_code = 200
        return response

# ✅ HEALTH CHECK ENDPOINT
@app.route('/health', methods=['GET', 'OPTIONS'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'Flask server is running!',
        'timestamp': datetime.now().isoformat(),
        'gemini_enabled': GEMINI_ENABLED,
        'mongodb_enabled': MONGODB_ENABLED,
        'cors_enabled': True
    }), 200

def get_gemini_response(prompt):
    """Get response from Gemini with fallback"""
    if GEMINI_ENABLED:
        try:
            response = gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Gemini error: {e}")
            return None
    return None

def analyze_user_intent(user_message):
    query_lower = user_message.lower()

    # Detect intent
    if any(word in query_lower for word in ['find', 'need', 'search', 'looking for']):
        intent = 'search'
    elif any(word in query_lower for word in ['allocate', 'assign', 'book']):
        intent = 'allocate'
    elif any(word in query_lower for word in ['show', 'list', 'view']):
        intent = 'show'
    else:
        intent = 'general'

    # Extract numbers
    numbers = re.findall(r'\b(\d+)\b', user_message)
    count = int(numbers[0]) if numbers else 1

    # Expanded skills/roles dictionary
    SKILLS = ['react', 'python', 'javascript', 'node', 'django', 'figma', 'ai', 'ml', 'machine learning', 'deep learning', 'nlp']
    ROLES = ['developer', 'engineer', 'designer', 'ai engineer', 'ml engineer', 'data scientist']

    skills = [s.title() for s in SKILLS if s in query_lower]
    roles = [r.title() for r in ROLES if r in query_lower]

    return {
        "intent": intent,
        "requirements": {
            "count": count,
            "skills": skills,
            "roles": roles,
            "location": None
        },
        "friendly_response": f"I'd be happy to help you with that! Let me {intent} for you."
    }

def search_resources(requirements):
    if not MONGODB_ENABLED:
        return []  # no mock fallback

    query_filter = {'availability': {'$in': ['Available', 'Partially Available']}}

    if requirements.get('skills'):
        skills_regex = '|'.join(requirements['skills'])
        query_filter['skills.name'] = {'$regex': skills_regex, '$options': 'i'}

    if requirements.get('roles'):
        roles_regex = '|'.join(requirements['roles'])
        query_filter['role'] = {'$regex': '|'.join(requirements['roles']), '$options': 'i'}

    resources = list(resources_collection.find(query_filter).limit(requirements.get('count', 5)))
    return resources



def format_resources_for_display(resources, requirements):
    """Format resources for chat display"""
    formatted = []
    
    for resource in resources:
        formatted_resource = {
            'role': resource.get('role', 'Not specified'),
            'required_skill': ', '.join(requirements.get('skills', [])) or 'General',
            'required_count': requirements.get('count', 1),
            'found_count': len(resources),
            'recommended': [{
                'resource': {
                    'name': resource.get('name', 'Unknown'),
                    'role': resource.get('role', 'Not specified'),
                    'location': resource.get('location', 'Not specified'),
                    'skills': resource.get('skills', []),
                    'cost_info': resource.get('cost_info', {'hourly_rate': 0}),
                    'availability': resource.get('availability', 'Unknown'),
                    '_id': str(resource.get('_id', ''))
                },
                'fit_score': 0.4
            }]
        }
        formatted.append(formatted_resource)
    
    return formatted

# ✅ MAIN CHAT ENDPOINT
@app.route('/chat', methods=['POST', 'OPTIONS'])
def chat():
    # Handle preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'OK'}), 200
    
    try:
        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({
                'message': 'No data received',
                'error': True
            }), 400
        
        query = data.get('query', '')
        session_id = data.get('session_id', 'default')
        
        print(f"📩 Received message: {query}")
        
        # Analyze user intent
        analysis = analyze_user_intent(query)
        intent = analysis.get('intent', 'general')
        requirements = analysis.get('requirements', {})
        
        # Generate response based on intent
        if intent == 'search':
            resources = search_resources(requirements)
            
            if GEMINI_ENABLED:
                context_prompt = f"""
                User asked: "{query}"
                I found {len(resources)} resources: {[r.get('name') for r in resources]}
                
                Write a friendly, conversational response explaining what I found.
                """
                ai_response = get_gemini_response(context_prompt) or f"Great! I found {len(resources)} resources that match your requirements!"
            else:
                ai_response = f"Perfect! I found {len(resources)} excellent resources for you:"
            
            response_data = {
                'message': ai_response,
                'recommendations': format_resources_for_display(resources, requirements),
                'intent': intent,
                'analysis': analysis
            }
        
        elif intent == 'allocate':
            if GEMINI_ENABLED:
                ai_response = get_gemini_response(f"Respond warmly to this allocation request: '{query}'") or "I'd be happy to help you allocate resources!"
            else:
                ai_response = "I'd be happy to help you allocate resources to your project!"
            
            response_data = {
                'message': ai_response + " (Allocation feature coming soon!)",
                'recommendations': [],
                'intent': intent,
                'analysis': analysis
            }
        
        elif intent == 'show':
            resources = search_resources({'count': 5})
            
            if GEMINI_ENABLED:
                ai_response = get_gemini_response(f"Respond warmly to showing resources: '{query}'") or "Here are the available resources:"
            else:
                ai_response = "Here are our currently available resources:"
            
            response_data = {
                'message': ai_response,
                'recommendations': format_resources_for_display(resources, requirements),
                'intent': intent,
                'analysis': analysis
            }
        
        else:
            if GEMINI_ENABLED:
                ai_response = get_gemini_response(f"Respond helpfully to this general query about resource allocation: '{query}'")
                if not ai_response:
                    ai_response = "I'm here to help you find and manage resources for your projects! What can I do for you?"
            else:
                ai_response = "I'm here to help you find and manage resources for your projects! You can ask me to find developers, designers, or other professionals."
            
            response_data = {
                'message': ai_response,
                'recommendations': [],
                'intent': intent,
                'analysis': analysis
            }
        
        # Save to chat history if MongoDB is enabled
        if MONGODB_ENABLED:
            try:
                chat_message = {
                    'user_message': query,
                    'bot_response': response_data['message'],
                    'intent': intent,
                    'requirements': requirements,
                    'timestamp': datetime.now().isoformat(),
                    'session_id': session_id
                }
                chat_history_collection.insert_one(chat_message)
            except Exception as e:
                print(f"Failed to save chat history: {e}")
        
        print(f"✅ Sending response for intent: {intent}")
        return jsonify(response_data), 200
        
    except Exception as e:
        print(f"❌ Chat error: {e}")
        return jsonify({
            'message': f"I apologize, but I encountered an error: {str(e)}",
            'error': True
        }), 500

# ✅ SEED DATA ENDPOINT
@app.route('/api/auto-allocate', methods=['POST'])
def auto_allocate():
    try:
        data = request.json
        project_id = data.get("project_id")
        
        if not project_id:
            return jsonify({"success": False, "error": "Project ID is required"}), 400
        
        project = projects_collection.find_one({"_id": ObjectId(project_id)})
        if not project:
            return jsonify({"success": False, "error": "Project not found"}), 404
        
        # Get recommendations
        recommendations = recommend_resources_with_threshold(project, threshold=0.6)
        
        allocated_resources = []
        
        for rec in recommendations:
            role = rec["role"]
            skill = rec["required_skill"]
            for candidate in rec["recommended"]:  # top-N already sorted
                resource = candidate["resource"]
                resource_id = resource["_id"]
                
                # Mark staffing need as fulfilled
                for need in project.get("staffing_needs", []):
                    if need.get("role") == role and need.get("skill") == skill and not need.get("no_longer_needed", False):
                        need["no_longer_needed"] = True
                        need["fulfilled_by"] = {
                            "resource_id": resource_id,
                            "resource_name": resource.get("name"),
                            "allocated_at": datetime.now().isoformat()
                        }
                
                # Create assignment record
                assignment_record = {
                    "resource_id": resource_id,
                    "resource_name": resource.get("name"),
                    "actual_role": resource.get("role", ""),
                    "all_skills": resource.get("skills", []),
                    "assigned_for_role": role,
                    "assigned_for_skill": skill,
                    "allocated_at": datetime.now(),
                    "allocation_status": "active",
                    "allocation_percent": 100
                }
                
                # Update project
                projects_collection.update_one(
                    {"_id": project["_id"]},
                    {
                        "$push": {"assigned_resources": assignment_record},
                        "$set": {"staffing_needs": project["staffing_needs"], "last_updated": datetime.now()}
                    }
                )
                
                # Update resource
                commitment_record = {
                    "project_id": str(project["_id"]),
                    "project_name": project.get("name", "Unknown Project"),
                    "assigned_for_role": role,
                    "actual_role": resource.get("role", ""),
                    "allocation_percent": 100,
                    "start_date": datetime.now().strftime("%Y-%m-%d"),
                    "status": "active"
                }
                
                resources_collection.update_one(
                    {"_id": ObjectId(resource_id)},
                    {
                        "$push": {"current_commitments": commitment_record},
                        "$set": {"last_updated": datetime.now()}
                    }
                )
                
                allocated_resources.append(assignment_record)
        
        return jsonify({
            "success": True,
            "message": "Resources auto-allocated based on fit score",
            "allocated_resources": allocated_resources
        }), 200
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/seed-data', methods=['POST'])
def seed_data():
    if not MONGODB_ENABLED:
        return jsonify({"error": "MongoDB not enabled, cannot seed data"}), 400

    # Example seed data
    resources_collection.insert_many([
        {
            "name": "Alice Johnson",
            "role": "AI Engineer",
            "location": "UK",
            "skills": [{"name": "AI", "proficiency": "Advanced"}, {"name": "ML", "proficiency": "Intermediate"}],
            "cost_info": {"hourly_rate": 50},
            "availability": "Available"
        }
    ])
    return jsonify({"message": "Seed data inserted"})

@app.route('/resources', methods=['GET'])
def get_resources():
    if not MONGODB_ENABLED:
        return jsonify({"error": "MongoDB not enabled"}), 400

    resources = list(resources_collection.find())
    for r in resources:
        r['_id'] = str(r['_id'])
    return jsonify(resources)
if __name__ == '__main__':
    print("🚀 Starting AI Resource Assistant...")
    print(f"🌐 CORS enabled for: http://localhost:3000, http://localhost:5173")
    print(f"🤖 Gemini AI: {'✅ Enabled' if GEMINI_ENABLED else '❌ Disabled (set GEMINI_API_KEY)'}")
    print(f"🗄️  MongoDB: {'✅ Enabled' if MONGODB_ENABLED else '❌ Disabled (set MONGODB_URI)'}")
    print("📡 Server will work with mock data if external services are unavailable")
    print("🔗 Test connection: http://localhost:5000/health")
    
    app.run(debug=True, host='0.0.0.0', port=5001)

