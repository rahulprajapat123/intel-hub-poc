"use client";

import { useMemo, useState } from "react";
import { apiPostSafe } from "@/lib/api";
import { seededBenchmarkItems } from "@/lib/sample-data";

type Heat = { journey_stage: string; role: string; severity: number; count: number };

function fallbackHeatmap(): Heat[] {
  const map = new Map<string, Heat>();
  for (const row of seededBenchmarkItems) {
    const key = `${row.journey_stage}__${row.role}`;
    const existing = map.get(key);
    if (!existing) {
      map.set(key, {
        journey_stage: row.journey_stage,
        role: row.role,
        severity: row.importance_score,
        count: 1,
      });
    } else {
      existing.count += 1;
      existing.severity = (existing.severity + row.importance_score) / 2;
    }
  }
  return [...map.values()].sort((a, b) => b.severity - a.severity);
}

export default function JourneyPage() {
  const [rows, setRows] = useState<Heat[]>(fallbackHeatmap());
  const [loading, setLoading] = useState(false);

  const topMoments = useMemo(() => rows.slice(0, 5), [rows]);

  async function run() {
    setLoading(true);
    const res = await apiPostSafe<{ heatmap: Heat[] }>("/journey/run", {}, { heatmap: fallbackHeatmap() });
    setRows(res.heatmap || fallbackHeatmap());
    setLoading(false);
  }

  return (
    <section className="grid">
      <article className="card">
        <div className="row-between">
          <h2>Partner Journey Friction Mapper</h2>
          <button onClick={run} disabled={loading}>{loading ? "Running..." : "Run Journey Analysis"}</button>
        </div>
      </article>

      <article className="card">
        <h3>Friction Heatmap by Stage and Role</h3>
        <table className="table">
          <thead>
            <tr><th>Journey Stage</th><th>Role</th><th>Severity</th><th>Signal Count</th></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={`${r.journey_stage}-${r.role}`}>
                <td>{r.journey_stage}</td>
                <td>{r.role}</td>
                <td>{r.severity.toFixed(2)}</td>
                <td>{r.count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </article>

      <article className="card">
        <h3>Moments That Matter</h3>
        <div className="grid">
          {topMoments.map((m) => (
            <article className="card nested" key={`${m.journey_stage}:${m.role}`}>
              <strong>{m.journey_stage}</strong>
              <p>{m.role}</p>
              <span className="badge">Severity {m.severity.toFixed(2)}</span>
            </article>
          ))}
        </div>
      </article>
    </section>
  );
}
