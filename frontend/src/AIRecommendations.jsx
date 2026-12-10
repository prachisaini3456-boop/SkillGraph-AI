import { API_URL } from "./api";

import { useState } from "react";
import "./AIRecommendations.css";

function AIRecommendations({ resumeSkills = {} }) {
  const [query, setQuery] = useState("");
  const [jobRole, setJobRole] = useState("");
  const [recommendations, setRecommendations] = useState([]);
  const [missingSkills, setMissingSkills] = useState([]);
  const [matchPercentage, setMatchPercentage] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const searchRecommendations = async () => {
    if (Object.keys(resumeSkills).length === 0) {
      setError("Please analyze your resume first.");
      return;
    }

    if (!jobRole) {
      setError("Please select a target job role.");
      return;
    }

    setLoading(true);
    setError("");
    setRecommendations([]);

    try {
      const response = await fetch(
        `${API_URL}/github/personalized-recommendations`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            skills: resumeSkills,
            job_role: jobRole,
            top_k: 10,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to fetch recommendations."
        );
      }

      setRecommendations(data.recommendations || []);
      setMissingSkills(data.missing_skills || []);
      setMatchPercentage(data.match_percentage);
      setQuery(data.recommendation_query || "");

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="ai-recommendations">
      <h2>Personalized AI Recommendations</h2>

      <p>
        Discover GitHub repositories based on your resume skills
        and career goals.
      </p>

      <div className="ai-search">
        <select
          value={jobRole}
          onChange={(e) => setJobRole(e.target.value)}
        >
          <option value="">Select your target job role</option>
          <option value="Python Developer">Python Developer</option>
          <option value="Frontend Developer">Frontend Developer</option>
          <option value="Backend Developer">Backend Developer</option>
          <option value="Full Stack Developer">Full Stack Developer</option>
          <option value="AI/ML Engineer">AI/ML Engineer</option>
          <option value="Data Analyst">Data Analyst</option>
        </select>

        <button
          onClick={searchRecommendations}
          disabled={loading}
        >
          {loading ? "Analysing..." : "Find My Recommendations"}
        </button>
      </div>

      {error && (
        <p className="error-message">{error}</p>
      )}

      {matchPercentage !== null && (
        <div className="recommendation-summary">
          <h3>Your Career Skill Match</h3>
          <strong>{matchPercentage}%</strong>

          <p>
            Missing skills:{" "}
            {missingSkills.length > 0
              ? missingSkills.join(", ")
              : "No missing skills identified."}
          </p>

          <p>
            Search focus: {query}
          </p>
        </div>
      )}

      <div className="recommendation-list">
        {recommendations.map((repo, index) => (
          <div
            className="recommendation-card"
            key={repo.full_name}
          >
            <div>
              <h3>
                {index + 1}. {repo.full_name}
              </h3>

              <p>
                {repo.description || "No description available"}
              </p>

              <span>
                {repo.language || "Unknown language"}
              </span>

              <p>
                ⭐ {repo.stars} &nbsp; | &nbsp;
                Forks: {repo.forks}
              </p>
            </div>

            <div className="similarity-score">
              {repo.similarity_score}%
              <small>Similarity</small>
            </div>

            <a
              href={repo.url}
              target="_blank"
              rel="noreferrer"
            >
              View Repository →
            </a>
          </div>
        ))}
      </div>

      {!loading && recommendations.length === 0 && !error && (
        <p>
          Select a job role and generate personalized recommendations.
        </p>
      )}
    </section>
  );
}

export default AIRecommendations;
