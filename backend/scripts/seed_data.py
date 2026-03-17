from datetime import datetime
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.entities import NormalizedRecord
from app.services.scoring import score_confidence, score_importance

SEED = [
    {
        "source_name": "crn",
        "source_type": "news",
        "source_url": "https://www.crn.com/example",
        "competitor": "Nvidia",
        "partner_type": "ISV",
        "role": "Developer",
        "journey_stage": "learn / certify",
        "theme": "technical enablement",
        "signal_type": "explicit announcement",
        "evidence_text": "Nvidia announced updated partner technical enablement track with faster certification paths.",
    },
    {
        "source_name": "reddit_praw",
        "source_type": "community",
        "source_url": "https://reddit.com/r/hardware",
        "competitor": "Intel",
        "partner_type": "Large OEM",
        "role": "Admin / Operations",
        "journey_stage": "claim incentives",
        "theme": "admin burden",
        "signal_type": "community complaint",
        "evidence_text": "Partners mention incentive claim workflow complexity and inconsistent requirements.",
    },
    {
        "source_name": "wayback",
        "source_type": "historical",
        "source_url": "https://web.archive.org",
        "competitor": "AMD",
        "partner_type": "SI",
        "role": "Sales",
        "journey_stage": "co-sell / co-market",
        "theme": "co-marketing",
        "signal_type": "historical change",
        "evidence_text": "AMD partner portal refreshed campaign asset discoverability and incentive visibility.",
    },
]


def run() -> None:
    db: Session = SessionLocal()
    for item in SEED:
        rec = NormalizedRecord(
            **item,
            captured_at=datetime.utcnow(),
            evidence_strength="medium",
            summary=item["evidence_text"],
            tags=["seed"],
            implication_for_intel="Prioritize low-friction partner workflows and guided enablement.",
        )
        rec.importance_score = score_importance(
            frequency=1,
            corroborating_sources=2,
            evidence_strength_level="medium",
            captured_at=rec.captured_at,
            role=rec.role,
        )
        rec.confidence_score = score_confidence(corroborating_sources=2, evidence_strength_level="medium")
        db.add(rec)
    db.commit()
    db.close()


if __name__ == "__main__":
    run()
    print("Seeded normalized_records.")
