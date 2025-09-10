// import React, { useState } from "react";
// import axios from "axios";

// const ProjectForm = () => {
//   const [formData, setFormData] = useState({
//     project_id: "",
//     name: "",
//     client_type: "",
//     start_date: "",
//     end_date: "",
//     milestones: [{ name: "", due_date: "" }],
//     staffing_needs: [{ role: "", skill: "", count: 1, seniority: "" }],
//     constraints: {
//       priority: "",
//       budget_cap: 0,
//       nda_required: false,
//       geo_restriction: "",
//     },
//   });

//   const [recommendations, setRecommendations] = useState([]);
//   const [projectId, setProjectId] = useState(null);
//   const [loading, setLoading] = useState(false);
//   const [allocatedResources, setAllocatedResources] = useState(new Set());

//   const handleChange = (e) => {
//     const { name, value, type, checked } = e.target;
//     if (
//       ["priority", "budget_cap", "nda_required", "geo_restriction"].includes(name)
//     ) {
//       setFormData({
//         ...formData,
//         constraints: {
//           ...formData.constraints,
//           [name]: type === "checkbox" ? checked : name === "budget_cap" ? Number(value) : value,
//         },
//       });
//     } else {
//       setFormData({
//         ...formData,
//         [name]: value,
//       });
//     }
//   };

//   const handleStaffingNeedChange = (index, field, value) => {
//     const updatedStaffing = [...formData.staffing_needs];
//     updatedStaffing[index][field] = field === 'count' ? Number(value) : value;
//     setFormData({
//       ...formData,
//       staffing_needs: updatedStaffing,
//     });
//   };

//   const addStaffingNeed = () => {
//     setFormData({
//       ...formData,
//       staffing_needs: [...formData.staffing_needs, { role: "", skill: "", count: 1, seniority: "" }],
//     });
//   };

//   const removeStaffingNeed = (index) => {
//     const updatedStaffing = formData.staffing_needs.filter((_, i) => i !== index);
//     setFormData({
//       ...formData,
//       staffing_needs: updatedStaffing,
//     });
//   };

//   const handleSubmit = async (e) => {
//     e.preventDefault();
//     setLoading(true);
    
//     try {
//       const response = await axios.post("http://localhost:5000/api/projects", formData);
      
//       if (response.data.success) {
//         setProjectId(response.data.project_id);
//         setRecommendations(response.data.recommendations);
//         alert("✅ Project submitted successfully!");
//       } else {
//         alert("❌ Error submitting project");
//       }
//     } catch (err) {
//       console.error(err);
//       alert("❌ Error submitting project");
//     } finally {
//       setLoading(false);
//     }
//   };

//   const handleAllocate = async (resourceId, role, skill, recommendationIndex, resourceIndex) => {
//     try {
//       const response = await axios.post("http://localhost:5000/api/allocate-resource", {
//         project_id: projectId,
//         resource_id: resourceId,
//         role: role,
//         skill: skill
//       });

//       if (response.data.success) {
//         // Mark this resource as allocated
//         const allocatedKey = `${recommendationIndex}-${resourceIndex}`;
//         setAllocatedResources(prev => new Set([...prev, allocatedKey]));
        
//         alert("✅ Resource allocated successfully!");
//       } else {
//         alert("❌ Error allocating resource");
//       }
//     } catch (err) {
//       console.error(err);
//       alert("❌ Error allocating resource");
//     }
//   };

//   const handleReject = (recommendationIndex, resourceIndex) => {
//     // Just remove from recommendations visually
//     const allocatedKey = `${recommendationIndex}-${resourceIndex}`;
//     setAllocatedResources(prev => new Set([...prev, `rejected-${allocatedKey}`]));
//   };

//   return (
//     <div className="min-h-screen bg-gray-50 py-8 px-4">
//       <div className="max-w-4xl mx-auto">
//         <div className="bg-white rounded-lg shadow-lg p-8">
//           <h2 className="text-3xl font-bold text-gray-800 mb-8 text-center">
//             📋 Create a New Project
//           </h2>
          
//           <form onSubmit={handleSubmit} className="space-y-8">
//             {/* Project Details */}
//             <div>
//               <h3 className="text-xl font-semibold text-gray-700 mb-4">Project Details</h3>
//               <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Project ID</label>
//                   <input
//                     name="project_id"
//                     type="text"
//                     placeholder="Enter project ID"
//                     value={formData.project_id}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                     required
//                   />
//                 </div>
                
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Project Name</label>
//                   <input
//                     name="name"
//                     type="text"
//                     placeholder="Enter project name"
//                     value={formData.name}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                     required
//                   />
//                 </div>
                
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Client Type</label>
//                   <input
//                     name="client_type"
//                     type="text"
//                     placeholder="Enter client type"
//                     value={formData.client_type}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                   />
//                 </div>
                
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Start Date</label>
//                   <input
//                     type="date"
//                     name="start_date"
//                     value={formData.start_date}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                     required
//                   />
//                 </div>
                
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">End Date</label>
//                   <input
//                     type="date"
//                     name="end_date"
//                     value={formData.end_date}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                   />
//                 </div>
//               </div>
//             </div>

//             {/* Staffing Needs */}
//             <div>
//               <h3 className="text-xl font-semibold text-gray-700 mb-4">Staffing Needs</h3>
//               {formData.staffing_needs.map((need, index) => (
//                 <div key={index} className="bg-gray-50 p-4 rounded-lg mb-4">
//                   <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
//                     <div>
//                       <label className="block text-sm font-medium text-gray-600 mb-1">Role</label>
//                       <input
//                         type="text"
//                         placeholder="e.g., AI Engineer"
//                         value={need.role}
//                         onChange={(e) => handleStaffingNeedChange(index, 'role', e.target.value)}
//                         className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                       />
//                     </div>
                    
//                     <div>
//                       <label className="block text-sm font-medium text-gray-600 mb-1">Skill</label>
//                       <input
//                         type="text"
//                         placeholder="e.g., Python"
//                         value={need.skill}
//                         onChange={(e) => handleStaffingNeedChange(index, 'skill', e.target.value)}
//                         className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                       />
//                     </div>
                    
//                     <div>
//                       <label className="block text-sm font-medium text-gray-600 mb-1">Count</label>
//                       <input
//                         type="number"
//                         min="1"
//                         value={need.count}
//                         onChange={(e) => handleStaffingNeedChange(index, 'count', e.target.value)}
//                         className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                       />
//                     </div>
                    
//                     <div>
//                       <label className="block text-sm font-medium text-gray-600 mb-1">Seniority</label>
//                       <select
//                         value={need.seniority}
//                         onChange={(e) => handleStaffingNeedChange(index, 'seniority', e.target.value)}
//                         className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                       >
//                         <option value="">Select</option>
//                         <option value="Junior">Junior</option>
//                         <option value="Mid">Mid</option>
//                         <option value="Senior">Senior</option>
//                         <option value="Lead">Lead</option>
//                         <option value="Principal">Principal</option>
//                       </select>
//                     </div>
//                   </div>
                  
//                   {formData.staffing_needs.length > 1 && (
//                     <button
//                       type="button"
//                       onClick={() => removeStaffingNeed(index)}
//                       className="mt-2 px-3 py-1 text-red-600 hover:text-red-800 text-sm"
//                     >
//                       Remove
//                     </button>
//                   )}
//                 </div>
//               ))}
              
//               <button
//                 type="button"
//                 onClick={addStaffingNeed}
//                 className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
//               >
//                 + Add Staffing Need
//               </button>
//             </div>

//             {/* Constraints */}
//             <div>
//               <h3 className="text-xl font-semibold text-gray-700 mb-4">Project Constraints</h3>
//               <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Priority</label>
//                   <select
//                     name="priority"
//                     value={formData.constraints.priority}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                   >
//                     <option value="">Select Priority</option>
//                     <option value="High">High</option>
//                     <option value="Medium">Medium</option>
//                     <option value="Low">Low</option>
//                   </select>
//                 </div>
                
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Budget Cap</label>
//                   <input
//                     type="number"
//                     name="budget_cap"
//                     placeholder="Enter budget cap"
//                     value={formData.constraints.budget_cap}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                   />
//                 </div>
                
//                 <div className="flex items-center">
//                   <input
//                     type="checkbox"
//                     name="nda_required"
//                     checked={formData.constraints.nda_required}
//                     onChange={handleChange}
//                     className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
//                   />
//                   <label className="ml-2 block text-sm text-gray-600">
//                     NDA Required
//                   </label>
//                 </div>
                
//                 <div>
//                   <label className="block text-sm font-medium text-gray-600 mb-2">Geographic Restrictions</label>
//                   <input
//                     name="geo_restriction"
//                     type="text"
//                     placeholder="e.g., US Only"
//                     value={formData.constraints.geo_restriction}
//                     onChange={handleChange}
//                     className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//                   />
//                 </div>
//               </div>
//             </div>

//             {/* Submit Button */}
//             <div className="text-center">
//               <button
//                 type="submit"
//                 disabled={loading}
//                 className={`px-8 py-3 rounded-lg font-semibold text-white ${
//                   loading 
//                     ? 'bg-gray-400 cursor-not-allowed' 
//                     : 'bg-blue-600 hover:bg-blue-700 focus:ring-4 focus:ring-blue-300'
//                 }`}
//               >
//                 {loading ? '⏳ Processing...' : '🚀 Submit Project'}
//               </button>
//             </div>
//           </form>
//         </div>

//         {/* Resource Recommendations */}
//         {recommendations.length > 0 && (
//           <div className="mt-8 bg-white rounded-lg shadow-lg p-8">
//             <h3 className="text-2xl font-bold text-gray-800 mb-6">
//               🎯 Resource Recommendations (Fit Score ≥ 0.7)
//             </h3>
            
//             {recommendations.map((rec, recIndex) => (
//               <div key={recIndex} className="mb-8 border-b border-gray-200 pb-6">
//                 <div className="mb-4">
//                   <h4 className="text-lg font-semibold text-gray-700">
//                     📋 Role: {rec.role} | Skill: {rec.required_skill}
//                   </h4>
//                   <p className="text-sm text-gray-600">
//                     Requested: {rec.required_count} | Found: {rec.found_count}
//                   </p>
//                 </div>
                
//                 {rec.error ? (
//                   <div className="bg-red-50 border border-red-200 rounded-lg p-4">
//                     <p className="text-red-700">❌ {rec.error}</p>
//                     {rec.suggested_roles && (
//                       <p className="text-red-600 mt-2">
//                         💡 Suggested roles: {rec.suggested_roles.join(', ')}
//                       </p>
//                     )}
//                   </div>
//                 ) : rec.recommended.length === 0 ? (
//                   <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
//                     <p className="text-yellow-700">
//                       ⚠️ No resources found with fit score ≥ 0.7
//                     </p>
//                   </div>
//                 ) : (
//                   <div className="space-y-4">
//                     {rec.recommended.map((resource, resIndex) => {
//                       const allocatedKey = `${recIndex}-${resIndex}`;
//                       const isAllocated = allocatedResources.has(allocatedKey);
//                       const isRejected = allocatedResources.has(`rejected-${allocatedKey}`);
                      
//                       if (isRejected) return null;
                      
//                       return (
//                         <div
//                           key={resIndex}
//                           className={`border rounded-lg p-6 ${
//                             isAllocated 
//                               ? 'bg-green-50 border-green-200' 
//                               : 'bg-gray-50 border-gray-200 hover:border-blue-300'
//                           }`}
//                         >
//                           <div className="flex justify-between items-start">
//                             <div className="flex-1">
//                               <h5 className="text-lg font-medium text-gray-800 mb-2">
//                                 👤 {resource.resource.name || 'N/A'}
//                                 {isAllocated && (
//                                   <span className="ml-2 px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
//                                     ✅ ALLOCATED
//                                   </span>
//                                 )}
//                               </h5>
                              
//                               <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
//                                 <div>
//                                   <p className="text-sm text-gray-600">
//                                     <strong>Role:</strong> {resource.resource.role || 'N/A'}
//                                   </p>
//                                   <p className="text-sm text-gray-600">
//                                     <strong>Location:</strong> {resource.resource.location || 'N/A'}
//                                   </p>
//                                 </div>
                                
//                                 <div>
//                                   <p className="text-sm text-gray-600">
//                                     <strong>Skills:</strong>{' '}
//                                     {resource.resource.skills?.map(s => s.name).join(', ') || 'N/A'}
//                                   </p>
//                                   {resource.resource.cost_info?.hourly_rate && (
//                                     <p className="text-sm text-gray-600">
//                                       <strong>Rate:</strong> ${resource.resource.cost_info.hourly_rate}/hr
//                                     </p>
//                                   )}
//                                 </div>
//                               </div>
                              
//                               {/* Fit Score Breakdown */}
//                               <div className="bg-white p-3 rounded border mb-4">
//                                 <p className="text-sm font-medium text-gray-700 mb-2">
//                                   📊 Fit Score: <span className="font-bold text-blue-600">
//                                     {resource.fit_score.toFixed(2)}
//                                   </span>
//                                 </p>
//                                 <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs">
//                                   <div>
//                                     <span className="text-gray-500">Skill:</span>
//                                     <span className="ml-1 font-medium">
//                                       {resource.breakdown.skill_similarity.toFixed(2)}
//                                     </span>
//                                   </div>
//                                   <div>
//                                     <span className="text-gray-500">Seniority:</span>
//                                     <span className="ml-1 font-medium">
//                                       {resource.breakdown.seniority_match.toFixed(2)}
//                                     </span>
//                                   </div>
//                                   <div>
//                                     <span className="text-gray-500">Availability:</span>
//                                     <span className="ml-1 font-medium">
//                                       {resource.breakdown.availability.toFixed(2)}
//                                     </span>
//                                   </div>
//                                   <div>
//                                     <span className="text-gray-500">Compliance:</span>
//                                     <span className="ml-1 font-medium">
//                                       {resource.breakdown.compliance.toFixed(2)}
//                                     </span>
//                                   </div>
//                                 </div>
//                               </div>
//                             </div>
                            
//                             {/* Action Buttons */}
//                             {!isAllocated && (
//                               <div className="flex flex-col sm:flex-row gap-2 ml-4">
//                                 <button
//                                   onClick={() => handleAllocate(
//                                     resource.resource._id || resource.resource.name,
//                                     rec.role,
//                                     rec.required_skill,
//                                     recIndex,
//                                     resIndex
//                                   )}
//                                   className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 focus:ring-2 focus:ring-green-500 text-sm font-medium"
//                                 >
//                                   ✅ Allocate
//                                 </button>
                                
//                                 <button
//                                   onClick={() => handleReject(recIndex, resIndex)}
//                                   className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 focus:ring-2 focus:ring-red-500 text-sm font-medium"
//                                 >
//                                   ❌ Reject
//                                 </button>
//                               </div>
//                             )}
//                           </div>
//                         </div>
//                       );
//                     })}
//                   </div>
//                 )}
//               </div>
//             ))}
            
//             {/* Summary */}
//             <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
//               <h4 className="text-lg font-semibold text-blue-800 mb-2">📈 Summary</h4>
//               <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
//                 <div>
//                   <span className="text-blue-600">Total Roles:</span>
//                   <span className="ml-2 font-medium">{recommendations.length}</span>
//                 </div>
//                 <div>
//                   <span className="text-blue-600">Resources Found:</span>
//                   <span className="ml-2 font-medium">
//                     {recommendations.reduce((sum, rec) => sum + rec.found_count, 0)}
//                   </span>
//                 </div>
//                 <div>
//                   <span className="text-blue-600">Allocated:</span>
//                   <span className="ml-2 font-medium text-green-600">
//                     {Array.from(allocatedResources).filter(key => !key.startsWith('rejected-')).length}
//                   </span>
//                 </div>
//               </div>
//             </div>
//           </div>
//         )}
//       </div>
//     </div>
//   );
// };

// export default ProjectForm;
import React, { useState } from "react";

const ProjectForm = () => {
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

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setError(""); // Clear any existing errors
    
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

  // Mock API call function (replace with actual fetch in your environment)
  const apiCall = async (url, options) => {
    try {
      const response = await fetch(url, options);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      return data;
    } catch (err) {
      throw new Error(err.message || "Network error");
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

  const handleAllocate = async (resourceId, role, skill, recommendationIndex, resourceIndex) => {
    try {
      const response = await apiCall("http://localhost:5000/api/allocate-resource", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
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

  // Mock data for demonstration
  const mockRecommendations = [
    {
      role: "AI Engineer",
      required_skill: "Python",
      required_count: 2,
      found_count: 3,
      recommended: [
        {
          resource: {
            _id: "1",
            name: "John Smith",
            role: "Senior AI Engineer",
            location: "San Francisco, CA",
            skills: [{ name: "Python" }, { name: "Machine Learning" }, { name: "TensorFlow" }],
            cost_info: { hourly_rate: 120 }
          },
          fit_score: 0.89,
          breakdown: {
            skill_similarity: 0.95,
            seniority_match: 0.85,
            availability: 1.0,
            compliance: 0.8
          }
        },
        {
          resource: {
            _id: "2",
            name: "Sarah Johnson",
            role: "AI Engineer",
            location: "New York, NY",
            skills: [{ name: "Python" }, { name: "Deep Learning" }, { name: "PyTorch" }],
            cost_info: { hourly_rate: 95 }
          },
          fit_score: 0.82,
          breakdown: {
            skill_similarity: 0.88,
            seniority_match: 0.75,
            availability: 0.8,
            compliance: 0.9
          }
        }
      ]
    },
    {
      role: "Frontend Developer",
      required_skill: "React",
      required_count: 1,
      found_count: 2,
      recommended: [
        {
          resource: {
            _id: "3",
            name: "Mike Chen",
            role: "Senior Frontend Developer",
            location: "Seattle, WA",
            skills: [{ name: "React" }, { name: "JavaScript" }, { name: "TypeScript" }],
            cost_info: { hourly_rate: 85 }
          },
          fit_score: 0.92,
          breakdown: {
            skill_similarity: 0.98,
            seniority_match: 0.9,
            availability: 0.9,
            compliance: 0.9
          }
        }
      ]
    }
  ];

  const handleDemo = () => {
    setRecommendations(mockRecommendations);
    setProjectId("demo-project-123");
    setSuccess("Demo data loaded! Try allocating or rejecting resources.");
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
          <h2 className="text-3xl font-bold text-gray-800 mb-8 text-center">
            Create a New Project
          </h2>
          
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
        {recommendations.length > 0 && (
          <div className="mt-8 bg-white rounded-lg shadow-lg p-8">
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
                                    <span className="font-medium">Skills:</span> {resource.resource.skills?.map(s => s.name).join(', ') || 'N/A'}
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
                                      {resource.fit_score.toFixed(2)}
                                    </span>
                                  </div>
                                  <div className="grid grid-cols-2 gap-2 text-xs">
                                    <div className="flex justify-between">
                                      <span className="text-gray-500">Skill:</span>
                                      <span className="font-medium">
                                        {resource.breakdown.skill_similarity.toFixed(2)}
                                      </span>
                                    </div>
                                    <div className="flex justify-between">
                                      <span className="text-gray-500">Seniority:</span>
                                      <span className="font-medium">
                                        {resource.breakdown.seniority_match.toFixed(2)}
                                      </span>
                                    </div>
                                    <div className="flex justify-between">
                                      <span className="text-gray-500">Availability:</span>
                                      <span className="font-medium">
                                        {resource.breakdown.availability.toFixed(2)}
                                      </span>
                                    </div>
                                    <div className="flex justify-between">
                                      <span className="text-gray-500">Compliance:</span>
                                      <span className="font-medium">
                                        {resource.breakdown.compliance.toFixed(2)}
                                      </span>
                                    </div>
                                  </div>
                                </div>
                              </div>
                              
                              {/* Action Buttons */}
                              {!isAllocated && (
                                <div className="flex gap-2 mt-auto">
                                  <button
                                    onClick={() => handleAllocate(
                                      resource.resource._id || resource.resource.name,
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
                    {recommendations.reduce((sum, rec) => sum + rec.found_count, 0)}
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
          </div>
        )}
      </div>
    </div>
  );
};

export default ProjectForm;