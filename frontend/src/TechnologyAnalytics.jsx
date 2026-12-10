import { API_URL } from "./api";


import "./TechnologyAnalytics.css";

function TechnologyAnalytics() {
  return (
    <section className="analytics-section">

      <div className="analytics-grid">

        <div className="analytics-card">
          <h3>Programming Language Distribution</h3>

          <img
            src={`${API_URL}/github/language-distribution-chart`}
            alt="Programming language distribution"
          />
        </div>

        <div className="analytics-card">
          <h3>Top 10 GitHub Repositories</h3>

          <img
            src={`${API_URL}/github/top-repositories-chart`}
            alt="Top GitHub repositories by stars"
          />
        </div>

      </div>

    </section>
  );
}

export default TechnologyAnalytics;
