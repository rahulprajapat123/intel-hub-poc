import { apiGetSafe } from "@/lib/api";
import { seededBenchmarkItems, seededThemes } from "@/lib/sample-data";
import { BenchmarkItem, ThemeCount } from "@/lib/types";

function sourceBreakdown(items: BenchmarkItem[]) {
  const counts = new Map<string, number>();
  for (const i of items) {
    let source = "unknown";
    if (i.source_url) {
      try {
        source = new URL(i.source_url).hostname.replace("www.", "");
      } catch {
        source = "unknown";
      }
    }
    counts.set(source, (counts.get(source) || 0) + 1);
  }
  return [...counts.entries()].map(([source, count]) => ({ source, count })).sort((a, b) => b.count - a.count);
}

export default async function SignalsPage() {
  const themes = await apiGetSafe<{ themes: ThemeCount[] }>("/signals", { themes: seededThemes });
  const benchmark = await apiGetSafe<{ items: BenchmarkItem[] }>("/benchmark", { items: seededBenchmarkItems });
  const sources = sourceBreakdown(benchmark.items).slice(0, 8);

  return (
    <section className="grid">
      <article className="card">
        <h2>Voice-of-Ecosystem Signals</h2>
        <p>Outside-in pain points, theme clusters, and source distribution.</p>
      </article>

      <article className="card">
        <h3>Theme Clusters</h3>
        <table className="table">
          <thead>
            <tr><th>Theme</th><th>Count</th></tr>
          </thead>
          <tbody>
            {themes.themes.map((t) => (
              <tr key={t.theme}>
                <td>{t.theme}</td>
                <td>{t.count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </article>

      <article className="card">
        <h3>Source Breakdown</h3>
        <table className="table">
          <thead>
            <tr><th>Source</th><th>Signals</th></tr>
          </thead>
          <tbody>
            {sources.map((s) => (
              <tr key={s.source}>
                <td>{s.source}</td>
                <td>{s.count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </article>
    </section>
  );
}
