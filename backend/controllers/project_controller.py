from models.projects import Project
from AI.models.resources import Resource
from utils.embeddings import get_gemini_embedding
from utils.scoring import cosine_similarity, seniority_score, availability_score, compliance_score, total_fit_score
from pymongo import MongoClient
import numpy as np

client = MongoClient("mongodb://localhost:27017")
db = client["talent_management"]

def recommend_resources(project):
    project_text = f"{project.name}: Staffing needs: {project.staffing_needs}"
    project_embedding = get_gemini_embedding(project_text)

    resources = list(db.resources.find({"availability_start_date": {"$lte": project.start_date}}))
    scored_resources = []

    for r in resources:
        resource_text = f"{r['name']} {r['role']} skills: {[s['name'] for s in r['skills']]}"
        resource_embedding = get_gemini_embedding(resource_text)
        skill_score = cosine_similarity(project_embedding, resource_embedding)
        seniority = seniority_score(r['role'], project.staffing_needs[0]['seniority'])
        availability = availability_score(r)
        compliance = compliance_score(r, project.constraints)

        fit = total_fit_score(skill_score, seniority, availability, compliance)
        scored_resources.append({"resource": r, "fit_score": fit})

    scored_resources.sort(key=lambda x: x['fit_score'], reverse=True)
    return scored_resources[:5]
