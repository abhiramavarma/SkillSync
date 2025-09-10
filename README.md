# SkillSync: Intelligent Skill-Project Matching

This project is an AI-powered resource management and recommendation system designed to streamline project management, resource allocation, and team assignments. It leverages AI to provide intelligent recommendations for learning resources and staffing needs based on project requirements and uploaded documents.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running the Application](#running-the-application)
- [Project Structure](#project-structure)
- [Usage](#usage)
- [Contributing](#contributing)
- [License](#license)

## Features

- **AI-Powered Skill-Project Matching:** Intelligently match project requirements with available employee skills.
- **Dynamic Resource Allocation:** Recommend optimal employee assignments based on skills, availability, and project needs.
- **Bench Employee Training Suggestions:** Identify and suggest training paths for bench employees to meet future project demands.
- **New Hire Recommendations:** Propose new hires when internal resources are insufficient, ensuring project continuity.
- **Project Management:** Upload and manage projects, including milestones, constraints, and assignments.
- **Resource Upload:** Upload employee resumes and other resource documents for AI-powered skill extraction.
- **Form-based Recommendations:** Get curated learning resources and AI-driven suggestions by filling out a form.
- **Chatbot Integration:** Interact with a chatbot for quick queries and assistance.
- **PDF-based Recommendations:** Obtain recommendations directly from uploaded PDF documents.
- **Assigned Resources Management:** View and dynamically change assigned resources for your projects.
- **Professional UI:** A clean, modern, and responsive user interface for an intuitive experience.

## Architecture

The application is composed of three main components:

1.  **Frontend (React.js):** A single-page application providing the user interface.
2.  **Backend (Node.js/Express):** A RESTful API serving the frontend and handling data persistence.
3.  **AI Service (Python/Flask):** An AI-powered service responsible for processing documents, generating recommendations, and powering the chatbot.

## Getting Started

Follow these instructions to set up and run the project locally.

### Prerequisites

Before you begin, ensure you have the following installed:

-   Node.js (LTS version recommended)
-   npm (comes with Node.js)
-   Python 3.8+
-   pip (comes with Python)
-   MongoDB (or access to a MongoDB Atlas cluster)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/SkillSync.git
    cd SkillSync
    ```

2.  **Backend Setup:**
    ```bash
    cd backend
    npm install
    ```
    Create a `.env` file in the `backend` directory with your MongoDB connection string:
    ```
    MONGO_URI=your_mongodb_connection_string
    ```

3.  **AI Service Setup:**
    ```bash
    cd ../AI
    python3 -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    pip install -r requirements.txt
    ```
    You might need to set up environment variables for your Google Generative AI API key if required by the AI service.

4.  **Frontend Setup:**
    ```bash
    cd ../frontend
    npm install
    ```

### Running the Application

Ensure all three components are running for the application to function correctly.

1.  **Start the Backend Server:**
    ```bash
    cd backend
    npm start
    ```
    The backend will typically run on `http://localhost:5000`.

2.  **Start the AI Service:**
    ```bash
    cd ../AI
    source venv/bin/activate # On Windows, use `venv\Scripts\activate`
    python3 app.py
    ```
    The AI service will typically run on `http://localhost:5001`.

3.  **Start the Frontend Development Server:**
    ```bash
    cd ../frontend
    npm start
    ```
    The frontend will open in your browser at `http://localhost:3000`.

## Project Structure

```
.
├── AI/                  # Python AI Service
│   ├── app.py           # Main Flask application
│   ├── requirements.txt # Python dependencies
│   └── ...              # Other AI-related modules (chat, research, utils)
├── backend/             # Node.js/Express Backend
│   ├── app.js           # Main Express application
│   ├── package.json     # Node.js dependencies
│   ├── controllers/     # Express controllers
│   ├── models/          # Mongoose models
│   └── routes/          # API routes
├── frontend/            # React.js Frontend
│   ├── public/          # Static assets
│   ├── src/             # React source code
│   │   ├── components/  # Reusable React components
│   │   ├── App.js       # Main App component
│   │   └── index.js     # Entry point
│   └── package.json     # React dependencies
└── README.md            # Project README
```

## Usage

Once all services are running, navigate to `http://localhost:3000` in your web browser.

-   Use the sidebar to navigate between different sections: Home, Resource Upload, Form-based Recommendations, Chatbot, PDF-based Recommendations, and Settings.
-   Upload project documents to get AI-powered insights.
-   Fill out forms to receive tailored resource recommendations.
-   Interact with the chatbot for assistance.

## Contributing

Contributions are welcome! Please follow these steps:

1.  Fork the repository.
2.  Create a new branch (`git checkout -b feature/your-feature-name`).
3.  Make your changes.
4.  Commit your changes (`git commit -m 'feat: Add new feature'`).
5.  Push to the branch (`git push origin feature/your-feature-name`).
6.  Open a Pull Request.

Please ensure your code adheres to the project's coding standards and includes appropriate tests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.