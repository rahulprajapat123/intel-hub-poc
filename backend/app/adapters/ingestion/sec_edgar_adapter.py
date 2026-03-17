"""
SEC EDGAR Adapter
Fetches company filings and financial data from SEC EDGAR API
Public API - no authentication required, just proper User-Agent
"""
import asyncio
import json
from typing import Optional
import requests
from datetime import datetime

from app.core.config import settings
from app.adapters.ingestion.common import guess_competitor


class SECEdgarAdapter:
    """
    Adapter to fetch data from SEC EDGAR (Electronic Data Gathering, Analysis, and Retrieval system)
    
    SEC requires a User-Agent header with contact information.
    Reference: https://www.sec.gov/os/accessing-edgar-data
    """
    
    name = "sec_edgar"
    BASE_URL = "https://data.sec.gov"
    
    # Common tech company CIKs for competitive intelligence
    COMPANY_CIKS = {
        "intel": "0000050863",
        "amd": "0000002488",
        "nvidia": "0001045810",
        "qualcomm": "0000804328",
        "broadcom": "0001730168",
        "micron": "0000723125",
        "texas_instruments": "0000097476",
        "tsmc": "0001046179",
    }
    
    def __init__(self):
        self.headers = {
            "User-Agent": settings.sec_edgar_user_agent,
            "Accept": "application/json"
        }
    
    def _make_request(self, url: str) -> Optional[dict]:
        """Make request to SEC EDGAR API with proper headers"""
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"SEC EDGAR API error: {e}")
            return None
    
    async def get_company_submissions(self, cik: str) -> Optional[dict]:
        """Get all submissions for a company by CIK"""
        # Pad CIK to 10 digits
        cik_padded = cik.zfill(10)
        url = f"{self.BASE_URL}/submissions/CIK{cik_padded}.json"
        
        def _fetch():
            return self._make_request(url)
        
        return await asyncio.to_thread(_fetch)
    
    async def get_company_facts(self, cik: str) -> Optional[dict]:
        """Get XBRL company facts (financial data) by CIK"""
        cik_padded = cik.zfill(10)
        url = f"{self.BASE_URL}/api/xbrl/companyfacts/CIK{cik_padded}.json"
        
        def _fetch():
            return self._make_request(url)
        
        return await asyncio.to_thread(_fetch)
    
    async def ingest(self, payload: dict) -> list[dict]:
        """
        Ingest SEC EDGAR data
        
        Payload options:
        - cik: Company CIK number
        - ticker: Company ticker symbol (will be mapped to common competitors)
        - company: Company name (intel, amd, nvidia, qualcomm, etc.)
        - filing_type: Type of filing (10-K, 8-K, 10-Q, etc.)
        - limit: Number of recent filings to fetch (default: 10)
        """
        
        # Determine which company to fetch
        cik = payload.get("cik")
        company = payload.get("company", "").lower()
        ticker = payload.get("ticker", "").lower()
        
        if not cik:
            # Try to map from company name or ticker
            if company in self.COMPANY_CIKS:
                cik = self.COMPANY_CIKS[company]
            elif ticker in self.COMPANY_CIKS:
                cik = self.COMPANY_CIKS[ticker]
            else:
                return [{
                    "source_name": self.name,
                    "source_type": "regulatory",
                    "source_url": "https://www.sec.gov/edgar",
                    "evidence_text": "No CIK provided. Use 'cik', 'company' (intel/amd/nvidia/qualcomm), or 'ticker'.",
                    "raw": payload,
                }]
        
        # Fetch company submissions
        submissions = await self.get_company_submissions(cik)
        
        if not submissions:
            return [{
                "source_name": self.name,
                "source_type": "regulatory",
                "source_url": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}",
                "evidence_text": f"Could not fetch SEC EDGAR data for CIK {cik}. Check CIK validity or rate limits.",
                "raw": {"cik": cik, "error": "fetch_failed"},
            }]
        
        # Extract company info
        company_name = submissions.get("name", "Unknown Company")
        competitor_name = guess_competitor(company_name) or company_name
        
        # Get recent filings
        recent_filings = submissions.get("filings", {}).get("recent", {})
        filing_types = recent_filings.get("form", [])
        filing_dates = recent_filings.get("filingDate", [])
        accession_numbers = recent_filings.get("accessionNumber", [])
        primary_docs = recent_filings.get("primaryDocument", [])
        descriptions = recent_filings.get("primaryDocDescription", [])
        
        # Filter by filing type if specified
        target_filing_type = payload.get("filing_type", "").upper()
        limit = int(payload.get("limit", 10))
        
        records = []
        count = 0
        
        for i in range(len(filing_types)):
            if count >= limit:
                break
            
            form_type = filing_types[i]
            
            # Filter by filing type if specified
            if target_filing_type and form_type != target_filing_type:
                continue
            
            filing_date = filing_dates[i]
            accession = accession_numbers[i].replace("-", "")
            doc_name = primary_docs[i] if i < len(primary_docs) else ""
            description = descriptions[i] if i < len(descriptions) else form_type
            
            # Construct filing URL
            filing_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{doc_name}"
            browse_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={form_type}&dateb=&owner=exclude&count=100"
            
            # Create evidence text
            evidence_text = f"{company_name} filed {form_type} on {filing_date}. "
            
            # Add context based on filing type
            if form_type == "10-K":
                evidence_text += "Annual report with comprehensive business overview, financials, and risk factors. "
            elif form_type == "10-Q":
                evidence_text += "Quarterly report with financial updates. "
            elif form_type == "8-K":
                evidence_text += "Current report disclosing material events or corporate changes. "
            elif form_type == "DEF 14A":
                evidence_text += "Proxy statement with executive compensation and governance details. "
            elif form_type == "S-1":
                evidence_text += "Registration statement for new securities. "
            
            evidence_text += f"Filing: {description}"
            
            records.append({
                "source_name": self.name,
                "source_type": "regulatory",
                "source_url": browse_url,
                "title": f"{company_name} - {form_type} Filed {filing_date}",
                "competitor": competitor_name,
                "organization_name": company_name,
                "signal_type": "regulatory filing",
                "evidence_text": evidence_text,
                "summary": f"{form_type} filing from {company_name} on {filing_date}",
                "tags": ["sec-edgar", form_type.lower(), "regulatory", "public-filing"],
                "raw": {
                    "cik": cik,
                    "form_type": form_type,
                    "filing_date": filing_date,
                    "accession_number": accession_numbers[i],
                    "filing_url": filing_url,
                    "document": doc_name,
                },
            })
            
            count += 1
        
        if not records:
            # No filings matched criteria
            records.append({
                "source_name": self.name,
                "source_type": "regulatory",
                "source_url": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}",
                "title": f"{company_name} - SEC Filings",
                "competitor": competitor_name,
                "evidence_text": f"No recent {target_filing_type or 'filings'} found for {company_name} in SEC EDGAR.",
                "summary": f"SEC EDGAR query for {company_name}",
                "tags": ["sec-edgar", "no-results"],
                "raw": {"cik": cik, "company": company_name},
            })
        
        return records


# Helper function to get all tech competitor filings
async def ingest_all_tech_competitors(filing_type: str = None, limit: int = 5) -> list[dict]:
    """
    Convenience function to fetch recent filings from all major tech competitors
    """
    adapter = SECEdgarAdapter()
    all_records = []
    
    companies = ["intel", "amd", "nvidia", "qualcomm"]
    
    for company in companies:
        payload = {
            "company": company,
            "filing_type": filing_type,
            "limit": limit
        }
        records = await adapter.ingest(payload)
        all_records.extend(records)
    
    return all_records
