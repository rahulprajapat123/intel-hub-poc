"use client";

import { useEffect, useMemo, useState } from "react";
import { apiGet } from "@/lib/api";
import { seededBenchmarkItems } from "@/lib/sample-data";
import { BenchmarkItem } from "@/lib/types";

const competitors = ["All", "Intel", "AMD", "Nvidia", "Qualcomm"];
const roles = ["All", "Executive", "Product / Business Lead", "Architect", "Developer", "Sales", "Marketing", "Admin / Operations"];
const partnerTypes = ["All", "Large OEM", "Smaller OEM", "CSP", "ISV", "SI", "VAR", "Distributor"];

export default function BenchmarkPage() {
  const [items, setItems] = useState<BenchmarkItem[]>(seededBenchmarkItems);
  const [loading, setLoading] = useState(true);
  const [competitor, setCompetitor] = useState("All");
  const [role, setRole] = useState("All");
  const [partnerType, setPartnerType] = useState("All");
  const [query, setQuery] = useState("");

  useEffect(() => {
    const params = new URLSearchParams();
    if (competitor !== "All") params.set("competitor", competitor);
    if (role !== "All") params.set("role", role);
    if (partnerType !== "All") params.set("partner_type", partnerType);

    setLoading(true);
    apiGet(`/benchmark${params.toString() ? `?${params.toString()}` : ""}`)
      .then((res) => setItems((res.items || []) as BenchmarkItem[]))
      .catch(() => setItems(seededBenchmarkItems))
      .finally(() => setLoading(false));
  }, [competitor, role, partnerType]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter((x) => (
      `${x.competitor} ${x.role} ${x.partner_type} ${x.journey_stage} ${x.theme} ${x.evidence_text}`
        .toLowerCase()
        .includes(q)
    ));
  }, [items, query]);

  return (
    <section className="grid">
      <article className="card">
        <h2>Benchmark</h2>
        <div className="filters">
          <select value={competitor} onChange={(e) => setCompetitor(e.target.value)}>{competitors.map((c) => <option key={c}>{c}</option>)}</select>
          <select value={role} onChange={(e) => setRole(e.target.value)}>{roles.map((r) => <option key={r}>{r}</option>)}</select>
          <select value={partnerType} onChange={(e) => setPartnerType(e.target.value)}>{partnerTypes.map((p) => <option key={p}>{p}</option>)}</select>
          <input placeholder="Search evidence text or metadata" value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
      </article>

      <article className="card">
        <div className="row-between">
          <h3>Comparison Table</h3>
          <span className="badge">{loading ? "Loading" : `${filtered.length} rows`}</span>
        </div>
        <table className="table">
          <thead>
            <tr>
              <th>Competitor</th>
              <th>Role</th>
              <th>Partner Type</th>
              <th>Journey</th>
              <th>Theme</th>
              <th>Importance</th>
              <th>Confidence</th>
              <th>Evidence</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((i) => (
              <tr key={i.id}>
                <td>{i.competitor}</td>
                <td>{i.role}</td>
                <td>{i.partner_type}</td>
                <td>{i.journey_stage}</td>
                <td>{i.theme}</td>
                <td>{i.importance_score.toFixed(2)}</td>
                <td>{i.confidence_score.toFixed(2)}</td>
                <td>{i.evidence_text.slice(0, 100)}...</td>
              </tr>
            ))}
          </tbody>
        </table>
      </article>
    </section>
  );
}
