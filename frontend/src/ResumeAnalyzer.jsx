import { API_URL } from "./api";

import { useState } from "react";
import "./ResumeAnalyzer.css";

function ResumeAnalyzer({ onSkillsExtracted }) {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0] || null;

    setResult(null);
    setError("");

    if (!selectedFile) {
      setFile(null);
      onSkillsExtracted?.({});
      return;
    }

    const extension = selectedFile.name
      .toLowerCase()
      .slice(selectedFile.name.lastIndexOf("."));

    if (![".pdf", ".docx"].includes(extension)) {
      setFile(null);
      setError("Only PDF and DOCX files are supported.");
      event.target.value = "";
      return;
    }

    if (selectedFile.size > 5 * 1024 * 1024) {
      setFile(null);
      setError("File size must be below 5 MB.");
      event.target.value = "";
      return;
    }

    if (selectedFile.size === 0) {
      setFile(null);
      setError("The selected file is empty.");
      event.target.value = "";
      return;
    }

    setFile(selectedFile);
  };

  const analyzeResume = async () => {
    if (!file) {
      setError("Please upload your resume first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      // Inspect actual file bytes
      if (file.name.toLowerCase().endsWith(".pdf")) {
        const buffer = await file.slice(0, 10).arrayBuffer();
        const bytes = new Uint8Array(buffer);
        const signature = new TextDecoder().decode(buffer);

        console.log("========== PDF DEBUG ==========");
        console.log("File name:", file.name);
        console.log("File type:", file.type);
        console.log("File size:", file.size);
        console.log("PDF signature:", signature);
        console.log("FIRST 10 BYTES:", Array.from(bytes));
        console.log("================================");

        if (!signature.startsWith("%PDF-")) {
          throw new Error(
            `Invalid PDF signature: ${JSON.stringify(signature)}. Check the browser console for file bytes.`
          );
        }
      }

      // Prepare upload
      const formData = new FormData();
      formData.append("file", file, file.name);

      console.log("Uploading resume:", file.name);

      // Call backend API
      const response = await fetch(
        `${API_URL}/resume/analyze`,
        {
          method: "POST",
          body: formData
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Resume analysis failed.");
      }

      setResult(data);
      onSkillsExtracted?.(data.skills || {});

      console.log("Resume analysis successful:", data);

    } catch (err) {
      console.error("Resume analysis error:", err);
      setError(err.message || "Something went wrong.");

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="resume-analyzer">

      <h2>Resume Analyzer</h2>

      <p className="resume-subtitle">
        Upload your resume and discover your technical skills.
      </p>

      <div className="resume-upload-card">

        <div className="upload-icon">📄</div>

        <h3>Upload Your Resume</h3>

        <p>Supported formats: PDF and DOCX (Maximum 5 MB)</p>

        <input
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          onChange={handleFileChange}
          disabled={loading}
        />

        {file && (
          <p className="selected-file">
            Selected: {file.name}
          </p>
        )}

        <button
          onClick={analyzeResume}
          disabled={loading || !file}
        >
          {loading ? "Analyzing Resume..." : "Analyze Resume"}
        </button>

        {loading && (
          <p className="resume-loading">
            Please wait while we extract your skills...
          </p>
        )}

        {error && (
          <p className="resume-error">{error}</p>
        )}

      </div>

      {result && (
        <div className="resume-results">

          <div className="resume-summary">
            <h3>Analysis Results</h3>

            <div className="total-skills">
              <strong>{result.total_skills}</strong>
              <span>Skills Identified</span>
            </div>

            <p>Successfully analyzed: {result.filename}</p>
          </div>

          <h3>Extracted Technical Skills</h3>

          {Object.keys(result.skills || {}).length > 0 ? (
            <div className="skill-category-grid">

              {Object.entries(result.skills || {}).map(
                ([category, skills]) => (
                  <div
                    className="skill-category-card"
                    key={category}
                  >
                    <h4>{category}</h4>

                    <div className="skill-tags">
                      {skills.map((skill) => (
                        <span key={skill}>{skill}</span>
                      ))}
                    </div>
                  </div>
                )
              )}

            </div>
          ) : (
            <p>No technical skills were identified.</p>
          )}

          <details className="resume-text-section">
            <summary>View Extracted Resume Text</summary>
            <pre>{result.extracted_text}</pre>
          </details>

        </div>
      )}

    </div>
  );
}

export default ResumeAnalyzer;
