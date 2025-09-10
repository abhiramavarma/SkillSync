import json
from datetime import datetime
import google.generativeai as genai
import numpy as np
from pymongo import MongoClient
import os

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
    
    # Exact match gets full score
    if required_seniority_lower in resource_role_lower:
        return 1.0
    
    # Seniority hierarchy matching
    seniority_levels = {
        "junior": 1,
        "mid": 2, 
        "senior": 3,
        "lead": 4,
        "principal": 5
    }
    
    # Extract seniority level from role
    resource_level = 0
    required_level = seniority_levels.get(required_seniority_lower, 2)
    
    for level, value in seniority_levels.items():
        if level in resource_role_lower:
            resource_level = value
            break
    
    # If resource level >= required level, good match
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
        score -= 0.3  # Reduced penalty - can be handled
        
    # More flexible geo restriction handling
    if constraints.get("geo_restriction") == "US Only":
        resource_location = resource.get("location", "").upper()
        if "US" not in resource_location and "USA" not in resource_location and "UNITED STATES" not in resource_location:
            score -= 0.2  # Reduced penalty for geo restriction
        
    return max(score, 0)

def total_fit_score(skill_sim, seniority, availability, compliance):
    """Calculate weighted total fit score"""
    return 0.4 * skill_sim + 0.2 * seniority + 0.2 * availability + 0.2 * compliance

def validate_role_skill_compatibility(role, skill):
    """
    Validate if a role and skill combination makes logical sense
    Returns True if compatible, False otherwise
    """
    # Define role-skill compatibility mapping
    role_skill_mapping = {
        # Technical Roles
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
        
        # Design Roles
        "UX Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Design", "Wireframing", "User Experience"],
        "UI Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "Design", "Prototyping", "User Interface", "Visual Design"],
        "Product Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Design", "Product Design"],
        "Graphic Designer": ["Adobe Photoshop", "Adobe Illustrator", "Design", "Figma", "Graphic Design", "Visual Design"],
        
        # Management Roles
        "Project Manager": ["Project Management", "Scrum", "Agile", "JIRA", "Communication", "Leadership", "Planning"],
        "Product Manager": ["Product Management", "Analytics", "Strategy", "User Research", "Market Research"],
        "Engineering Manager": ["Leadership", "Management", "Python", "Java", "Technical Leadership", "Team Management"],
        
        # Other Roles
        "QA Engineer": ["Testing", "Selenium", "Automation", "QA", "Python", "Java", "Test Automation", "Quality Assurance"],
        "Security Engineer": ["Cybersecurity", "Python", "Penetration Testing", "Security", "Network Security"],
        "Database Admin": ["SQL", "Database", "MySQL", "PostgreSQL", "MongoDB", "Database Administration"],
        "Research Scientist": ["Research", "Python", "Machine Learning", "Statistics", "Data Analysis", "Academic Research"],
    }
    
    # Normalize inputs
    role_clean = role.strip().lower()
    skill_clean = skill.strip().lower()
    
    # Find matching role (partial match)
    compatible_skills = []
    for role_key, skills in role_skill_mapping.items():
        if role_key.lower() in role_clean or any(word in role_clean for word in role_key.lower().split()):
            compatible_skills.extend([s.lower() for s in skills])
    
    # Check if skill is compatible
    if compatible_skills:
        return any(skill_clean in compatible_skill or compatible_skill in skill_clean 
                  for compatible_skill in compatible_skills)
    
    # If role not found in mapping, be permissive (allow it)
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
        
        print(f"📊 Found {len(resources)} resources in database")
        return resources
    except Exception as e:
        print(f"Error fetching resources from MongoDB: {e}")
        return []

def recommend_resources(project):
    """
    Think of you as a projects manager who assignes resources to projects.
    Recommend resources for a project based on requirements
    for one person assigned to only one role
    """
    recommendations = []
    assigned_resources = set()  # Track assigned resource IDs
    
    # Fetch resources from MongoDB
    RESOURCES = get_resources_from_mongodb()
    if not RESOURCES:
        print("No resources found in database")
        return recommendations
    
    # Generate project embedding
    project_text = f"{project['name']} {' '.join([need.get('skill', '') for need in project['staffing_needs']])}"
    project_embedding = get_gemini_embedding(project_text)
    
    if not project_embedding:
        print("Failed to generate project embedding")
        return recommendations

    # Sort staffing needs by priority/complexity (process hardest to fill first)
    staffing_needs = sorted(project["staffing_needs"], 
                          key=lambda x: len([r for r in RESOURCES if any(s.get('name', '').lower() == x['skill'].lower() 
                                           for s in r.get('skills', []))]))

    for staff in staffing_needs:
        required_skill = staff["skill"]
        required_seniority = staff["seniority"]
        role = staff["role"]
        required_count = staff.get("count", 1)
        
        print(f"\n🔍 Processing: {role} with {required_skill} skill")
        
        # 🚨 Validate role-skill compatibility FIRST
        if not validate_role_skill_compatibility(role, required_skill):
            print(f"❌ INCOMPATIBLE COMBINATION DETECTED:")
            print(f"   Role: {role}")
            print(f"   Skill: {required_skill}")
            print(f"   🔍 This combination doesn't make logical sense.")
            
            suggested_roles = get_suggested_roles_for_skill(required_skill)
            print(f"   💡 Consider these roles for '{required_skill}' skill: {', '.join(suggested_roles)}")
            
            recommendations.append({
                "role": role,
                "required_skill": required_skill,
                "required_count": required_count,
                "found_count": 0,
                "error": f"I can't find resources because '{role}' with '{required_skill}' skill doesn't make logical sense.",
                "suggested_roles": suggested_roles,
                "recommended": [],
            })
            continue

        scored_resources = []
        
        for resource in RESOURCES:
            # Skip if resource is already assigned
            resource_id = resource.get("_id") or resource.get("name")
            if resource_id in assigned_resources:
                print(f"  ⏭️ Skipping {resource.get('name', 'Unknown')} - already assigned to another role")
                continue
            
            # ✅ Availability date check - handle different date formats
            resource_start = resource.get("availability_start_date", "2025-01-01")
            
            try:
                if "," in resource_start:  # Handle "September 10, 2025" format
                    resource_date = datetime.strptime(resource_start, "%B %d, %Y")
                else:  # Handle "2025-09-15" format
                    resource_date = datetime.strptime(resource_start, "%Y-%m-%d")
                
                project_date = datetime.strptime(project["start_date"], "%Y-%m-%d")
                
                if resource_date > project_date:
                    continue
            except Exception as e:
                print(f"  ⚠️ Date parsing error for {resource.get('name', 'Unknown')}: {e}")
                continue
            
            # ✅ Skill match check - case insensitive
            resource_skills = [skill.get("name", "").lower() for skill in resource.get("skills", [])]
            required_skill_lower = required_skill.lower()
            
            if required_skill_lower not in resource_skills:
                continue

            # Build resource embedding
            resource_text = f"{resource.get('name', '')} {resource.get('role', '')} skills: {[s.get('name') for s in resource.get('skills', [])]}"
            resource_embedding = get_gemini_embedding(resource_text)
            
            if not resource_embedding:
                continue

            # Calculate scores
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

        # Sort by fit score and take top N available resources
        scored_resources.sort(key=lambda x: x["fit_score"], reverse=True)
        top_resources = scored_resources[:required_count]
        
        # Mark these resources as assigned
        for resource_data in top_resources:
            resource_id = resource_data["resource"].get("_id") or resource_data["resource"].get("name")
            assigned_resources.add(resource_id)
            print(f"  ✅ Assigned {resource_data['resource'].get('name', 'Unknown')} to {role}")
        
        recommendations.append({
            "role": role,
            "required_skill": required_skill,
            "required_count": required_count,
            "found_count": len(top_resources),
            "recommended": top_resources,
        })

    return recommendations

def print_recommendations(recommendations):
    """Pretty print the recommendations with role-skill validation"""
    print("\n" + "="*60)
    print("🎯 RESOURCE RECOMMENDATIONS (ONE PERSON - ONE ROLE)")
    print("="*60)
    
    assigned_people = set()
    
    for rec in recommendations:
        print(f"\n📋 Role: {rec['role']} (Skill: {rec['required_skill']})")
        print(f"   Requested: {rec['required_count']}")
        print("-" * 50)
        
        if "error" in rec:
            print(f"   ❌ {rec['error']}")
            if rec.get('suggested_roles'):
                print(f"   💡 Suggested roles: {', '.join(rec['suggested_roles'])}")
        elif not rec["recommended"]:
            print(f"   ⚠️ Found: 0 - No matching resources found (but role-skill combination is valid)")
        else:
            print(f"   ✅ Found: {rec['found_count']} matching resources:")
            
            for i, r in enumerate(rec["recommended"], 1):
                resource = r["resource"]
                breakdown = r["breakdown"]
                person_name = resource.get('name', 'N/A')
                
                # Track assigned people for verification
                assigned_people.add(person_name)
                
                print(f"      {i}. {person_name} | Overall Fit: {r['fit_score']:.2f}")
                print(f"         Role: {resource.get('role', 'N/A')}")
                print(f"         Location: {resource.get('location', 'N/A')}")
                print(f"         Skills: {[s.get('name') for s in resource.get('skills', [])]}")
                print(f"         📊 Scores - Skill: {breakdown['skill_similarity']:.2f}, "
                      f"Seniority: {breakdown['seniority_match']:.2f}, "
                      f"Availability: {breakdown['availability']:.2f}, "
                      f"Compliance: {breakdown['compliance']:.2f}")
                
                # Show cost info if available
                cost_info = resource.get('cost_info', {})
                if cost_info.get('hourly_rate'):
                    print(f"         💰 Rate: ${cost_info['hourly_rate']}/hr ({cost_info.get('currency', 'USD')})")
                
                print()
    
    print(f"\n👥 ASSIGNMENT VERIFICATION:")
    print(f"   Total unique people assigned: {len(assigned_people)}")
    if assigned_people:
        print(f"   Assigned people: {', '.join(sorted(assigned_people))}")

# 🔍 Example usage and testing
if __name__ == "__main__":
    # Test MongoDB connection
    try:
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        
        # Count resources in database
        resource_count = resources_collection.count_documents({})
        print(f"📊 Found {resource_count} resources in database")
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        exit(1)
    
    # Example project with both valid and invalid combinations
    project = {
  "_id": "68bc8c7461373903c382567c",
  "project_id": "P002456",
  "name": "vudutha divya",
  "client_type": "client",
  "start_date": "2025-09-10",
  "end_date": "2025-09-23",
  "milestones": [
    {
      "name": "",
      "due_date": ""
    }
  ],
  "staffing_needs": [
    {
      "role": "AI engineer",
      "skill": "Python",
      "count": 1,
      "seniority": "Senior",
      "no_longer_needed": False
    }
  ],
  "constraints": {
    "priority": "High",
    "budget_cap": 34567,
    "nda_required": True,
    "geo_restriction": "US only"
  },
  "created_at": "2025-09-07T01:03:08.697+00:00",
  "status": "active",
  "assigned_resources": []
}
    # Get recommendations
    print("🔄 Generating recommendations...")
    recommendations = recommend_resources(project)
    
    # Display results
    print_recommendations(recommendations)
    
    # Show summary
    if recommendations:
        total_found = sum(rec["found_count"] for rec in recommendations)
        total_requested = sum(rec["required_count"] for rec in recommendations)
        valid_requests = sum(1 for rec in recommendations if "error" not in rec)
        invalid_requests = len(recommendations) - valid_requests
        
        print(f"\n📈 Summary:")
        print(f"   Valid role-skill combinations: {valid_requests}")
        print(f"   Invalid role-skill combinations: {invalid_requests}")
        print(f"   Total resources found: {total_found}/{total_requested}")
        print(f"   ✅ One-person-one-role constraint: ENFORCED")
    
    print("\n✅ Recommendation process completed!")