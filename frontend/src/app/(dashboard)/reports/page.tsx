"use client";

import { useState } from "react";
import { apiGetText, apiPostSafe, apiGetSafe } from "@/lib/api";
import { seededOpportunities } from "@/lib/sample-data";
import { Opportunity } from "@/lib/types";

export default function ReportsPage() {
  const [markdown, setMarkdown] = useState("");
  const [csv, setCsv] = useState("");
  const [opportunities, setOpportunities] = useState<Opportunity[]>(seededOpportunities);
  const [loading, setLoading] = useState(false);

  async function generateBenchmark() {
    setLoading(true);
    await apiPostSafe("/reports/benchmark", {}, { status: "fallback" });
    setLoading(false);
  }

  async function loadMarkdown() {
    try {
      setMarkdown(await apiGetText("/reports/latest/markdown"));
    } catch {
      setMarkdown("# Fallback report\n\nNo backend report available. Use seeded dataset for demo.");
    }
  }

  async function loadCsv() {
    try {
      setCsv(await apiGetText("/reports/latest/csv"));
    } catch {
      setCsv("competitor,theme,importance,evidence\nIntel,program clarity,0.80,Fallback seeded record");
    }
  }

  async function loadOpportunities() {
    const res = await apiGetSafe<{ opportunities: Opportunity[] }>("/reports/opportunities", { opportunities: seededOpportunities });
    setOpportunities(res.opportunities || seededOpportunities);
  }

  return (
    <section className="grid">
      <article className="card">
        <h2>Reports and Exports</h2>
        <div className="actions">
          <button onClick={generateBenchmark} disabled={loading}>{loading ? "Generating..." : "Generate Benchmark Report"}</button>
          <button onClick={loadMarkdown}>Load Markdown</button>
          <button onClick={loadCsv}>Load CSV</button>
          <button onClick={loadOpportunities}>Load Opportunities</button>
        </div>
      </article>

      <article className="card">
        <h3>Top Opportunity List</h3>
        <table className="table">
          <thead>
            <tr><th>Title</th><th>Priority</th><th>Why Now</th><th>Impact</th></tr>
          </thead>
          <tbody>
            {opportunities.map((o) => (
              <tr key={o.title}>
                <td>{o.title}</td>
                <td>{o.priority_score.toFixed(2)}</td>
                <td>{o.why_now}</td>
                <td>{o.expected_partner_impact}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </article>

      <article className="card">
        <h3>Markdown Export Preview</h3>
        <pre className="panel">{markdown || "Click 'Load Markdown'"}</pre>
      </article>

      <article className="card">
        <h3>CSV Export Preview</h3>
        <pre className="panel">{csv || "Click 'Load CSV'"}</pre>
      </article>
    </section>
  );
}
