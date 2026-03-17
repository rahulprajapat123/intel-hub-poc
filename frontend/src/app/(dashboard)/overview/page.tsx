import { apiGetSafe } from "@/lib/api";
import { seededBenchmarkItems, seededChanges, seededOpportunities, seededThemes } from "@/lib/sample-data";
import { BenchmarkItem, ChangeItem, Opportunity, ThemeCount } from "@/lib/types";

function topCompetitor(items: BenchmarkItem[]): string {
  const counts = new Map<string, number>();
  for (const item of items) {
    counts.set(item.competitor, (counts.get(item.competitor) || 0) + 1);
  }
  let best = "n/a";
  let max = -1;
  for (const [k, v] of counts.entries()) {
    if (v > max) {
      max = v;
      best = k;
    }
  }
  return best;
}

export default async function OverviewPage() {
  const benchmark = await apiGetSafe<{ items: BenchmarkItem[] }>("/benchmark", { items: seededBenchmarkItems });
  const signals = await apiGetSafe<{ themes: ThemeCount[] }>("/signals", { themes: seededThemes });
  const changes = await apiGetSafe<{ items: ChangeItem[] }>("/changes", { items: seededChanges });
  const opportunities = await apiGetSafe<{ opportunities: Opportunity[] }>("/reports/opportunities", { opportunities: seededOpportunities });

  const topSignals = benchmark.items.slice(0, 5);
  const topOps = opportunities.opportunities.slice(0, 3);

  return (
    <div className="grid">
      <section className="grid grid-3">
        <article className="card stat">
          <h3>Total Signals</h3>
          <div className="metric">{benchmark.items.length}</div>
          <p>Normalized evidence records available</p>
        </article>
        <article className="card stat">
          <h3>Top Competitor Activity</h3>
          <div className="metric">{topCompetitor(benchmark.items)}</div>
          <p>Most frequently observed in current signal set</p>
        </article>
        <article className="card stat">
          <h3>Radar Events</h3>
          <div className="metric">{changes.items.length}</div>
          <p>Recent detected competitor changes</p>
        </article>
      </section>

      <section className="card">
        <h2>Top Opportunities</h2>
        <div className="grid">
          {topOps.map((op) => (
            <article key={op.title} className="card nested">
              <div className="row-between">
                <strong>{op.title}</strong>
                <span className="badge">{op.priority_score.toFixed(2)}</span>
              </div>
              <p>{op.why_now}</p>
              <small>{op.expected_partner_impact}</small>
            </article>
          ))}
        </div>
      </section>

      <section className="card">
        <h2>Latest Signals</h2>
        <table className="table">
          <thead>
            <tr>
              <th>Competitor</th>
              <th>Theme</th>
              <th>Journey Stage</th>
              <th>Importance</th>
              <th>Evidence</th>
            </tr>
          </thead>
          <tbody>
            {topSignals.map((s) => (
              <tr key={s.id}>
                <td>{s.competitor}</td>
                <td>{s.theme}</td>
                <td>{s.journey_stage}</td>
                <td>{s.importance_score.toFixed(2)}</td>
                <td>{s.evidence_text.slice(0, 95)}...</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card">
        <h2>Signal Theme Distribution</h2>
        <div className="grid grid-3">
          {signals.themes.slice(0, 6).map((t) => (
            <article className="card nested" key={t.theme}>
              <strong>{t.theme}</strong>
              <div className="metric small">{t.count}</div>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
