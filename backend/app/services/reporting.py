from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.entities import NormalizedRecord, Report


def generate_benchmark_report(db: Session) -> Report:
    records = db.query(NormalizedRecord).order_by(desc(NormalizedRecord.importance_score)).limit(20).all()
    lines = ["# Benchmark Summary", "", "| Competitor | Theme | Importance | Evidence |", "|---|---|---:|---|"]
    csv_lines = ["competitor,theme,importance,evidence"]
    for r in records:
        safe_text = r.evidence_text[:120].replace('"', "'")
        lines.append(f"| {r.competitor} | {r.theme or ''} | {r.importance_score:.2f} | {r.evidence_text[:80].replace('|','/')} |")
        csv_lines.append(f'"{r.competitor}","{r.theme or ""}",{r.importance_score:.2f},"{safe_text}"')

    report = Report(
        report_type="benchmark",
        title="Benchmark Summary",
        content_markdown="\n".join(lines),
        content_csv="\n".join(csv_lines),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
