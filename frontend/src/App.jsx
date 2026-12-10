import { API_URL } from "./api";

import { useEffect, useState } from "react";

import TechnologyGraph from "./TechnologyGraph";
import AIRecommendations from "./AIRecommendations";
import TechnologyAnalytics from "./TechnologyAnalytics";
import TechnologyTrends from "./TechnologyTrends";
import ResumeAnalyzer from "./ResumeAnalyzer";
import SkillGapAnalysis from "./SkillGapAnalysis";
import LearningPath from "./LearningPath";

import "./App.css";

function App() {
  const [health, setHealth] = useState("Checking...");
  const [repositories, setRepositories] = useState([]);
  const [repoLoading, setRepoLoading] = useState(true);

  const [activePage, setActivePage] = useState("Dashboard");

  // Shared skills extracted from the uploaded resume
  const [resumeSkills, setResumeSkills] = useState({});

  const menuItems = [
    "Dashboard",
    "Technology Trends",
    "Technology Ecosystem",
    "Technology Analytics",
    "AI Recommendations",
    "Resume Analyzer",
    "Skill Gap Analysis",
    "Learning Path"
  ];

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend connection failed");
        }
        return response.json();
      })
      .then(() => setHealth("Connected"))
      .catch(() => setHealth("Disconnected"));

    fetch(`${API_URL}/github/repositories`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to fetch repositories");
        }
        return response.json();
      })
      .then((data) => {
        const repoList = Array.isArray(data)
          ? data
          : data.repositories || [];

        setRepositories(repoList);
      })
      .catch((error) => {
        console.error("Repository error:", error);
        setRepositories([]);
      })
      .finally(() => setRepoLoading(false));
  }, []);

  function renderPage() {
    switch (activePage) {
      case "Dashboard":
        return (
          <>
            <section className="welcome">
              <h2>Welcome to SkillGraph AI 👋</h2>
              <p>
                Explore emerging technologies, understand skill
                relationships, and discover your next learning opportunity.
              </p>
            </section>

            <section className="stats">
              <div className="stat-card">
                <p>Repositories Collected</p>
                <h2>{repoLoading ? "..." : repositories.length}</h2>
              </div>

              <div className="stat-card">
                <p>Technology Trends</p>
                <h2>Explore</h2>
              </div>

              <div className="stat-card">
                <p>Technology Ecosystem</p>
                <h2>View Graph</h2>
              </div>

              <div className="stat-card">
                <p>Backend Status</p>
                <h2>{health}</h2>
              </div>
            </section>

            <section className="repositories">
              <h2>Top GitHub Repositories</h2>
              <p>
                Repositories collected from GitHub through our backend.
              </p>

              {repoLoading ? (
                <p>Loading repositories...</p>
              ) : repositories.length === 0 ? (
                <p>No repositories available. Please check your backend.</p>
              ) : (
                <div className="repo-grid">
                  {repositories.map((repo, index) => (
                    <div
                      className="repo-card"
                      key={repo.full_name || index}
                    >
                      <h3>{repo.name || repo.full_name}</h3>

                      <p>
                        {repo.description || "No description available"}
                      </p>

                      <div className="repo-details">
                        <span>⭐ {repo.stars}</span>
                        <span>🍴 {repo.forks}</span>
                        <span>{repo.language || "Unknown"}</span>
                      </div>

                      <a
                        href={repo.url}
                        target="_blank"
                        rel="noreferrer"
                      >
                        View on GitHub →
                      </a>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </>
        );

      case "Technology Trends":
        return <TechnologyTrends />;

      case "Technology Ecosystem":
        return (
          <section className="technology-section">
            <div className="section-heading">
              <h2>Technology Ecosystem</h2>
              <p>
                Explore relationships between programming languages
                and technologies.
              </p>
            </div>

            <div className="graph-container">
              <TechnologyGraph />
            </div>
          </section>
        );

      case "Technology Analytics":
        return <TechnologyAnalytics />;

     case "AI Recommendations":
  return (
    <section className="technology-section">
      <AIRecommendations
        resumeSkills={resumeSkills}
      />
    </section>
  );

      case "Resume Analyzer":
        return (
          <ResumeAnalyzer
            onSkillsExtracted={setResumeSkills}
          />
        );

      case "Skill Gap Analysis":
        return (
          <section className="technology-section">
            <SkillGapAnalysis
              resumeSkills={resumeSkills}
            />
          </section>
        );

      
        case "Learning Path":
  return (
    <LearningPath
      resumeSkills={resumeSkills}
    />
  );
      default:
        return <h2>Page not found</h2>;
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>
          SkillGraph<span> AI</span>
        </h2>

        <p className="menu-label">MENU</p>

        {menuItems.map((item) => (
          <button
            key={item}
            type="button"
            className={`menu ${activePage === item ? "active" : ""}`}
            onClick={() => setActivePage(item)}
            aria-current={activePage === item ? "page" : undefined}
          >
            {item}
          </button>
        ))}
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h1>{activePage}</h1>
            <p>
              Intelligent Skill Evolution & Resume Gap Analyzer
            </p>
          </div>

          <div className="status">
            Backend: <strong>{health}</strong>
          </div>
        </header>

        {renderPage()}
      </main>
    </div>
  );
}

export default App;
