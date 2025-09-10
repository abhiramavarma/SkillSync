import json
from datetime import datetime
import google.generativeai as genai
import numpy as np

# 🔑 Gemini setup
genai.configure(api_key="AIzaSyDh5Cre-kXUmZEh1p4c4Vx7-fhmah_AC8Y")

def get_gemini_embedding(text: str):
    response = genai.embed_content(
        model="models/embedding-001",  # This is the embedding model
        content=text
    )
    return response["embedding"]

def cosine_similarity(vec1, vec2):
    v1, v2 = np.array(vec1), np.array(vec2)
    return float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)))

def seniority_score(resource_role, required_seniority):
    return 1.0 if required_seniority.lower() in resource_role.lower() else 0.5

def availability_score(resource):
    return 1.0 if not resource["current_commitments"] else 0.5

def compliance_score(resource, constraints):
    score = 1.0
    if constraints.get("nda_required") and not resource["compliance"]["nda_signed"]:
        score -= 0.5
    if constraints.get("geo_restriction") == "US Only" and resource["location"] != "US":
        score -= 0.5
    return max(score, 0)

def total_fit_score(skill_sim, seniority, availability, compliance):
    return 0.4 * skill_sim + 0.2 * seniority + 0.2 * availability + 0.2 * compliance

def validate_role_skill_compatibility(role, skill):
    """
    Validate if a role and skill combination makes logical sense
    Returns True if compatible, False otherwise
    """
    # Define role-skill compatibility mapping
    role_skill_mapping = {
        # Technical Roles
        "AI Engineer": ["Python", "Machine Learning", "Computer Vision", "TensorFlow", "PyTorch", "Deep Learning", "NLP", "Data Science"],
        "ML Engineer": ["Python", "Machine Learning", "Computer Vision", "TensorFlow", "PyTorch", "Deep Learning", "Data Science"],
        "Data Scientist": ["Python", "R", "Machine Learning", "Statistics", "Data Analysis", "SQL", "Tableau"],
        "Backend Developer": ["Python", "Java", "Node.js", "C++", "Go", "Rust", "API", "Database", "SQL"],
        "Frontend Developer": ["React", "Angular", "Vue.js", "JavaScript", "TypeScript", "HTML", "CSS", "UI"],
        "Full-stack Developer": ["React", "Angular", "Vue.js", "JavaScript", "TypeScript", "Python", "Java", "Node.js", "API"],
        "Mobile Developer": ["React Native", "Flutter", "Swift", "Kotlin", "Java", "Mobile"],
        "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "Azure", "CI/CD", "Linux", "Python", "Bash"],
        "Cloud Engineer": ["AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "Python"],
        
        # Design Roles
        "UX Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Design"],
        "UI Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "Design", "Prototyping"],
        "Product Designer": ["UI/UX", "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Design"],
        "Graphic Designer": ["Adobe Photoshop", "Adobe Illustrator", "Design", "Figma"],
        
        # Management Roles
        "Project Manager": ["Project Management", "Scrum", "Agile", "JIRA", "Communication"],
        "Product Manager": ["Product Management", "Analytics", "Strategy", "User Research"],
        "Engineering Manager": ["Leadership", "Management", "Python", "Java", "Technical Leadership"],
        
        # Other Roles
        "QA Engineer": ["Testing", "Selenium", "Automation", "QA", "Python", "Java"],
        "Security Engineer": ["Cybersecurity", "Python", "Penetration Testing", "Security"],
        "Database Admin": ["SQL", "Database", "MySQL", "PostgreSQL", "MongoDB"],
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

# 📄 Load resources.json
with open("data/resources.json") as f:
    RESOURCES = json.load(f)

def recommend_resources(project):
    recommendations = []

    # Project embedding
    project_text = f"{project['name']} {project['staffing_needs']}"
    project_embedding = get_gemini_embedding(project_text)

    for staff in project["staffing_needs"]:
        required_skill = staff["skill"]
        required_seniority = staff["seniority"]
        role = staff["role"]
        
        # 🚨 Validate role-skill compatibility FIRST
        if not validate_role_skill_compatibility(role, required_skill):
            print(f"\n❌ INCOMPATIBLE COMBINATION DETECTED:")
            print(f"   Role: {role}")
            print(f"   Skill: {required_skill}")
            print(f"   🔍 This combination doesn't make logical sense.")
            print(f"   💡 Consider roles like 'AI Engineer' or 'ML Engineer' for '{required_skill}' skill")
            
            recommendations.append({
                "role": role,
                "required_skill": required_skill,
                "error": f"I can't find resources because '{role}' with '{required_skill}' skill doesn't make logical sense.",
                "suggested_roles": get_suggested_roles_for_skill(required_skill),
                "recommended": [],
            })
            continue

        scored_resources = []
        for r in RESOURCES:
            # ✅ Availability check
            if r["availability_start_date"] > project["start_date"]:
                continue

            # ✅ Skill check
            resource_skills = [s["name"] for s in r["skills"]]
            if required_skill not in resource_skills:
                continue

            # Build resource embedding
            resource_text = f"{r['name']} {r['role']} skills: {resource_skills}"
            resource_embedding = get_gemini_embedding(resource_text)

            # Calculate scores
            skill_sim = cosine_similarity(project_embedding, resource_embedding)
            seniority = seniority_score(r["role"], required_seniority)
            availability = availability_score(r)
            compliance = compliance_score(r, project["constraints"])
            fit = total_fit_score(skill_sim, seniority, availability, compliance)

            scored_resources.append({"resource": r, "fit_score": fit})

        # Pick top N
        scored_resources.sort(key=lambda x: x["fit_score"], reverse=True)
        recommendations.append({
            "role": role,
            "required_skill": required_skill,
            "recommended": scored_resources[: staff["count"]],
        })

    return recommendations

def get_suggested_roles_for_skill(skill):
    """Suggest appropriate roles for a given skill"""
    skill_role_mapping = {
        "Computer Vision": ["AI Engineer", "ML Engineer", "Computer Vision Engineer", "Data Scientist"],
        "Machine Learning": ["AI Engineer", "ML Engineer", "Data Scientist", "Research Scientist"],
        "React": ["Frontend Developer", "Full-stack Developer", "React Developer"],
        "Python": ["Backend Developer", "AI Engineer", "Data Scientist", "Full-stack Developer"],
        "UI/UX": ["UX Designer", "UI Designer", "Product Designer"],
        "Design": ["UX Designer", "UI Designer", "Graphic Designer", "Product Designer"],
    }
    
    skill_clean = skill.lower()
    for skill_key, roles in skill_role_mapping.items():
        if skill_key.lower() in skill_clean or skill_clean in skill_key.lower():
            return roles
    
    return ["Please specify a more appropriate role for this skill"]

# 🔍 Example usage
if __name__ == "__main__":
    project = {
        "project_id": "P001",
        "name": "Project Alpha",
        "start_date": "2025-09-15",
        "staffing_needs": [
            {"role": "UX Designer", "skill": "Computer Vision", "count": 2, "seniority": "Mid"},  # ❌ This will fail
            {"role": "AI Engineer", "skill": "Computer Vision", "count": 1, "seniority": "Senior"},  # ✅ This will work
            {"role": "Full-stack Developer", "skill": "React", "count": 1, "seniority": "Junior"},  # ✅ This will work
        ],
        "constraints": {
            "priority": "High",
            "nda_required": True,
            "geo_restriction": "US Only",
        },
    }

    recs = recommend_resources(project)

    print("="*60)
    print("🎯 RESOURCE RECOMMENDATION RESULTS")
    print("="*60)

    for rec in recs:
        print(f"\n📋 Role: {rec['role']} (Skill: {rec['required_skill']})")
        
        if "error" in rec:
            print(f"   ❌ {rec['error']}")
            if rec.get('suggested_roles'):
                print(f"   💡 Suggested roles: {', '.join(rec['suggested_roles'])}")
        elif rec["recommended"]:
            print(f"   ✅ Found {len(rec['recommended'])} matching resources:")
            for r in rec["recommended"]:
                print(f"      - {r['resource']['name']} | Fit Score: {r['fit_score']:.2f}")
        else:
            print(f"   ⚠️ No matching resources found (but role-skill combination is valid)")

    print("\n" + "="*60)