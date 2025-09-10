import express from "express";
import bodyParser from "body-parser";
import cors from "cors";
import dotenv from "dotenv";
import projectRoutes from "./routes/ProjectRoutes.js";

dotenv.config();

const app = express();

app.use(bodyParser.json());
app.use(cors());

// Add a root route for testing
app.get("/", (req, res) => {
  res.send("API is running");
});

// Corrected route with leading slash
app.use("/api/projects", projectRoutes);

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));