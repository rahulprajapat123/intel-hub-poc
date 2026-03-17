"use client";

import { useEffect, useState } from "react";
import { apiGetSafe, apiPostSafe } from "@/lib/api";
import { seededChanges } from "@/lib/sample-data";
import { ChangeItem } from "@/lib/types";

export default function RadarPage() {
  const [events, setEvents] = useState<ChangeItem[]>(seededChanges);
  const [loading, setLoading] = useState(false);

  async function refreshEvents() {
    const res = await apiGetSafe<{ items: ChangeItem[] }>("/changes", { items: seededChanges });
    setEvents(res.items || seededChanges);
  }

  async function run() {
    setLoading(true);
    await apiPostSafe("/radar/run", {}, { generated_events: 0 });
    await refreshEvents();
    setLoading(false);
  }

  useEffect(() => {
    refreshEvents();
  }, []);

  return (
    <section className="grid">
      <article className="card">
        <div className="row-between">
          <h2>Competitor Change Radar</h2>
          <button onClick={run} disabled={loading}>{loading ? "Running..." : "Run Radar"}</button>
        </div>
      </article>

      <article className="card">
        <table className="table">
          <thead>
            <tr><th>Detected At</th><th>Competitor</th><th>Significance</th><th>Change Event</th></tr>
          </thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.id}>
                <td>{new Date(e.detected_at).toLocaleDateString()}</td>
                <td>{e.competitor}</td>
                <td>{e.significance_score.toFixed(2)}</td>
                <td>{e.change_summary}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </article>
    </section>
  );
}
