import { API_URL } from "./api";

import { useEffect, useState } from "react";
import "./TechnologyTrends.css";

function TechnologyTrends() {
  const [trends, setTrends] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/github/technology-trends`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Failed to fetch technology trends");
        }
        return response.json();
      })
      .then((data) => {
        setTrends(data.technology_trends);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <h3>Loading technology trends...</h3>;
  }

  if (error) {
    return <h3>{error}</h3>;
  }

  return (
    <section className="trends-section">
      <div className="section-heading">
        <h2>Technology Trend Insights</h2>
        <p>
          Explore programming language popularity and star growth
          using GitHub data.
        </p>
      </div>

      <div className="trends-grid">
        {trends.map((item) => (
          <div className="trend-card" key={item.language}>
            <h3>{item.language}</h3>

            <p className="trend-stars">
              {item.current_stars.toLocaleString()} stars
            </p>

            <p>
              Star Growth: {item.star_growth.toLocaleString()}
            </p>

            <p>
              Growth:{" "}
              {item.growth_percentage === null
                ? "N/A"
                : `${item.growth_percentage}%`}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

export default TechnologyTrends;
