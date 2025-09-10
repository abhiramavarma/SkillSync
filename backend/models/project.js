import mongoose from "mongoose";

const projectSchema = new mongoose.Schema({
  project_id: String,
  name: String,
  client_type: String,
  start_date: String,
  end_date: String,
  milestones: [
    {
      name: String,
      due_date: String,
    },
  ],
  staffing_needs: [
    {
      role: String,
      skill: String,
      count: Number,
      seniority: String,
    },
  ],
  constraints: {
    priority: String,
    budget_cap: Number,
    nda_required: Boolean,
    geo_restriction: String,
  },
});

const Project = mongoose.model("Project", projectSchema);

export default Project;
