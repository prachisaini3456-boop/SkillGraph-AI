import { API_URL } from "./api";

import { useEffect, useState } from "react";
import "./SkillGapAnalysis.css";

function SkillGapAnalysis({ resumeSkills }) {
  const [roles, setRoles] = useState([]);
  const [selectedRole, setSelectedRole] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [rolesLoading, setRolesLoading] = useState(true);
  const [error, setError] = useState("");

  const hasResumeSkills =
    resumeSkills && Object.keys(resumeSkills).length > 0;

  const totalResumeSkills = hasResumeSkills
    ? Object.values(resumeSkills).reduce(
        (total, skills) => total + skills.length,
        0
      )
    : 0;

  // Fetch available job roles
  useEffect(() => {
    async function fetchRoles() {
      try {
        const response = await fetch(`${API_URL}/skill-gap/roles`);

        if (!response.ok) {
          throw new Error("Unable to fetch job roles.");
        }

        const data = await response.json();
        setRoles(data.available_roles || []);

      } catch (err) {
        setError(err.message);

      } finally {
        setRolesLoading(false);
      }
    }

    fetchRoles();
  }, []);

  // Reset old results when resume skills change
  useEffect(() => {
    setResult(null);
    setError("");
  }, [resumeSkills]);

  // Analyze skill gap
  const analyzeGap = async () => {
    if (!hasResumeSkills) {
      setError("Please analyze your resume first.");
      return;
    }

    if (!selectedRole) {
      setError("Please select a job role.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/skill-gap/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          skills: resumeSkills,
          job_role: selectedRole
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Skill gap analysis failed.");
      }

      setResult(data);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  };

  const matchPercentage = Math.min(
    100,
    Math.max(0, Number(result?.match_percentage) || 0)
  );

  return (
    <div className="skill-gap-page">

      <h2>Skill Gap Analysis</h2>

      <p className="gap-subtitle">
        Discover how your current skills compare with your target job role.
      </p>

      <div className="gap-selection-card">

        <h3>Select Your Target Job Role</h3>

        <select
          value={selectedRole}
          onChange={(e) => {
            setSelectedRole(e.target.value);
            setResult(null);
            setError("");
          }}
          disabled={rolesLoading || roles.length === 0}
        >
          <option value="">
            {rolesLoading ? "Loading job roles..." : "Choose a job role"}
          </option>

          {roles.map((role) => (
            <option key={role} value={role}>
              {role}
            </option>
          ))}
        </select>

        <button
          onClick={analyzeGap}
          disabled={loading || rolesLoading || roles.length === 0}
        >
          {loading ? "Analyzing..." : "Analyze Skill Gap"}
        </button>

        {hasResumeSkills ? (
          <p className="gap-hint">
            ✓ {totalResumeSkills} skills extracted from your resume.
          </p>
        ) : (
          <p className="gap-hint">
            Upload and analyze your resume first.
          </p>
        )}

        {error && (
          <p className="gap-error">{error}</p>
        )}

      </div>

      {result && (
        <div className="gap-results">

          <div className="gap-score-card">

            <h3>{result.job_role}</h3>

            <div className="gap-percentage">
              {matchPercentage}%
            </div>

            <p>Skill Coverage</p>

            <div className="gap-progress">
              <div
                className="gap-progress-fill"
                style={{ width: `${matchPercentage}%` }}
              />
            </div>

            <div className="gap-stats">

              <div>
                <strong>{result.total_required}</strong>
                <span>Required Skills</span>
              </div>

              <div>
                <strong>{result.total_matched}</strong>
                <span>Matched Skills</span>
              </div>

              <div>
                <strong>{result.total_missing}</strong>
                <span>Missing Skills</span>
              </div>

            </div>
          </div>

          <div className="gap-skill-grid">

            <div className="gap-list-card">

              <h3>✓ Skills You Have</h3>

              {result.existing_skills?.length > 0 ? (
                <div className="gap-tags">
                  {result.existing_skills.map((skill) => (
                    <span className="matched-tag" key={skill}>
                      {skill}
                    </span>
                  ))}
                </div>
              ) : (
                <p>No matching skills found.</p>
              )}

            </div>

            <div className="gap-list-card">

              <h3>! Skills You Need</h3>

              {result.missing_skills?.length > 0 ? (
                <div className="gap-tags">
                  {result.missing_skills.map((skill) => (
                    <span className="missing-tag" key={skill}>
                      {skill}
                    </span>
                  ))}
                </div>
              ) : (
                <p>You have all the listed required skills!</p>
              )}

            </div>

          </div>
        </div>
      )}

    </div>
  );
}

export default SkillGapAnalysis;
