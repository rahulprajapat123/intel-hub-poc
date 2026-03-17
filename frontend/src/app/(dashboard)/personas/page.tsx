"use client";

import { useMemo, useState } from "react";
import { apiPostSafe } from "@/lib/api";
import { seededBenchmarkItems } from "@/lib/sample-data";

type PersonaResponse = {
  answer: string;
  citations?: string[];
  ideal_state_needs?: string[];
  intel_implications?: string[];
  evidence?: Array<{ evidence_id: string; evidence: string; source?: string; competitor?: string }>;
};

export default function PersonasPage() {
  const [persona, setPersona] = useState("Dell-like OEM product lead");
  const [question, setQuestion] = useState("What should Intel improve first in onboarding?");
  const [result, setResult] = useState<PersonaResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const fallbackEvidence = useMemo(
    () => seededBenchmarkItems.slice(0, 3).map((x) => ({ evidence_id: x.id, evidence: x.evidence_text, competitor: x.competitor })),
    [],
  );

  async function ask() {
    setLoading(true);
    const fallback: PersonaResponse = {
      answer: `As ${persona}, I would prioritize simplifying onboarding handoffs and incentive workflow clarity for faster partner activation.`,
      citations: fallbackEvidence.map((x) => x.evidence_id),
      ideal_state_needs: ["Clear enablement pathways", "Faster support response", "Lower admin burden"],
      intel_implications: ["Simplify enrollment", "Improve role-based portal guidance"],
      evidence: fallbackEvidence,
    };

    const res = await apiPostSafe<PersonaResponse>("/persona/ask", { persona, question }, fallback);
    setResult(res);
    setLoading(false);
  }

  return (
    <section className="grid">
      <article className="card">
        <h2>Persona Simulator</h2>
        <div className="grid">
          <select value={persona} onChange={(e) => setPersona(e.target.value)}>
            <option>Dell-like OEM product lead</option>
            <option>OEM architect</option>
            <option>partner marketer</option>
            <option>partner seller</option>
            <option>admin / operations</option>
            <option>developer</option>
          </select>
          <textarea value={question} onChange={(e) => setQuestion(e.target.value)} rows={4} />
          <button onClick={ask} disabled={loading}>{loading ? "Running..." : "Ask Persona"}</button>
        </div>
      </article>

      {result && (
        <>
          <article className="card">
            <h3>Grounded Answer</h3>
            <p>{result.answer}</p>
          </article>

          <article className="card">
            <h3>Ideal-State Needs</h3>
            <ul>
              {(result.ideal_state_needs || []).map((n) => <li key={n}>{n}</li>)}
            </ul>
            <h3>Implications for Intel</h3>
            <ul>
              {(result.intel_implications || []).map((n) => <li key={n}>{n}</li>)}
            </ul>
          </article>

          <article className="card">
            <h3>Evidence Used</h3>
            <table className="table">
              <thead>
                <tr><th>ID</th><th>Competitor</th><th>Snippet</th></tr>
              </thead>
              <tbody>
                {(result.evidence || []).map((e) => (
                  <tr key={e.evidence_id}>
                    <td>{e.evidence_id}</td>
                    <td>{e.competitor || "n/a"}</td>
                    <td>{e.evidence?.slice(0, 120)}...</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </article>
        </>
      )}
    </section>
  );
}
