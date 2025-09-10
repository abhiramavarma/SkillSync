from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
import google.generativeai as genai
import numpy as np
from pymongo import MongoClient
import os
import re

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# 🔑 Gemini setup
genai.configure(api_key="AIzaSyDh5Cre-kXUmZEh1p4c4Vx7-fhmah_AC8Y")

# 🍃 MongoDB Atlas connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority")
client = MongoClient(MONGO_URI)
db = client["hackpro"]
resources_collection = db["resources"]
projects_collection = db["projects"]

def get_gemini_embedding(text: str):
    """Generate embeddings using Gemini API"""
    try:
        response = genai.embed_content(
            model="models/embedding-001",
            content=text
        )
        return response["embedding"]
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def cosine_similarity(vec1, vec2):
    """Calculate cosine similarity between two vectors"""
    if vec1 is None or vec2 is None:
        return 0.0
    v1, v2 = np.array(vec1), np.array(vec2)
    norm1, norm2 = np.linalg.norm(v1), np.linalg.norm(v2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return float(np.dot(v1, v2) / (norm1 * norm2))

def seniority_score(resource_role, required_seniority):
    """Calculate seniority match score"""
    resource_role_lower = resource_role.lower()
    required_seniority_lower = required_seniority.lower()
    
    if required_seniority_lower in resource_role_lower:
        return 1.0
    
    seniority_levels = {
        "junior": 1,
        "mid": 2, 
        "senior": 3,
        "lead": 4,
        "principal": 5
    }
    
    resource_level = 0
    required_level = seniority_levels.get(required_seniority_lower, 2)
    
    for level, value in seniority_levels.items():
        if level in resource_role_lower:
            resource_level = value
            break
    if resource_level >= required_level:
        return 0.9
    else:
        return 0.5

def availability_score(resource):
    """Calculate availability score based on current commitments"""
    if not resource.get("current_commitments"):
        return 1.0
    
    total_allocation = sum(commit.get("allocation_percent", 0) for commit in resource["current_commitments"])
    return max(0, (100 - total_allocation) / 100)

def compliance_score(resource, constraints):
    """Calculate compliance score based on project constraints"""
    score = 1.0
    
    compliance_data = resource.get("compliance", {})
    
    if constraints.get("nda_required") and not compliance_data.get("nda_signed", False):
        score -= 0.3
        
    if constraints.get("geo_restriction") == "US Only":
        resource_location = resource.get("location", "").upper()
        if "US" not in resource_location and "USA" not in resource_location and "UNITED STATES" not in resource_location:
            score -= 0.2
        
    return max(score, 0)

def total_fit_score(skill_sim, seniority, availability, compliance):
    """Calculate weighted total fit score"""
    return 0.4 * skill_sim + 0.2 * seniority + 0.2 * availability + 0.2 * compliance

def validate_role_skill_compatibility(role, skill):
    """Validate if a role and skill combination makes logical sense"""
    role_skill_mapping = {
        "AI Engineer": ["Python", "Machine Learning", "Computer Vision", "TensorFlow", "PyTorch", "Deep Learning", "NLP", "Data Science", "Artificial Intelligence"],
        "ML Engineer": ["Python", "Machine Learning", "Computer Vision", "TensorFlow", "PyTorch", "Deep Learning", "Data Science", "R", "Statistics"],
        "Data Scientist": ["Python", "R", "Machine Learning", "Statistics", "Data Analysis", "SQL", "Tableau", "Pandas", "NumPy"],
        "Backend Developer": ["Python", "Java", "Node.js", "C++", "Go", "Rust", "API", "Database", "SQL", "Django", "Flask"],
        "Frontend Developer": ["React", "Angular", "Vue.js", "JavaScript", "TypeScript", "HTML", "CSS", "UI", "jQuery"],
        "Full-stack Developer": ["React", "Angular", "Vue.js", "JavaScript", "TypeScript", "Python", "Java", "Node.js", "API", "HTML", "CSS"],
        "Mobile Developer": ["React Native", "Flutter", "Swift", "Kotlin", "Java", "Mobile", "iOS", "Android"],
        "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "Azure", "CI/CD", "Linux", "Python", "Bash", "Jenkins", "Terraform"],
        "Cloud Engineer": ["AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "Python", "Cloud Computing"],
        "Computer Vision Engineer": ["Computer Vision", "Python", "OpenCV", "TensorFlow", "PyTorch", "Image Processing"],
        "UX Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Design", "Wireframing", "User Experience"],
        "UI Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "Design", "Prototyping", "User Interface", "Visual Design"],
        "Product Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Design", "Product Design"],
        "Graphic Designer": ["Adobe Photoshop", "Adobe Illustrator", "Design", "Figma", "Graphic Design", "Visual Design"],
        "Project Manager": ["Project Management", "Scrum", "Agile", "JIRA", "Communication", "Leadership", "Planning"],
        "Product Manager": ["Product Management", "Analytics", "Strategy", "User Research", "Market Research"],
        "Engineering Manager": ["Leadership", "Management", "Python", "Java", "Technical Leadership", "Team Management"],
        "QA Engineer": ["Testing", "Selenium", "Automation", "QA", "Python", "Java", "Test Automation", "Quality Assurance"],
        "Security Engineer": ["Cybersecurity", "Python", "Penetration Testing", "Security", "Network Security"],
        "Database Admin": ["SQL", "Database", "MySQL", "PostgreSQL", "MongoDB", "Database Administration"],
        "Research Scientist": ["Research", "Python", "Machine Learning", "Statistics", "Data Analysis", "Academic Research"],
    }
    
    role_clean = role.strip().lower()
    skill_clean = skill.strip().lower()
    
    compatible_skills = []
    for role_key, skills in role_skill_mapping.items():
        if role_key.lower() in role_clean or any(word in role_clean for word in role_key.lower().split()):
            compatible_skills.extend([s.lower() for s in skills])
    
    if compatible_skills:
        return any(skill_clean in compatible_skill or compatible_skill in skill_clean 
                  for compatible_skill in compatible_skills)
    
    return True

def get_suggested_roles_for_skill(skill):
    """Suggest appropriate roles for a given skill"""
    skill_role_mapping = {
        "Computer Vision": ["AI Engineer", "ML Engineer", "Computer Vision Engineer", "Data Scientist", "Research Scientist"],
        "Machine Learning": ["AI Engineer", "ML Engineer", "Data Scientist", "Research Scientist"],
        "React": ["Frontend Developer", "Full-stack Developer", "React Developer"],
        "Python": ["Backend Developer", "AI Engineer", "Data Scientist", "Full-stack Developer", "ML Engineer"],
        "UI/UX": ["UX Designer", "UI Designer", "Product Designer"],
        "Design": ["UX Designer", "UI Designer", "Graphic Designer", "Product Designer"],
        "JavaScript": ["Frontend Developer", "Full-stack Developer", "Backend Developer"],
        "TensorFlow": ["AI Engineer", "ML Engineer", "Data Scientist"],
        "AWS": ["DevOps Engineer", "Cloud Engineer", "Backend Developer"],
        "SQL": ["Backend Developer", "Database Admin", "Data Scientist"],
    }
    
    skill_clean = skill.lower()
    for skill_key, roles in skill_role_mapping.items():
        if skill_key.lower() in skill_clean or skill_clean in skill_key.lower():
            return roles
    
    return ["Please specify a more appropriate role for this skill"]

def get_resources_from_mongodb(filters=None):
    """Fetch resources from MongoDB with optional filters"""
    try:
        if filters:
            resources = list(resources_collection.find(filters))
        else:
            resources = list(resources_collection.find())
        
        return resources
    except Exception as e:
        print(f"Error fetching resources from MongoDB: {e}")
        return []

def parse_chat_message(message):
    """Parse natural language chat message to extract project requirements"""
    message_lower = message.lower()
    
    # Extract number of people needed
    numbers = re.findall(r'\b(\w+)\b', message)
    count = 1
    number_words = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
    }
    
    for word in numbers:
        if word in number_words:
            count = number_words[word]
            break
        elif word.isdigit():
            count = int(word)
            break
    
    # Extract role/skill keywords
    roles_mentioned = []
    skills_mentioned = []
    
    role_keywords = {
        'ai engineer': 'AI Engineer',
        'ml engineer': 'ML Engineer', 
        'machine learning engineer': 'ML Engineer',
        'data scientist': 'Data Scientist',
        'frontend developer': 'Frontend Developer',
        'backend developer': 'Backend Developer',
        'fullstack developer': 'Full-stack Developer',
        'full-stack developer': 'Full-stack Developer',
        'devops engineer': 'DevOps Engineer',
        'ux designer': 'UX Designer',
        'ui designer': 'UI Designer'
    }
    
    skill_keywords = {
        'python': 'Python',
        'react': 'React',
        'javascript': 'JavaScript',
        'machine learning': 'Machine Learning',
        'computer vision': 'Computer Vision',
        'tensorflow': 'TensorFlow',
        'aws': 'AWS',
        'docker': 'Docker'
    }
    
    # Find roles
    for keyword, role in role_keywords.items():
        if keyword in message_lower:
            roles_mentioned.append(role)
    
    # Find skills
    for keyword, skill in skill_keywords.items():
        if keyword in message_lower:
            skills_mentioned.append(skill)
    
    # Extract seniority level
    seniority = 'Mid'  # default
    if 'junior' in message_lower:
        seniority = 'Junior'
    elif 'senior' in message_lower:
        seniority = 'Senior'
    elif 'lead' in message_lower:
        seniority = 'Lead'
    
    # Extract project name
    project_name = "New Project"
    if 'project' in message_lower:
        # Try to extract project name after "project"
        project_match = re.search(r'project\s+(\w+)', message_lower)
        if project_match:
            project_name = f"Project {project_match.group(1).title()}"
    
    # If no specific role mentioned, try to infer from skills
    if not roles_mentioned and skills_mentioned:
        for skill in skills_mentioned:
            suggested = get_suggested_roles_for_skill(skill)
            if suggested and suggested[0] != "Please specify a more appropriate role for this skill":
                roles_mentioned.append(suggested[0])
    
    # Default fallback
    if not roles_mentioned:
        roles_mentioned = ['AI Engineer']
    if not skills_mentioned:
        skills_mentioned = ['Python']
    
    staffing_needs = []
    for i, role in enumerate(roles_mentioned):
        skill = skills_mentioned[i] if i < len(skills_mentioned) else skills_mentioned[0]
        staffing_needs.append({
            "role": role,
            "skill": skill,
            "count": count if i == 0 else 1,  # First role gets the count, others get 1
            "seniority": seniority
        })
    
    return {
        "project_id": f"P{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "name": project_name,
        "start_date": "2025-09-20",  # Default to next week
        "staffing_needs": staffing_needs,
        "constraints": {
            "priority": "High",
            "nda_required": True,
            "geo_restriction": None
        }
    }

def recommend_resources(project):
    """Main recommendation function with one-person-one-role constraint"""
    recommendations = []
    assigned_resources = set()
    
    RESOURCES = get_resources_from_mongodb()
    if not RESOURCES:
        return recommendations
    
    project_text = f"{project['name']} {' '.join([need.get('skill', '') for need in project['staffing_needs']])}"
    project_embedding = get_gemini_embedding(project_text)
    
    if not project_embedding:
        return recommendations

    # Sort staffing needs by difficulty
    staffing_needs = sorted(project["staffing_needs"], 
                          key=lambda x: len([r for r in RESOURCES if any(s.get('name', '').lower() == x['skill'].lower() 
                                           for s in r.get('skills', []))]))

    for staff in staffing_needs:
        required_skill = staff["skill"]
        required_seniority = staff["seniority"]
        role = staff["role"]
        required_count = staff.get("count", 1)
        
        if not validate_role_skill_compatibility(role, required_skill):
            suggested_roles = get_suggested_roles_for_skill(required_skill)
            recommendations.append({
                "role": role,
                "required_skill": required_skill,
                "required_count": required_count,
                "found_count": 0,
                "error": f"'{role}' with '{required_skill}' skill doesn't make logical sense.",
                "suggested_roles": suggested_roles,
                "recommended": [],
            })
            continue

        scored_resources = []
        
        for resource in RESOURCES:
            resource_id = resource.get("_id") or resource.get("name")
            if resource_id in assigned_resources:
                continue
            
            # Date check
            resource_start = resource.get("availability_start_date", "2025-01-01")
            try:
                if "," in resource_start:
                    resource_date = datetime.strptime(resource_start, "%B %d, %Y")
                else:
                    resource_date = datetime.strptime(resource_start, "%Y-%m-%d")
                
                project_date = datetime.strptime(project["start_date"], "%Y-%m-%d")
                
                if resource_date > project_date:
                    continue
            except Exception:
                continue
            
            # Skill match check
            resource_skills = [skill.get("name", "").lower() for skill in resource.get("skills", [])]
            required_skill_lower = required_skill.lower()
            
            if required_skill_lower not in resource_skills:
                continue

            # Calculate scores
            resource_text = f"{resource.get('name', '')} {resource.get('role', '')} skills: {[s.get('name') for s in resource.get('skills', [])]}"
            resource_embedding = get_gemini_embedding(resource_text)
            
            if not resource_embedding:
                continue

            skill_sim = cosine_similarity(project_embedding, resource_embedding)
            seniority = seniority_score(resource.get("role", ""), required_seniority)
            availability = availability_score(resource)
            compliance = compliance_score(resource, project.get("constraints", {}))
            fit = total_fit_score(skill_sim, seniority, availability, compliance)

            scored_resources.append({
                "resource": resource,
                "fit_score": fit,
                "breakdown": {
                    "skill_similarity": skill_sim,
                    "seniority_match": seniority,
                    "availability": availability,
                    "compliance": compliance
                }
            })

        scored_resources.sort(key=lambda x: x["fit_score"], reverse=True)
        top_resources = scored_resources[:required_count]
        
        for resource_data in top_resources:
            resource_id = resource_data["resource"].get("_id") or resource_data["resource"].get("name")
            assigned_resources.add(resource_id)
        
        recommendations.append({
            "role": role,
            "required_skill": required_skill,
            "required_count": required_count,
            "found_count": len(top_resources),
            "recommended": top_resources,
        })

    return recommendations

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    """Main chat endpoint that processes natural language and returns recommendations"""
    try:
        data = request.json
        message = data.get('message', '')
        
        if not message:
            return jsonify({"error": "Message is required"}), 400
        
        # Parse the natural language message
        project = parse_chat_message(message)
        
        # Get recommendations
        recommendations = recommend_resources(project)
        
        # Format response for frontend
        response = {
            "message": f"I found recommendations for {project['name']}:",
            "project": project,
            "recommendations": recommendations,
            "summary": {
                "total_requested": sum(rec["required_count"] for rec in recommendations),
                "total_found": sum(rec["found_count"] for rec in recommendations),
                "valid_requests": sum(1 for rec in recommendations if "error" not in rec),
                "invalid_requests": sum(1 for rec in recommendations if "error" in rec)
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/resources', methods=['GET'])
def get_all_resources():
    """Get all available resources"""
    try:
        resources = get_resources_from_mongodb()
        
        # Convert ObjectId to string for JSON serialization
        for resource in resources:
            if '_id' in resource:
                resource['_id'] = str(resource['_id'])
        
        return jsonify(resources)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    try:
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        resource_count = resources_collection.count_documents({})
        print(f"📊 Found {resource_count} resources in database")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
    
    app.run(debug=True, port=5000)