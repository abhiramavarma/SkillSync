import express from "express";
import Project from "../models/project.js"; // Make sure this model exists and is correct

const router = express.Router();

// POST a new project to MongoDB
router.post("/", async (req, res) => {
  try {
    const newProject = new Project(req.body);
    const savedProject = await newProject.save();
    res.status(201).json(savedProject);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
  console.log(req.body);
});

// Optional: GET route for testing
router.get("/", (req, res) => {
  res.send("Project route working!");
});

export default router;