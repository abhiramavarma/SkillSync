import React from "react";
import "./Home.css";

const Home = () => {
  return (
    <div className="page-container home-page">
      <h1>🏠 Welcome to AI Resource Assistant</h1>
      <p>
        This assistant helps you manage projects, upload resources, assign teams, and get AI-driven recommendations.
      </p>

      <div className="home-grid">
        <div className="home-card">
          <h2>📤 Upload Resource</h2>
          <p>Upload project documents, PDFs, or other resources for AI-powered insights.</p>
        </div>
        <div className="home-card">
          <h2>📤 Upload Project</h2>
          <p>Upload new projects and manage their milestones, constraints, and assignments.</p>
        </div>
        <div className="home-card">
          <h2>📚 Get Recommendations</h2>
          <p>Fill a form or describe your requirement to get curated learning resources and AI-driven suggestions.</p>
        </div>
        <div className="home-card">
          <h2>⚙️ Manage Assigned Resources</h2>
          <p>View and change assigned resources for your projects dynamically.</p>
        </div>
      </div>
    </div>
  );
};

export default Home;
