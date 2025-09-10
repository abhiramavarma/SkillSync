import React from "react";
import { BrowserRouter as Router, Routes, Route, NavLink } from "react-router-dom";
import UploadProject from "./components/UploadInformation";
import ChatBox from "./components/ChatBot";
import ProjectForm from "./components/ResourceRecommendations";
import Settings from "./components/Settings";
import Home from "./components/Home";
import PDFProjectForm from "./components/PDFprojectForm";
import "./App.css";

const App = () => {
  return (
    <Router>
      <div className="app-layout">
        {/* Sidebar Navigation */}
        <aside className="sidebar">
          <h2 className="sidebar-title">SkillSync</h2>
          <nav className="sidebar-nav">
            <NavLink to="/" end className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
              🏠 Home
            </NavLink>
            <NavLink to="/upload" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
              📤 Resource Upload
            </NavLink>
            <NavLink to="/recommendations" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
              📚 Form based Recommendations
            </NavLink>
            <NavLink to="/chatbot" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
              💬 Chatbot
            </NavLink>
            <NavLink to="/PDFprojectForm" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
              PDF based Recommendations
            </NavLink>
            <NavLink to="/settings" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
              ⚙️ Settings
            </NavLink>
          </nav>
        </aside>

        {/* Main Content */}
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Home/>} />
            <Route path="/upload" element={<UploadProject />} />
            <Route path="/recommendations" element={<ProjectForm />} />
            <Route path="/PDFprojectForm" element ={<PDFProjectForm/>}/>
            <Route path="/chatbot" element={<ChatBox />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
};

export default App;
