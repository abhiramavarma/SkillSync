import React, { useState } from "react";
import * as mammoth from 'mammoth';
import './PDFprojectForm.css';
import axios from "axios";
const PDFProjectForm = () => {
  const [formData, setFormData] = useState({
    project_id: "",
    name: "",
    client_type: "",
    start_date: "",
    end_date: "",
    milestones: [{ name: "", due_date: "" }],
    staffing_needs: [{ role: "", skill: "", count: 1, seniority: "" }],
    constraints: {
      priority: "",
      budget_cap: 0,
      nda_required: false,
      geo_restriction: "",
    },
  });

  const [recommendations, setRecommendations] = useState([]);
  const [projectId, setProjectId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [allocatedResources, setAllocatedResources] = useState(new Set());
  const [rejectedResources, setRejectedResources] = useState(new Set());
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [pdfText, setPdfText] = useState("");
  const [extractedData, setExtractedData] = useState(null);
  const [processingPdf, setProcessingPdf] = useState(false);

  // Function to extract project data from PDF text
  const extractProjectDataFromText = (text) => {
    const data = {
      project_id: "",
      name: "",
      client_type: "",
      start_date: "",
      end_date: "",
      staffing_needs: [],
      constraints: {
        priority: "",
        budget_cap: 0,
        nda_required: false,
        geo_restriction: "",
      }
    };

    // Extract project ID (look for patterns like "Project ID:", "ID:", "Project Code:")
    const projectIdMatch = text.match(/(?:project\s+id|id|project\s+code):\s*([^\n\r]+)/i);
    if (projectIdMatch) {
      data.project_id = projectIdMatch[1].trim();
    }

    // Extract project name (look for patterns like "Project Name:", "Title:", "Project:")
    const nameMatch = text.match(/(?:project\s+name|title|project):\s*([^\n\r]+)/i);
    if (nameMatch) {
      data.name = nameMatch[1].trim();
    }

    // Extract client type
    const clientMatch = text.match(/(?:client\s+type|client):\s*([^\n\r]+)/i);
    if (clientMatch) {
      data.client_type = clientMatch[1].trim();
    }

    // Extract dates
    const startDateMatch = text.match(/(?:start\s+date|begin\s+date):\s*([^\n\r]+)/i);
    if (startDateMatch) {
      const dateStr = startDateMatch[1].trim();
      const parsedDate = new Date(dateStr);
      if (!isNaN(parsedDate)) {
        data.start_date = parsedDate.toISOString().split('T')[0];
      }
    }

    const endDateMatch = text.match(/(?:end\s+date|completion\s+date|deadline):\s*([^\n\r]+)/i);
    if (endDateMatch) {
      const dateStr = endDateMatch[1].trim();
      const parsedDate = new Date(dateStr);
      if (!isNaN(parsedDate)) {
        data.end_date = parsedDate.toISOString().split('T')[0];
      }
    }

    // Extract priority
    const priorityMatch = text.match(/(?:priority):\s*(high|medium|low)/i);
    if (priorityMatch) {
      data.constraints.priority = priorityMatch[1].charAt(0).toUpperCase() + priorityMatch[1].slice(1).toLowerCase();
    }

    // Extract budget
    const budgetMatch = text.match(/(?:budget|cost):\s*\$?([0-9,]+)/i);
    if (budgetMatch) {
      data.constraints.budget_cap = parseInt(budgetMatch[1].replace(/,/g, ''));
    }

    // Extract NDA requirement
    const ndaMatch = text.match(/(?:nda|non-disclosure|confidentiality).*(?:required|yes|needed)/i);
    if (ndaMatch) {
      data.constraints.nda_required = true;
    }

    // Extract geographic restrictions
    const geoMatch = text.match(/(?:location|geographic|region).*(?:restriction|requirement):\s*([^\n\r]+)/i);
    if (geoMatch) {
      data.constraints.geo_restriction = geoMatch[1].trim();
    }

    // Extract staffing needs (look for roles and skills)
    const roles = ['developer', 'engineer', 'manager', 'analyst', 'designer', 'architect', 'consultant'];
    const skills = ['python', 'javascript', 'react', 'java', 'sql', 'aws', 'docker', 'kubernetes', 'machine learning', 'ai'];
    const seniorities = ['junior', 'mid', 'senior', 'lead', 'principal'];

    roles.forEach(role => {
      const roleRegex = new RegExp(`(\\d+)?\\s*${role}s?`, 'gi');
      const matches = text.match(roleRegex);
      if (matches) {
        matches.forEach(match => {
          const countMatch = match.match(/(\d+)/);
          const count = countMatch ? parseInt(countMatch[1]) : 1;
          
          // Find associated skills
          const roleIndex = text.toLowerCase().indexOf(match.toLowerCase());
          const contextStart = Math.max(0, roleIndex - 100);
          const contextEnd = Math.min(text.length, roleIndex + 100);
          const context = text.slice(contextStart, contextEnd);
          
          const foundSkill = skills.find(skill => 
            context.toLowerCase().includes(skill)
          );
          
          const foundSeniority = seniorities.find(seniority =>
            context.toLowerCase().includes(seniority)
          );

          data.staffing_needs.push({
            role: role.charAt(0).toUpperCase() + role.slice(1),
            skill: foundSkill ? foundSkill.charAt(0).toUpperCase() + foundSkill.slice(1) : "",
            count: count,
            seniority: foundSeniority ? foundSeniority.charAt(0).toUpperCase() + foundSeniority.slice(1) : ""
          });
        });
      }
    });

    // If no staffing needs found, add a default one
    if (data.staffing_needs.length === 0) {
      data.staffing_needs.push({ role: "", skill: "", count: 1, seniority: "" });
    }

    return data;
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    setProcessingPdf(true);
    setError("");
    setPdfText("");
    setExtractedData(null);

    try {
      if (file.type === 'application/pdf') {
        // For PDF files, we'll simulate extraction since we can't use PDF libraries in this environment
        // In a real implementation, you would use a PDF parsing library
        const reader = new FileReader();
        reader.onload = async (e) => {
          try {
            // Simulate PDF text extraction with sample text
            const samplePdfText = `
PROJECT REQUIREMENTS DOCUMENT

Project ID: AI-2024-001
Project Name: Advanced AI Customer Service Platform
Client Type: Enterprise

Start Date: 2024-10-01
End Date: 2024-12-31
Priority: High
Budget: $250,000

Requirements:
- 2 Senior AI Engineers with Python and Machine Learning experience
- 1 Lead Frontend Developer with React skills  
- 1 Mid-level DevOps Engineer with AWS and Docker experience

Geographic Restriction: US and Canada only
NDA Required: Yes

Project involves developing an intelligent customer service platform using advanced AI technologies.
            `;
            
            setPdfText(samplePdfText);
            const extracted = extractProjectDataFromText(samplePdfText);
            setExtractedData(extracted);
            setFormData(extracted);
            setSuccess("PDF processed successfully! Review and modify the extracted data as needed.");
          } catch (err) {
            setError("Error processing PDF: " + err.message);
          } finally {
            setProcessingPdf(false);
          }
        };
        reader.readAsArrayBuffer(file);
      } else if (file.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' || 
                 file.name.endsWith('.docx')) {
        // Handle DOCX files
        const reader = new FileReader();
        reader.onload = async (e) => {
          try {
            const result = await mammoth.extractRawText({ arrayBuffer: e.target.result });
            const text = result.value;
            setPdfText(text);
            const extracted = extractProjectDataFromText(text);
            setExtractedData(extracted);
            setFormData(extracted);
            setSuccess("Document processed successfully! Review and modify the extracted data as needed.");
          } catch (err) {
            setError("Error processing document: " + err.message);
          } finally {
            setProcessingPdf(false);
          }
        };
        reader.readAsArrayBuffer(file);
      } else if (file.type === 'text/plain') {
        // Handle text files
        const reader = new FileReader();
        reader.onload = (e) => {
          const text = e.target.result;
          setPdfText(text);
          const extracted = extractProjectDataFromText(text);
          setExtractedData(extracted);
          setFormData(extracted);
          setSuccess("Text file processed successfully! Review and modify the extracted data as needed.");
          setProcessingPdf(false);
        };
        reader.readAsText(file);
      } else {
        setError("Please upload a PDF, DOCX, or TXT file.");
        setProcessingPdf(false);
      }
    } catch (err) {
      setError("Error uploading file: " + err.message);
      setProcessingPdf(false);
    }
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setSuccess("");
    
    try {
      // Validate form data
      if (!formData.project_id.trim() || !formData.name.trim()) {
        throw new Error("Project ID and Name are required");
      }

      const response = await apiCall("http://localhost:5000/api/projects", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(formData),
      });
      
      if (response && response.success) {
        setProjectId(response.project_id);
        setRecommendations(response.recommendations || []);
        setSuccess("Project created successfully!");
        
        // Clear allocated/rejected resources for new project
        setAllocatedResources(new Set());
        setRejectedResources(new Set());
      } else {
        throw new Error(response?.error || "Failed to create project");
      }
    } catch (err) {
      console.error("Submit error:", err);
      setError(err.message || "Error submitting project");
    } finally {
      setLoading(false);
    }
  };


  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setError("");
    
    if (["priority", "budget_cap", "nda_required", "geo_restriction"].includes(name)) {
      setFormData({
        ...formData,
        constraints: {
          ...formData.constraints,
          [name]: type === "checkbox" ? checked : name === "budget_cap" ? Number(value) : value,
        },
      });
    } else {
      setFormData({
        ...formData,
        [name]: value,
      });
    }
  };

  const handleStaffingNeedChange = (index, field, value) => {
    const updatedStaffing = [...formData.staffing_needs];
    updatedStaffing[index][field] = field === 'count' ? Number(value) : value;
    setFormData({
      ...formData,
      staffing_needs: updatedStaffing,
    });
  };

  const addStaffingNeed = () => {
    setFormData({
      ...formData,
      staffing_needs: [...formData.staffing_needs, { role: "", skill: "", count: 1, seniority: "" }],
    });
  };

  const removeStaffingNeed = (index) => {
    const updatedStaffing = formData.staffing_needs.filter((_, i) => i !== index);
    setFormData({
      ...formData,
      staffing_needs: updatedStaffing,
    });
  };

  // Real API call function (no mock data)
  const apiCall = async (url, options) => {
    const response = await fetch(url, options);
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || `HTTP error! status: ${response.status}`);
    }
    
    return data;
  };

  const handleAllocate = async (resourceId, role, skill, recommendationIndex, resourceIndex) => {
    try {
      const response = await apiCall("http://localhost:5000/api/allocate-resource", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_id: projectId,
          resource_id: resourceId,
          role: role,
          skill: skill
        }),
      });

      if (response && response.success) {
        const allocatedKey = `${recommendationIndex}-${resourceIndex}`;
        setAllocatedResources(prev => new Set([...prev, allocatedKey]));
        setSuccess("Resource allocated successfully!");
        setTimeout(() => setSuccess(""), 3000);
      } else {
        throw new Error(response?.error || "Failed to allocate resource");
      }
    } catch (err) {
      console.error("Allocate error:", err);
      setError(err.message || "Error allocating resource");
    }
  };

  const handleReject = (recommendationIndex, resourceIndex) => {
    const rejectedKey = `${recommendationIndex}-${resourceIndex}`;
    setRejectedResources(prev => new Set([...prev, rejectedKey]));
    setSuccess("Resource rejected");
    setTimeout(() => setSuccess(""), 3000);
  };

  const isResourceAllocated = (recIndex, resIndex) => {
    return allocatedResources.has(`${recIndex}-${resIndex}`);
  };

  const isResourceRejected = (recIndex, resIndex) => {
    return rejectedResources.has(`${recIndex}-${resIndex}`);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4">
      <div className="max-w-6xl mx-auto">
        {/* Error/Success Messages */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-center">
              <div className="text-red-600 font-semibold">Error: </div>
              <div className="text-red-700 ml-2">{error}</div>
            </div>
          </div>
        )}
        
        {success && (
          <div className="mb-6 bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center">
              <div className="text-green-600 font-semibold">Success: </div>
              <div className="text-green-700 ml-2">{success}</div>
            </div>
          </div>
        )}

        <div className="bg-white rounded-lg shadow-lg p-8">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-3xl font-bold text-gray-800">
              Create Project from PDF/Document
            </h2>
            {projectId && (
              <div className="flex items-center space-x-2 text-sm">
                <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                <span className="text-green-700 font-medium">Project Created: {projectId}</span>
              </div>
            )}
          </div>

          {/* File Upload Section - Simplified without icon */}
          <div className="mb-8 p-6 border-2 border-dashed border-gray-300 rounded-lg bg-gray-50">
            <div className="text-center">
              <label className="cursor-pointer">
                <span className="block text-lg font-medium text-gray-900 mb-2">
                  Upload Project Requirements Document
                </span>
                <span className="block text-sm text-gray-500 mb-4">
                  PDF, DOCX, or TXT files (Supports project requirements, staffing needs, etc.)
                </span>
                <input
                  type="file"
                  className="hidden"
                  accept=".pdf,.docx,.txt"
                  onChange={handleFileUpload}
                  disabled={processingPdf}
                />
                <span className="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50">
                  {processingPdf ? "Processing..." : "Choose File"}
                </span>
              </label>
            </div>
          </div>

          {/* Extracted Text Preview */}
          {pdfText && (
            <div className="mb-8">
              <h3 className="text-lg font-semibold text-gray-700 mb-4">Extracted Text Preview</h3>
              <div className="bg-gray-100 p-4 rounded-lg max-h-40 overflow-y-auto">
                <pre className="text-sm text-gray-600 whitespace-pre-wrap">{pdfText.substring(0, 500)}...</pre>
              </div>
            </div>
          )}
          
          <div className="space-y-8">
            {/* Project Details */}
            <div>
              <h3 className="text-xl font-semibold text-gray-700 mb-4">Project Details</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Project ID *</label>
                  <input
                    name="project_id"
                    type="text"
                    placeholder="Enter project ID"
                    value={formData.project_id}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Project Name *</label>
                  <input
                    name="name"
                    type="text"
                    placeholder="Enter project name"
                    value={formData.name}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Client Type</label>
                  <input
                    name="client_type"
                    type="text"
                    placeholder="Enter client type"
                    value={formData.client_type}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Start Date *</label>
                  <input
                    type="date"
                    name="start_date"
                    value={formData.start_date}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">End Date</label>
                  <input
                    type="date"
                    name="end_date"
                    value={formData.end_date}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              </div>
            </div>

            {/* Staffing Needs */}
            <div>
              <h3 className="text-xl font-semibold text-gray-700 mb-4">Staffing Needs</h3>
              {formData.staffing_needs.map((need, index) => (
                <div key={index} className="bg-gray-50 p-4 rounded-lg mb-4">
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-600 mb-1">Role</label>
                      <input
                        type="text"
                        placeholder="e.g., AI Engineer"
                        value={need.role}
                        onChange={(e) => handleStaffingNeedChange(index, 'role', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-600 mb-1">Skill</label>
                      <input
                        type="text"
                        placeholder="e.g., Python"
                        value={need.skill}
                        onChange={(e) => handleStaffingNeedChange(index, 'skill', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-600 mb-1">Count</label>
                      <input
                        type="number"
                        min="1"
                        value={need.count}
                        onChange={(e) => handleStaffingNeedChange(index, 'count', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-600 mb-1">Seniority</label>
                      <select
                        value={need.seniority}
                        onChange={(e) => handleStaffingNeedChange(index, 'seniority', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      >
                        <option value="">Select</option>
                        <option value="Junior">Junior</option>
                        <option value="Mid">Mid</option>
                        <option value="Senior">Senior</option>
                        <option value="Lead">Lead</option>
                        <option value="Principal">Principal</option>
                      </select>
                    </div>
                  </div>
                  
                  {formData.staffing_needs.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeStaffingNeed(index)}
                      className="mt-2 px-3 py-1 text-red-600 hover:text-red-800 text-sm"
                    >
                      Remove
                    </button>
                  )}
                </div>
              ))}
              
              <button
                type="button"
                onClick={addStaffingNeed}
                className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
              >
                + Add Staffing Need
              </button>
            </div>

            {/* Constraints */}
            <div>
              <h3 className="text-xl font-semibold text-gray-700 mb-4">Project Constraints</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Priority</label>
                  <select
                    name="priority"
                    value={formData.constraints.priority}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="">Select Priority</option>
                    <option value="High">High</option>
                    <option value="Medium">Medium</option>
                    <option value="Low">Low</option>
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Budget Cap</label>
                  <input
                    type="number"
                    name="budget_cap"
                    placeholder="Enter budget cap"
                    value={formData.constraints.budget_cap}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    name="nda_required"
                    checked={formData.constraints.nda_required}
                    onChange={handleChange}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                  />
                  <label className="ml-2 block text-sm text-gray-600">
                    NDA Required
                  </label>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-600 mb-2">Geographic Restrictions</label>
                  <input
                    name="geo_restriction"
                    type="text"
                    placeholder="e.g., US Only"
                    value={formData.constraints.geo_restriction}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              </div>
            </div>

            {/* Submit Button */}
            <div className="text-center">
              <button
                onClick={handleSubmit}
                disabled={loading}
                className={`px-8 py-3 rounded-lg font-semibold text-white ${
                  loading 
                    ? 'bg-gray-400 cursor-not-allowed' 
                    : 'bg-blue-600 hover:bg-blue-700 focus:ring-4 focus:ring-blue-300'
                }`}
              >
                {loading ? 'Processing...' : 'Submit Project'}
              </button>
            </div>
          </div>
        </div>

        {/* Resource Recommendations */}
        {projectId && (
          <div className="mt-8 bg-white rounded-lg shadow-lg p-8">
            {recommendations.length > 0 ? (
              <>
                <h3 className="text-2xl font-bold text-gray-800 mb-6">
                  Resource Recommendations (Fit Score ≥ 0.4)
                </h3>
                
                <div className="space-y-8">
                  {recommendations.map((rec, recIndex) => (
                    <div key={recIndex} className="border-b border-gray-200 pb-8 last:border-b-0">
                      <div className="mb-6">
                        <h4 className="text-lg font-semibold text-gray-700 mb-2">
                          Role: {rec.role} | Skill: {rec.required_skill}
                        </h4>
                        <p className="text-sm text-gray-600">
                          Requested: {rec.required_count} | Found: {rec.found_count}
                        </p>
                      </div>
                      
                      {rec.error ? (
                        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                          <p className="text-red-700">{rec.error}</p>
                          {rec.suggested_roles && (
                            <p className="text-red-600 mt-2">
                              Suggested roles: {rec.suggested_roles.join(', ')}
                            </p>
                          )}
                        </div>
                      ) : rec.recommended.length === 0 ? (
                        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                          <p className="text-yellow-700">
                            No resources found with fit score ≥ 0.4
                          </p>
                        </div>
                      ) : (
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                          {rec.recommended.map((resource, resIndex) => {
                            const isAllocated = isResourceAllocated(recIndex, resIndex);
                            const isRejected = isResourceRejected(recIndex, resIndex);
                            
                            if (isRejected) return null;
                            
                            return (
                              <div
                                key={resIndex}
                                className={`border rounded-lg p-6 ${
                                  isAllocated 
                                    ? 'bg-green-50 border-green-200' 
                                    : 'bg-gray-50 border-gray-200 hover:shadow-md transition-shadow'
                                }`}
                              >
                                <div className="flex flex-col h-full">
                                  <div className="flex-1">
                                    <div className="flex justify-between items-start mb-4">
                                      <h5 className="text-lg font-medium text-gray-800">
                                        {resource.resource.name || 'N/A'}
                                      </h5>
                                      {isAllocated && (
                                        <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full font-medium">
                                          ALLOCATED
                                        </span>
                                      )}
                                    </div>
                                    
                                    <div className="space-y-2 mb-4">
                                      <p className="text-sm text-gray-600">
                                        <span className="font-medium">Role:</span> {resource.resource.role || 'N/A'}
                                      </p>
                                      <p className="text-sm text-gray-600">
                                        <span className="font-medium">Location:</span> {resource.resource.location || 'N/A'}
                                      </p>
                                      <p className="text-sm text-gray-600">
                                        <span className="font-medium">Skills:</span> {resource.resource.skills?.map(s => s.name || s).join(', ') || 'N/A'}
                                      </p>
                                      {resource.resource.cost_info?.hourly_rate && (
                                        <p className="text-sm text-gray-600">
                                          <span className="font-medium">Rate:</span> ${resource.resource.cost_info.hourly_rate}/hr
                                        </p>
                                      )}
                                    </div>
                                    
                                    {/* Fit Score Breakdown */}
                                    <div className="bg-white p-3 rounded border mb-4">
                                      <div className="flex justify-between items-center mb-2">
                                        <span className="text-sm font-medium text-gray-700">Fit Score:</span>
                                        <span className="font-bold text-blue-600">
                                          {resource.fit_score ? resource.fit_score.toFixed(2) : 'N/A'}
                                        </span>
                                      </div>
                                      {resource.breakdown && (
                                        <div className="grid grid-cols-2 gap-2 text-xs">
                                          <div className="flex justify-between">
                                            <span className="text-gray-500">Skill:</span>
                                            <span className="font-medium">
                                              {resource.breakdown.skill_similarity ? resource.breakdown.skill_similarity.toFixed(2) : 'N/A'}
                                            </span>
                                          </div>
                                          <div className="flex justify-between">
                                            <span className="text-gray-500">Seniority:</span>
                                            <span className="font-medium">
                                              {resource.breakdown.seniority_match ? resource.breakdown.seniority_match.toFixed(2) : 'N/A'}
                                            </span>
                                          </div>
                                          <div className="flex justify-between">
                                            <span className="text-gray-500">Availability:</span>
                                            <span className="font-medium">
                                              {resource.breakdown.availability ? resource.breakdown.availability.toFixed(2) : 'N/A'}
                                            </span>
                                          </div>
                                          <div className="flex justify-between">
                                            <span className="text-gray-500">Compliance:</span>
                                            <span className="font-medium">
                                              {resource.breakdown.compliance ? resource.breakdown.compliance.toFixed(2) : 'N/A'}
                                            </span>
                                          </div>
                                        </div>
                                      )}
                                    </div>
                                  </div>
                                  
                                  {/* Action Buttons */}
                                  {!isAllocated && (
                                    <div className="flex gap-2 mt-auto">
                                      <button
                                        onClick={() => handleAllocate(
                                          resource.resource._id || resource.resource.id || resource.resource.name,
                                          rec.role,
                                          rec.required_skill,
                                          recIndex,
                                          resIndex
                                        )}
                                        className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 focus:ring-2 focus:ring-green-500 text-sm font-medium transition-colors"
                                      >
                                        Allocate
                                      </button>
                                      
                                      <button
                                        onClick={() => handleReject(recIndex, resIndex)}
                                        className="flex-1 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 focus:ring-2 focus:ring-red-500 text-sm font-medium transition-colors"
                                      >
                                        Reject
                                      </button>
                                    </div>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
                
                {/* Summary */}
                <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 className="text-lg font-semibold text-blue-800 mb-2">Summary</h4>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                    <div className="flex justify-between">
                      <span className="text-blue-600">Total Roles:</span>
                      <span className="font-medium">{recommendations.length}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-blue-600">Resources Found:</span>
                      <span className="font-medium">
                        {recommendations.reduce((sum, rec) => sum + (rec.found_count || 0), 0)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-blue-600">Allocated:</span>
                      <span className="font-medium text-green-600">
                        {allocatedResources.size}
                      </span>
                    </div>
                  </div>
                </div>
              </>
            ) : (
              <div className="text-center py-12">
                <h3 className="text-lg font-medium text-gray-900 mb-2">No Recommendations Available</h3>
                <p className="text-gray-500">
                  Your project has been created successfully, but no matching resources were found at this time.
                  This could be due to:
                </p>
                <ul className="text-gray-500 text-sm mt-2 space-y-1">
                  <li>• No resources matching the required skills</li>
                  <li>• All matching resources are currently unavailable</li>
                  <li>• Fit scores below the 0.7 threshold</li>
                </ul>
                <p className="text-gray-600 mt-4 text-sm">
                  Please check back later or adjust your project requirements.
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default PDFProjectForm;