import { API_URL } from "./api";

import { useEffect, useState } from "react";
import "./LearningPath.css";

function LearningPath({ resumeSkills = {} }) {
  const [roles, setRoles] = useState([]);
  const [selectedRole, setSelectedRole] = useState("");
  const [learningData, setLearningData] = useState(null);

  const [loadingRoles, setLoadingRoles] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");

  const [completedSkills, setCompletedSkills] = useState([]);

  // Fetch available job roles
  useEffect(() => {
    const fetchRoles = async () => {
      try {
        const response = await fetch(`${API_URL}/skill-gap/roles`);

        if (!response.ok) {
          throw new Error("Could not load job roles.");
        }

        const data = await response.json();
        setRoles(data.available_roles || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoadingRoles(false);
      }
    };

    fetchRoles();
  }, []);

  // Load saved progress from SQLite
  const loadSavedProgress = async (jobRole) => {
    const response = await fetch(
      `${API_URL}/learning-progress?job_role=${encodeURIComponent(jobRole)}`
    );

    if (!response.ok) {
      throw new Error("Could not load saved learning progress.");
    }

    const data = await response.json();

    const completed = Object.entries(data.progress || {})
      .filter(([skill, isCompleted]) => isCompleted)
      .map(([skill]) => skill);

    setCompletedSkills(completed);
  };

  // Save progress to SQLite
  const toggleSkill = async (skill) => {
    const isCurrentlyCompleted = completedSkills.includes(skill);
    const newStatus = !isCurrentlyCompleted;

    try {
      const response = await fetch(`${API_URL}/learning-progress`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          job_role: selectedRole,
          skill_name: skill,
          completed: newStatus,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Could not save learning progress."
        );
      }

      setCompletedSkills((previous) =>
        newStatus
          ? [...previous.filter((item) => item !== skill), skill]
          : previous.filter((item) => item !== skill)
      );

      setError("");
    } catch (err) {
      setError(err.message);
    }
  };

  // Generate personalized learning roadmap
  const generatePath = async () => {
    if (!selectedRole) {
      setError("Please select a job role.");
      return;
    }

    if (Object.keys(resumeSkills).length === 0) {
      setError("Please analyze your resume first.");
      return;
    }

    setGenerating(true);
    setError("");
    setLearningData(null);
    setCompletedSkills([]);

    try {
      const response = await fetch(
        `${API_URL}/learning-path/generate`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            skills: resumeSkills,
            job_role: selectedRole,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to generate learning path."
        );
      }

      setLearningData(data);

      // Restore previously saved progress for this role
      await loadSavedProgress(selectedRole);

    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  const roadmap = learningData?.learning_path || [];

  // Calculate learning progress
  const completedCount = completedSkills.filter((skill) =>
    roadmap.some((item) => item.skill === skill)
  ).length;

  const progressPercentage =
    roadmap.length > 0
      ? Math.round((completedCount / roadmap.length) * 100)
      : 0;

  return (
    <div className="learning-path-page">

      <div className="learning-header">
        <div>
          <span className="learning-eyebrow">
            AI CAREER DEVELOPMENT
          </span>

          <h1>Personalized Learning Path</h1>

          <p>
            Turn your skill gaps into a structured roadmap for your
            target career.
          </p>
        </div>
      </div>

      <div className="learning-generator-card">
        <div className="learning-card-heading">
          <h2>Generate Your Roadmap</h2>
          <p>Select your target job role to get started.</p>
        </div>

        <label htmlFor="learning-role">Target Job Role</label>

        <div className="learning-controls">
          <select
            id="learning-role"
            value={selectedRole}
            onChange={(e) => {
              setSelectedRole(e.target.value);
              setLearningData(null);
              setCompletedSkills([]);
              setError("");
            }}
            disabled={loadingRoles || generating}
          >
            <option value="">
              {loadingRoles
                ? "Loading roles..."
                : "Select a job role"}
            </option>

            {roles.map((role) => (
              <option key={role} value={role}>
                {role}
              </option>
            ))}
          </select>

          <button
            onClick={generatePath}
            disabled={generating || loadingRoles}
          >
            {generating
              ? "Generating..."
              : "Generate Learning Path"}
          </button>
        </div>

        {error && (
          <p className="learning-error">{error}</p>
        )}
      </div>

      {learningData && (
        <div className="learning-results">

          <div className="learning-overview">
            <div>
              <span className="learning-stat-label">
                TARGET ROLE
              </span>

              <h2>{learningData.job_role}</h2>
            </div>

            <div className="learning-match">
              <strong>
                {learningData.match_percentage}%
              </strong>

              <span>Current Skill Match</span>
            </div>

            <div className="learning-missing">
              <strong>
                {learningData.total_missing_skills}
              </strong>

              <span>Skills to Learn</span>
            </div>
          </div>

          {/* Learning Progress Tracker */}
          <div className="learning-progress-card">
            <div className="learning-progress-heading">
              <div>
                <h2>Learning Progress</h2>
                <p>
                  {completedCount} of {roadmap.length} skills completed
                </p>
              </div>

              <strong>{progressPercentage}%</strong>
            </div>

            <div className="learning-progress-track">
              <div
                className="learning-progress-fill"
                style={{ width: `${progressPercentage}%` }}
              />
            </div>
          </div>

          <div className="roadmap-heading">
            <div>
              <h2>Your Learning Roadmap</h2>
              <p>Follow these recommended learning steps.</p>
            </div>
          </div>

          {roadmap.length === 0 ? (
            <div className="learning-empty">
              <h3>Congratulations!</h3>

              <p>
                You already have all the skills listed for this job role.
              </p>
            </div>
          ) : (
            <div className="roadmap-list">
              {roadmap.map((item, index) => {
                const isCompleted = completedSkills.includes(
                  item.skill
                );

                return (
                  <div
                    className={`roadmap-item ${
                      isCompleted ? "completed" : ""
                    }`}
                    key={item.skill}
                  >
                    <div className="roadmap-number">
                      {isCompleted ? "✓" : index + 1}
                    </div>

                    <div className="roadmap-content">
                      <div className="roadmap-title-row">
                        <h3>{item.skill}</h3>

                        <span
                          className={`roadmap-status ${
                            isCompleted ? "completed-status" : ""
                          }`}
                        >
                          {isCompleted ? "Completed" : "Not Started"}
                        </span>
                      </div>

                      <div className="roadmap-details">
                        <span>⏱ {item.duration}</span>
                        <span>Level: {item.level}</span>
                      </div>

                      {item.prerequisites?.length > 0 && (
                        <p className="roadmap-prerequisites">
                          Prerequisites:{" "}
                          {item.prerequisites.join(", ")}
                        </p>
                      )}

                      <button
                        className={`roadmap-complete-btn ${
                          isCompleted ? "undo-completion" : ""
                        }`}
                        onClick={() => toggleSkill(item.skill)}
                      >
                        {isCompleted
                          ? "Mark as Incomplete"
                          : "Mark as Completed"}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

        </div>
      )}
    </div>
  );
}

export default LearningPath;
