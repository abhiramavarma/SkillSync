import numpy as np

def cosine_similarity(vec_a, vec_b):
    a = np.array(vec_a)
    b = np.array(vec_b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def seniority_score(resource_seniority, required_seniority):
    levels = {"Junior": 1, "Mid": 2, "Senior": 3, "Lead": 4, "Expert": 5}
    return 1 - abs(levels.get(resource_seniority, 0) - levels.get(required_seniority, 0)) / 5

def availability_score(resource):
    # Assuming resource.current_commitments is a list of dictionaries
    # Each dictionary should have 'allocation_percent' and 'project_id'
    committed_hours = 0
    if resource.get('current_commitments'):
        for c in resource['current_commitments']:
            # Ensure 'allocation_percent' is a number and 'capacity_hours_per_week' exists
            if isinstance(c.get('allocation_percent'), (int, float)) and resource.get('capacity_hours_per_week'):
                committed_hours += (c['allocation_percent'] / 100) * resource['capacity_hours_per_week']
    
    free_hours = resource.get('capacity_hours_per_week', 40) - committed_hours # Default to 40 if not specified
    return min(1.0, free_hours / resource.get('capacity_hours_per_week', 40)) # Divide by total capacity

def compliance_score(resource, project_constraints):
    score = 1
    if project_constraints.get("nda_required") and not resource.get("compliance", {}).get("nda_signed"):
        score = 0
    if project_constraints.get("geo_restriction") == "US Only" and resource.get("compliance", {}).get("geo_restricted"):
        score = 0
    return score

def total_fit_score(skill_score, seniority, availability, compliance):
    return 0.5 * skill_score + 0.2 * seniority + 0.2 * availability + 0.1 * compliance
