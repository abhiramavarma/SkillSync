from controllers.project_controller import recommend_resources

# Example project input
project = {
    "project_id": "P001",
    "name": "Project Alpha",
    "start_date": "2025-09-15",
    "staffing_needs": [
        {"role": "AI Engineer", "skill": "Computer Vision", "count": 2, "seniority": "Mid"},
        {"role": "Full-stack Developer", "skill": "React", "count": 1, "seniority": "Junior"}
    ],
    "constraints": {
        "priority": "High",
        "nda_required": True,
        "geo_restriction": "US Only"
    }
}

# Get recommendations
recommendations = recommend_resources(project)

# Print results
for rec in recommendations:
    print(f"Role: {rec['role']}, Skill: {rec['required_skill']}")
    for r in rec['recommended']:
        print(f"  - {r['resource']['name']} (Fit Score: {r['fit_score']:.2f})")
