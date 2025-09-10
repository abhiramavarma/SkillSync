import React, { useState } from "react";
import axios from "axios";
import "./ProjectForm.css";

const ProjectForm = () => {
  const [formData, setFormData] = useState({
    project_id: "",
    name: "",
    client_type: "",
    start_date: "",
    end_date: "",
    milestones: [{ name: "", due_date: "" }],
    staffing_needs: [{ role: "", skill: "", count: 0, seniority: "" }],
    constraints: {
      priority: "",
      budget_cap: 0,
      nda_required: false,
      geo_restriction: "",
    },
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    if (
      ["priority", "budget_cap", "nda_required", "geo_restriction"].includes(
        name
      )
    ) {
      setFormData({
        ...formData,
        constraints: {
          ...formData.constraints,
          [name]:
            type === "checkbox"
              ? checked
              : name === "budget_cap"
              ? Number(value)
              : value,
        },
      });
    } else {
      setFormData({ ...formData, [name]: value });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post("http://localhost:5000/api/projects", formData);
      alert("✅ Project submitted successfully!");
    } catch (err) {
      console.error(err);
      alert("❌ Error submitting project");
    }
  };

  return (
    <div className="form-container">
      <h2 className="form-title">📋 Create a New Project</h2>
      <form onSubmit={handleSubmit} className="project-form">
        {/* Project Details */}
        <h3 className="section-title">Project Details</h3>
        <div className="form-group">
          <label>Project ID</label>
          <input
            name="project_id"
            placeholder="Enter project ID"
            value={formData.project_id}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Project Name</label>
          <input
            name="name"
            placeholder="Enter project name"
            value={formData.name}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Client Type</label>
          <input
            name="client_type"
            placeholder="Enter client type"
            value={formData.client_type}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Start Date</label>
          <input
            type="date"
            name="start_date"
            value={formData.start_date}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>End Date</label>
          <input
            type="date"
            name="end_date"
            value={formData.end_date}
            onChange={handleChange}
          />
        </div>

        {/* Constraints Section */}
        <h3 className="section-title">Project Constraints</h3>
        <div className="form-group">
          <label>Priority</label>
          <input
            name="priority"
            placeholder="Enter priority (High/Medium/Low)"
            value={formData.constraints.priority}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Budget Cap</label>
          <input
            type="number"
            name="budget_cap"
            placeholder="Enter budget cap"
            value={formData.constraints.budget_cap}
            onChange={handleChange}
          />
        </div>

        <div className="form-group checkbox-group">
          <label>
            <input
              type="checkbox"
              name="nda_required"
              checked={formData.constraints.nda_required}
              onChange={handleChange}
            />
            NDA Required
          </label>
        </div>

        <div className="form-group full-width">
          <label>Geo Restriction</label>
          <input
            name="geo_restriction"
            placeholder="Enter geographic restrictions"
            value={formData.constraints.geo_restriction}
            onChange={handleChange}
          />
        </div>

        {/* Submit */}
        <button type="submit" className="submit-btn">
          🚀 Submit Project
        </button>
      </form>
    </div>
  );
};

export default ProjectForm;
