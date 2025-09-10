import json
from utils.embeddings import get_gemini_embedding
from utils.scoring import cosine_similarity, seniority_score, availability_score, compliance_score, total_fit_score

# Load resources.json
# Load resources from MongoDB instead of a static JSON file
# with open("data/resources.json") as f:
#     RESOURCES = json.load(f)

from pymongo import MongoClient
MONGO_URI = "mongodb+srv://vudutha_divya:divya123@cluster0.llfvcmr.mongodb.net/hackpro?retryWrites=true&w=majority"
client = MongoClient(MONGO_URI)
db = client["hackpro"]
resources_collection = db["resources"]

def get_all_resources():
    return list(resources_collection.find({}))

def recommend_resources(project):
    recommendations = []

    # Create project embedding
    project_text = f"{project['name']} {project['staffing_needs']}"
    project_embedding = get_gemini_embedding(str(project_text))

    for staff in project['staffing_needs']:
        staff_role = staff['role']
        required_seniority = staff['seniority']
        required_skill = staff['skill']

        scored_resources = []
        all_resources = get_all_resources() # Fetch resources dynamically
        
        # Separate available and bench resources
        available_resources = []
        bench_resources = []

        for r in all_resources:
            # Convert ObjectId to string for consistency
            r["_id"] = str(r["_id"])

            # Check availability start date <= project start date
            if r.get('availability_start_date') and r['availability_start_date'] > project['start_date']:
                bench_resources.append(r) # Consider as bench if not immediately available
                continue

            # Check if resource has current commitments (simple check for busy)
            if r.get('current_commitments') and len(r['current_commitments']) > 0:
                # For now, if they have commitments, consider them busy.
                # A more complex logic would check allocation_percent.
                bench_resources.append(r)
                continue
            
            available_resources.append(r)

        # First, try to find resources from available pool
        for r in available_resources:
            # Skip if resource role does not match skill
            resource_skills = [s['name'] for s in r['skills']]
            if required_skill not in resource_skills:
                continue

            # Skip if resource role does not match skill
            resource_skills = [s['name'] for s in r['skills']]
            if required_skill not in resource_skills:
                continue

            resource_text = f"{r['name']} {r['role']} skills: {resource_skills}"
            resource_embedding = get_gemini_embedding(str(resource_text))
            skill_sim = cosine_similarity(project_embedding, resource_embedding)
            seniority = seniority_score(r['role'], required_seniority)
            availability = availability_score(r)
            compliance = compliance_score(r, project['constraints'])
            fit = total_fit_score(skill_sim, seniority, availability, compliance)

            scored_resources.append({"resource": r, "fit_score": fit, "type": "available"})
        
        # If not enough available resources, look into bench resources
        if len(scored_resources) < staff['count']:
            for r in bench_resources:
                resource_skills = [s['name'] for s in r['skills']]
                if required_skill not in resource_skills:
                    continue
                
                resource_text = f"{r['name']} {r['role']} skills: {resource_skills}"
                resource_embedding = get_gemini_embedding(str(resource_text))
                skill_sim = cosine_similarity(project_embedding, resource_embedding)
                seniority = seniority_score(r['role'], required_seniority)
                availability = availability_score(r) # This might need adjustment for bench
                compliance = compliance_score(r, project['constraints'])
                fit = total_fit_score(skill_sim, seniority, availability, compliance)
                
                scored_resources.append({"resource": r, "fit_score": fit, "type": "bench"})

        # If still not enough, suggest new hires
        if len(scored_resources) < staff['count']:
            needed_count = staff['count'] - len(scored_resources)
            for _ in range(needed_count):
                recommendations.append({
                    "role": staff_role,
                    "required_skill": required_skill,
                    "recommended": [{"resource": {"name": "New Hire", "role": staff_role, "skills": [{"name": required_skill, "proficiency": "unknown"}]}, "fit_score": 0, "type": "new_hire", "suggestion": "Consider hiring a new employee and training them."}]
                })
                continue # Skip to next staffing need if new hire suggested

        # Sort and pick top N for this role from combined resources
        scored_resources.sort(key=lambda x: x['fit_score'], reverse=True)
        
        # Filter out new hires if we have enough actual resources
        final_recommendations = [r for r in scored_resources if r['type'] != 'new_hire'][:staff['count']]
        
        # If after filtering, we still need more, add new hire suggestions
        if len(final_recommendations) < staff['count']:
            needed_count = staff['count'] - len(final_recommendations)
            for _ in range(needed_count):
                final_recommendations.append({"resource": {"name": "New Hire", "role": staff_role, "skills": [{"name": required_skill, "proficiency": "unknown"}]}, "fit_score": 0, "type": "new_hire", "suggestion": "Consider hiring a new employee and training them."})

        recommendations.append({
            "role": staff_role,
            "required_skill": required_skill,
            "recommended": final_recommendations
        })

    return recommendations
