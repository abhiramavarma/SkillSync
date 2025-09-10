from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
import google.generativeai as genai
import numpy as np
from pymongo import MongoClient
import os
from bson import ObjectId

app = Flask(__name__)
CORS(app)
genai.configure(api_key="AIzaSyAQcbNys8t3oYnM9dLH0T2bu2vJ6EUwopM")
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority")
client = MongoClient(MONGO_URI)
db = client["hackpro"]
resources_collection = db["resources"]
projects_collection = db["projects"]

def serialize_document(doc):
    """Convert MongoDB document to JSON serializable format"""
    if doc is None:
        return None
    
    # Convert ObjectId to string
    if '_id' in doc and isinstance(doc['_id'], ObjectId):
        doc['_id'] = str(doc['_id'])
    
    # Handle nested documents
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            doc[key] = str(value)
        elif isinstance(value, datetime):
            doc[key] = value.isoformat()
        elif isinstance(value, list):
            for i, item in enumerate(value):
                if isinstance(item, dict):
                    doc[key][i] = serialize_document(item)
                elif isinstance(item, ObjectId):
                    doc[key][i] = str(item)
        elif isinstance(value, dict):
            doc[key] = serialize_document(value)
    
    return doc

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
    if not resource_role or not required_seniority:
        return 0.5
        
    resource_role_lower = str(resource_role).lower()
    required_seniority_lower = str(required_seniority).lower()
    
    if required_seniority_lower in resource_role_lower:
        return 1.0
    
    seniority_levels = {
        "junior": 1, "mid": 2, "senior": 3, "lead": 4, "principal": 5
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
    current_commitments = resource.get("current_commitments", [])
    total_allocation = 0

    for commit in current_commitments:
        if isinstance(commit, dict):
            total_allocation += commit.get("allocation_percent", 0)
        else:
            # If it's a string, assume it's a project ID only, no allocation info
            total_allocation += 0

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
    if not role or not skill:
        return True
        
    role_skill_mapping = {
        "AI Engineer": ["Python", "Machine Learning", "Computer Vision", "TensorFlow", "PyTorch", "Deep Learning", "NLP", "Data Science", "Artificial Intelligence","Gen AI"],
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
    
    role_clean = str(role).strip().lower()
    skill_clean = str(skill).strip().lower()
    
    compatible_skills = []
    for role_key, skills in role_skill_mapping.items():
        if role_key.lower() in role_clean or any(word in role_clean for word in role_key.lower().split()):
            compatible_skills.extend([s.lower() for s in skills])
    
    if compatible_skills:
        return any(skill_clean in compatible_skill or compatible_skill in skill_clean for compatible_skill in compatible_skills)
    
    return True

def recommend_resources_with_threshold(project, threshold=0.6):
    """Recommend resources for a project with fit score threshold"""
    print(f"\n🔍 Starting recommendation process with threshold: {threshold}")
    print(f"📋 Project: {project.get('name', 'Unknown')}")
    
    recommendations = []
    
    # Fetch resources from MongoDB
    resources = list(resources_collection.find())
    print(f"📊 Found {len(resources)} total resources in database")
    
    if not resources:
        print("❌ No resources found in database")
        return recommendations
    
    # Generate project embedding
    staffing_skills = [need.get('skill', '') for need in project.get('staffing_needs', [])]
    project_text = f"{project.get('name', '')} {' '.join(staffing_skills)}"
    print(f"🔤 Project text for embedding: {project_text}")
    
    project_embedding = get_gemini_embedding(project_text)
    
    if not project_embedding:
        print("❌ Failed to generate project embedding")
        return recommendations
    
    print(f"✅ Generated project embedding of length: {len(project_embedding)}")
    
    for staff_idx, staff in enumerate(project.get("staffing_needs", [])):
        required_skill = staff.get("skill", "")
        required_seniority = staff.get("seniority", "")
        role = staff.get("role", "")
        required_count = staff.get("count", 1)
        
        print(f"\n🎯 Processing staffing need {staff_idx + 1}:")
        print(f"   Role: {role}")
        print(f"   Skill: {required_seniority}")
        print(f"   Seniority: {required_seniority}")
        print(f"   Count: {required_count}")
        
        # Validate role-skill compatibility
        if not validate_role_skill_compatibility(role, required_skill):
            print(f"❌ Role-skill combination invalid: {role} + {required_skill}")
            recommendations.append({
                "role": role,
                "required_skill": required_skill,
                "required_count": required_count,
                "found_count": 0,
                "error": f"Role '{role}' with skill '{required_skill}' is not compatible",
                "recommended": [],
            })
            continue
        
        print(f"✅ Role-skill combination valid")
        
        scored_resources = []
        project_id_str = str(project.get("_id", ""))
        
        for res_idx, resource in enumerate(resources):
            resource_name = resource.get("name", f"Resource_{res_idx}")
            
            # Skip if already allocated to this project
            current_commitments = resource.get("current_commitments", [])
            def get_commit_project_id(commit):
                if isinstance(commit, dict):
                    return str(commit.get("project_id", ""))
                return str(commit)

            if any(get_commit_project_id(commit) == project_id_str for commit in current_commitments):
                print(f"   ⏭️  {resource_name}: Already allocated to this project")
                continue

            
            # Check availability date
            resource_start = resource.get("availability_start_date", "2025-01-01")
            try:
                if "," in str(resource_start):
                    resource_date = datetime.strptime(str(resource_start), "%B %d, %Y")
                else:
                    resource_date = datetime.strptime(str(resource_start), "%Y-%m-%d")
                project_date = datetime.strptime(str(project["start_date"]), "%Y-%m-%d")
                if resource_date > project_date:
                    print(f"   ⏭️  {resource_name}: Not available yet ({resource_start} > {project['start_date']})")
                    continue
            except Exception as e:
                print(f"⚠️  {resource_name}: Date parsing error: {e}")
                continue
            
            # Check skill match
            resource_skills = []
            for skill_obj in resource.get("skills", []):
                if isinstance(skill_obj, dict):
                    skill_name = skill_obj.get("name", "")
                else:
                    skill_name = str(skill_obj)
                resource_skills.append(skill_name.lower())
            
            required_skill_lower = required_skill.lower()
            skill_match = any(required_skill_lower in skill or skill in required_skill_lower for skill in resource_skills)
            
            if not skill_match:
                print(f"   ⏭️  {resource_name}: Skill mismatch. Has: {resource_skills}, Need: {required_skill_lower}")
                continue
            
            print(f"✅ {resource_name}: Skill match found!")
            
            # Generate resource embedding
            resource_skills_names = [skill.get("name", "") if isinstance(skill, dict) else str(skill) for skill in resource.get("skills", [])]
            resource_text = f"{resource.get('name', '')} {resource.get('role', '')} skills: {resource_skills_names}"
            resource_embedding = get_gemini_embedding(resource_text)
            
            if not resource_embedding:
                print(f"❌ {resource_name}: Failed to generate embedding")
                continue
            
            # Calculate scores
            skill_sim = cosine_similarity(project_embedding, resource_embedding)
            seniority = seniority_score(resource.get("role", ""), required_seniority)
            availability = availability_score(resource)
            compliance = compliance_score(resource, project.get("constraints", {}))
            fit = total_fit_score(skill_sim, seniority, availability, compliance)
            
            print(f"   📊 {resource_name} Scores:")
            print(f"      Skill Similarity: {skill_sim:.3f}")
            print(f"      Seniority Match: {seniority:.3f}")
            print(f"      Availability: {availability:.3f}")
            print(f"      Compliance: {compliance:.3f}")
            print(f"      Total Fit Score: {fit:.3f}")
            
            # Only include if fit score meets threshold
            if fit >= threshold:
                print(f"✅ {resource_name}: Meets threshold ({fit:.3f} >= {threshold})")
                # Serialize the resource document
                serialized_resource = serialize_document(resource.copy())
                
                scored_resources.append({
                    "resource": serialized_resource,
                    "fit_score": float(fit),  # Ensure it's a standard float
                    "breakdown": {
                        "skill_similarity": float(skill_sim),
                        "seniority_match": float(seniority),
                        "availability": float(availability),
                        "compliance": float(compliance)
                    }
                })
            else:
                print(f"❌ {resource_name}: Below threshold ({fit:.3f} < {threshold})")
        
        # Sort by fit score
        scored_resources.sort(key=lambda x: x["fit_score"], reverse=True)
        top_resources = scored_resources[:required_count]
        
        print(f"\n📈 Summary for {role} ({required_skill}):")
        print(f"   Resources meeting threshold: {len(scored_resources)}")
        print(f"   Top resources selected: {len(top_resources)}")
        
        recommendations.append({
            "role": role,
            "required_skill": required_skill,
            "required_count": required_count,
            "found_count": len(top_resources),
            "recommended": top_resources,
        })
    
    print(f"\n🎉Recommendation process completed. Total recommendations: {len(recommendations)}")
    return recommendations

@app.route('/api/projects', methods=['POST'])
def create_project():
    try:
        project_data = request.json
        print(f"📝 Creating project: {project_data.get('name', 'Unknown')}")
        
        # Add metadata
        project_data['created_at'] = datetime.now()
        project_data['status'] = 'active'
        project_data['assigned_resources'] = []
        
        # Add no_longer_needed field to each staffing need
        for need in project_data.get('staffing_needs', []):
            need['no_longer_needed'] = False
        
        # Insert project into MongoDB
        result = projects_collection.insert_one(project_data)
        project_data['_id'] = result.inserted_id
        print(f"✅ Project created with ID: {result.inserted_id}")
        
        # Get resource recommendations
        recommendations = recommend_resources_with_threshold(project_data, threshold=0.4)
        
        return jsonify({
            'success': True,
            'message': 'Project created successfully',
            'project_id': str(result.inserted_id),
            'recommendations': recommendations
        }), 201
        
    except Exception as e:
        print(f"❌ Error creating project: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/allocate-resource', methods=['POST'])
@app.route('/api/allocate-resource', methods=['POST'])
def allocate_resource():
    try:
        data = request.json
        project_id = data['project_id']
        resource_id = data['resource_id']
        role = data['role']  # This is the required role from staffing needs
        skill = data['skill']  # This is the required skill from staffing needs
        
        print(f"🔄 Allocating resource {resource_id} to project {project_id}")
        print(f"📋 Required role: {role}, Required skill: {skill}")
        
        # Convert project_id to ObjectId for database operations
        try:
            project_object_id = ObjectId(project_id)
        except:
            raise Exception(f"Invalid project ID: {project_id}")
        
        # First, get the actual resource details
        try:
            resource_object_id = ObjectId(resource_id)
        except:
            # If resource_id is not a valid ObjectId, try to find by name
            resource = resources_collection.find_one({'name': resource_id})
            if resource:
                resource_object_id = resource['_id']
            else:
                raise Exception(f"Resource not found: {resource_id}")
        
        # Fetch the complete resource document
        resource = resources_collection.find_one({'_id': resource_object_id})
        if not resource:
            raise Exception(f"Resource not found with ID: {resource_id}")
        
        # Extract actual resource details
        actual_resource_name = resource.get('name', 'Unknown')
        actual_resource_role = resource.get('role', 'Unknown')
        
        # Get all skills from the resource with proper formatting
        actual_resource_skills = []
        for skill_obj in resource.get('skills', []):
            if isinstance(skill_obj, dict):
                skill_name = skill_obj.get('name', '')
                skill_level = skill_obj.get('level', 'N/A')
                years_experience = skill_obj.get('years_experience', 0)
                actual_resource_skills.append({
                    'name': skill_name,
                    'level': skill_level,
                    'years_experience': years_experience
                })
            else:
                actual_resource_skills.append({
                    'name': str(skill_obj),
                    'level': 'N/A',
                    'years_experience': 0
                })
        
        print(f"✅ Found resource: {actual_resource_name} ({actual_resource_role})")
        print(f"🛠️  Skills: {[s['name'] for s in actual_resource_skills]}")
        
        # Get the current project to work with staffing needs
        project = projects_collection.find_one({'_id': project_object_id})
        if not project:
            raise Exception(f"Project not found with ID: {project_id}")
        
        # Find and update the specific staffing need
        staffing_needs = project.get('staffing_needs', [])
        staffing_need_found = False
        updated_staffing_needs = []
        
        for need in staffing_needs:
            if need.get('role') == role and need.get('skill') == skill and not need.get('no_longer_needed', False):
                # Mark this specific need as no longer needed
                need['no_longer_needed'] = True
                need['fulfilled_by'] = {
                    'resource_id': str(resource_object_id),
                    'resource_name': actual_resource_name,
                    'allocated_at': datetime.now().isoformat()
                }
                staffing_need_found = True
                print(f"✅ Marked staffing need as fulfilled: {role} - {skill}")
            updated_staffing_needs.append(need)
        
        if not staffing_need_found:
            print(f"⚠️  Warning: No matching unfulfilled staffing need found for {role} - {skill}")
        
        # Create assignment record with comprehensive details
        assignment_record = {
            'resource_id': str(resource_object_id),
            'resource_name': actual_resource_name,
            'actual_role': actual_resource_role,
            'all_skills': actual_resource_skills,
            'assigned_for_role': role,  # The role they were assigned for
            'assigned_for_skill': skill,  # The skill they were assigned for
            'allocated_at': datetime.now(),
            'allocation_status': 'active',
            'allocation_percent': 100  # Assuming full allocation
        }
        
        # Update project with both staffing needs and assigned resources
        project_update_result = projects_collection.update_one(
            {'_id': project_object_id},
            {
                '$set': {
                    'staffing_needs': updated_staffing_needs,
                    'last_updated': datetime.now()
                },
                '$push': {
                    'assigned_resources': assignment_record
                }
            }
        )
        
        if project_update_result.modified_count == 0:
            print(f"⚠️  Warning: Project update may not have occurred")
        else:
            print(f"✅ Project updated successfully")
        
        # Update resource - add project commitment
        commitment_record = {
            'project_id': str(project_object_id),
            'project_name': project.get('name', 'Unknown Project'),
            'assigned_for_role': role,  # Role they were assigned for
            'actual_role': actual_resource_role,  # Their actual role
            'allocation_percent': 100,  # Assuming full allocation
            'start_date': datetime.now().strftime('%Y-%m-%d'),
            'status': 'active'
        }
        
        resource_update_result = resources_collection.update_one(
            {'_id': resource_object_id},
            {
                '$push': {
                    'current_commitments': commitment_record
                },
                '$set': {
                    'last_updated': datetime.now()
                }
            }
        )
        
        if resource_update_result.modified_count == 0:
            print(f"⚠️  Warning: Resource update may not have occurred")
        else:
            print(f"✅ Resource updated successfully")
        
        # Verify the updates by fetching the updated documents
        updated_project = projects_collection.find_one({'_id': project_object_id})
        updated_resource = resources_collection.find_one({'_id': resource_object_id})
        
        verification_info = {
            'project_assigned_resources_count': len(updated_project.get('assigned_resources', [])),
            'project_fulfilled_needs': sum(1 for need in updated_project.get('staffing_needs', []) if need.get('no_longer_needed', False)),
            'resource_commitments_count': len(updated_resource.get('current_commitments', []))
        }
        
        print(f"📊 Verification: {verification_info}")
        
        return jsonify({
            'success': True,
            'message': f'Resource {actual_resource_name} allocated successfully',
            'allocation_details': {
                'resource_id': str(resource_object_id),
                'resource_name': actual_resource_name,
                'actual_role': actual_resource_role,
                'assigned_for_role': role,
                'assigned_for_skill': skill,
                'all_skills': actual_resource_skills,
                'allocated_at': assignment_record['allocated_at'].isoformat()
            },
            'verification': verification_info
        }), 200
        
    except Exception as e:
        print(f"❌ Error allocating resource: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'details': 'Check server logs for full error trace'
        }), 500

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all projects with their assignments"""
    try:
        projects = list(projects_collection.find())
        
        # Serialize projects
        for project in projects:
            project = serialize_document(project)
        
        return jsonify({
            'success': True,
            'projects': projects
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<project_id>', methods=['GET'])
def get_project(project_id):
    """Get a specific project with detailed resource information"""
    try:
        project = projects_collection.find_one({'_id': ObjectId(project_id)})
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Serialize the project
        project = serialize_document(project)
        
        # Enhance assigned resources with current resource details
        enhanced_assignments = []
        for assignment in project.get('assigned_resources', []):
            try:
                resource = resources_collection.find_one({'_id': ObjectId(assignment['resource_id'])})
                if resource:
                    resource = serialize_document(resource)
                    enhanced_assignment = assignment.copy()
                    enhanced_assignment['current_resource_details'] = {
                        'name': resource.get('name'),
                        'role': resource.get('role'),
                        'skills': resource.get('skills', []),
                        'location': resource.get('location', ''),
                        'availability': resource.get('availability_start_date', ''),
                        'current_commitments': resource.get('current_commitments', [])
                    }
                    enhanced_assignments.append(enhanced_assignment)
                else:
                    enhanced_assignments.append(assignment)
            except Exception as e:
                print(f"Error enhancing assignment: {e}")
                enhanced_assignments.append(assignment)
        
        project['assigned_resources'] = enhanced_assignments
        
        return jsonify({
            'success': True,
            'project': project
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/projects/<project_id>/recommendations', methods=['GET'])
def get_recommendations(project_id):
    try:
        project = projects_collection.find_one({'_id': ObjectId(project_id)})
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        recommendations = recommend_resources_with_threshold(project, threshold=0.4)
        
        return jsonify({
            'success': True,
            'recommendations': recommendations
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/debug/resources', methods=['GET'])
def debug_resources():
    """Debug endpoint to check resources in database"""
    try:
        resources = list(resources_collection.find().limit(5))
        for resource in resources:
            resource = serialize_document(resource)
        
        return jsonify({
            'success': True,
            'count': resources_collection.count_documents({}),
            'sample_resources': resources
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/debug/project/<project_id>', methods=['GET'])
def debug_project(project_id):
    """Debug endpoint to check project assignments"""
    try:
        project = projects_collection.find_one({'_id': ObjectId(project_id)})
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Serialize the project
        project = serialize_document(project)
        
        # Get details about assigned resources
        assigned_details = []
        for assignment in project.get('assigned_resources', []):
            try:
                resource = resources_collection.find_one({'_id': ObjectId(assignment['resource_id'])})
                if resource:
                    resource = serialize_document(resource)
                    assigned_details.append({
                        'assignment': assignment,
                        'resource_details': {
                            'name': resource.get('name'),
                            'role': resource.get('role'),
                            'skills': [s.get('name') for s in resource.get('skills', [])],
                            'current_commitments': resource.get('current_commitments', [])
                        }
                    })
            except Exception as e:
                assigned_details.append({
                    'assignment': assignment,
                    'resource_details': f'Error fetching resource: {e}'
                })
        
        return jsonify({
            'success': True,
            'project': project,
            'assigned_resource_details': assigned_details
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Test database connection
    try:
        client.admin.command('ping')
        resource_count = resources_collection.count_documents({})
        print(f"✅ MongoDB connected successfully! Found {resource_count} resources.")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
    
    app.run(debug=True, port=5000)