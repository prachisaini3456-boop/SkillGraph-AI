import { API_URL } from "./api";

import { useEffect, useState } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap
} from "@xyflow/react";

import "@xyflow/react/dist/style.css";

function TechnologyGraph() {
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/github/technology-graph`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to fetch technology graph");
        }
        return response.json();
      })
      .then((data) => {
        const languageNodes = data.nodes
          .filter((node) => node.type === "programming_language")
          .map((node, index) => ({
            id: node.id,
            position: { x: 50, y: 80 + index * 180 },
            data: { label: node.label },
            style: {
              background: "#e9e0fb",
              color: "#66518e",
              border: "2px solid #c7b4ed",
              borderRadius: "12px",
              padding: "15px",
              fontWeight: "600",
              width: 170
            }
          }));

        const technologyNodes = data.nodes
          .filter((node) => node.type === "framework_or_tool")
          .map((node, index) => ({
            id: node.id,
            position: {
              x: 430 + (index % 3) * 230,
              y: 60 + Math.floor(index / 3) * 130
            },
            data: { label: node.label },
            style: {
              background: "#e3f1fa",
              color: "#416e91",
              border: "2px solid #b5d8ed",
              borderRadius: "12px",
              padding: "13px",
              fontWeight: "500",
              width: 160
            }
          }));

        const formattedEdges = data.edges.map((edge, index) => ({
          id: `edge-${index}`,
          source: edge.source,
          target: edge.target,
          animated: true,
          style: {
            stroke: "#b4a4dc",
            strokeWidth: 2
          }
        }));

        setNodes([...languageNodes, ...technologyNodes]);
        setEdges(formattedEdges);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <p>Loading technology ecosystem...</p>;

  if (error) return <p>Graph error: {error}</p>;

  return (
    <div style={{ height: "650px", width: "100%" }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        nodesDraggable={true}
      >
        <Background color="#dcd5eb" gap={20} />
        <Controls />
        <MiniMap />
      </ReactFlow>
    </div>
  );
}

export default TechnologyGraph;
