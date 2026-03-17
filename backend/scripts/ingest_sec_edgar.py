"""
Script to fetch SEC EDGAR filings for tech competitors
Run inside Docker: docker compose exec backend python scripts/ingest_sec_edgar.py
Or make API calls to: POST http://localhost:8000/ingest/source
"""
import asyncio
import sys

sys.path.insert(0, '/app')

from app.db.session import SessionLocal
from app.services.ingestion import IngestionService
from app.schemas.common import IngestRequest


async def fetch_competitor_filings():
    """Fetch recent SEC filings for Intel, AMD, Nvidia, and Qualcomm"""
    
    db = SessionLocal()
    service = IngestionService()
    
    # Companies to track
    competitors = [
        {"company": "intel", "name": "Intel Corporation"},
        {"company": "amd", "name": "AMD"},
        {"company": "nvidia", "name": "Nvidia"},
        {"company": "qualcomm", "name": "Qualcomm"},
    ]
    
    # Filing types to track
    # 10-K: Annual report
    # 10-Q: Quarterly report
    # 8-K: Current report (major events)
    # DEF 14A: Proxy statement
    filing_types = ["10-K", "10-Q", "8-K"]
    
    total_ingested = 0
    
    print("\n" + "="*70)
    print("SEC EDGAR Data Ingestion")
    print("="*70 + "\n")
    
    for competitor in competitors:
        print(f"\n📊 Fetching filings for {competitor['name']}...")
        
        for filing_type in filing_types:
            print(f"  → {filing_type} filings...")
            
            try:
                # Create ingestion request
                request = IngestRequest(
                    source_name="sec_edgar",
                    source_type="regulatory",
                    source_url=f"https://www.sec.gov/cgi-bin/browse-edgar?company={competitor['company']}",
                    payload={
                        "company": competitor["company"],
                        "filing_type": filing_type,
                        "limit": 5,  # Fetch last 5 filings of each type
                    }
                )
                
                # Ingest data
                result = await service.ingest(db, request)
                count = result.get("records_created", 0)
                total_ingested += count
                
                if count > 0:
                    print(f"    ✅ Ingested {count} {filing_type} filing(s)")
                else:
                    print(f"    ⚠️  No recent {filing_type} filings found")
                
            except Exception as e:
                print(f"    ❌ Error: {e}")
    
    db.close()
    
    print("\n" + "="*70)
    print(f"✅ Total records ingested: {total_ingested}")
    print("="*70 + "\n")
    
    print("Next steps:")
    print("  1. Normalize: POST http://localhost:8000/normalize")
    print("  2. View data: GET http://localhost:8000/benchmark")
    print("  3. Check changes: GET http://localhost:8000/changes")
    print()


async def fetch_specific_company(company: str, filing_type: str = None, limit: int = 10):
    """Fetch filings for a specific company"""
    
    db = SessionLocal()
    service = IngestionService()
    
    print(f"\n📊 Fetching SEC filings for: {company.upper()}")
    if filing_type:
        print(f"   Filing type: {filing_type}")
    print(f"   Limit: {limit}\n")
    
    try:
        request = IngestRequest(
            source_name="sec_edgar",
            source_type="regulatory",
            payload={
                "company": company.lower(),
                "filing_type": filing_type.upper() if filing_type else None,
                "limit": limit,
            }
        )
        
        result = await service.ingest(db, request)
        count = result.get("records_created", 0)
        
        print(f"✅ Ingested {count} filing(s)\n")
        
    except Exception as e:
        print(f"❌ Error: {e}\n")
    
    db.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Specific company mode
        company = sys.argv[1]
        filing_type = sys.argv[2] if len(sys.argv) > 2 else None
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        
        asyncio.run(fetch_specific_company(company, filing_type, limit))
    else:
        # Fetch all competitors
        asyncio.run(fetch_competitor_filings())
