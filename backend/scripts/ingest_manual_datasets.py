"""
Simple script to ingest Apify datasets from data/manual/
Run this inside the Docker container: docker-compose exec backend python scripts/ingest_manual_datasets.py
"""
import asyncio
import json
from pathlib import Path
import sys

# Add parent to path
sys.path.insert(0, '/app')

from app.db.session import SessionLocal
from app.services.ingestion import IngestionService
from app.schemas.common import IngestRequest


async def process_datasets():
    data_dir = Path('/data/manual')
    dataset_files = list(data_dir.glob('dataset_*.json'))
    
    if not dataset_files:
        print("No dataset files found in /data/manual/")
        return
    
    print(f"\nFound {len(dataset_files)} dataset files\n")
    
    db = SessionLocal()
    service = IngestionService()
    
    total_items = 0
    
    for file_path in dataset_files:
        print(f"Processing: {file_path.name}")
        
        try:
            # Load JSON
            with open(file_path, 'r', encoding='utf-8') as f:
                items = json.load(f)
            
            if not isinstance(items, list):
                items = [items]
            
            # Determine source
            filename = file_path.name.lower()
            if 'reddit' in filename:
                source_name, source_type = 'reddit_apify', 'community'
            elif 'linkedin' in filename:
                source_name, source_type = 'linkedin_apify', 'industry'
            elif 'youtube' in filename:
                source_name, source_type = 'youtube_apify', 'media'
            elif 'twitter' in filename:
                source_name, source_type = 'twitter_apify', 'community'
            elif 'google' in filename:
                source_name, source_type = 'google_search_apify', 'search'
            else:
                source_name, source_type = 'apify_manual', 'api'
            
            # Transform items
            transformed = []
            for item in items[:200]:  # Limit to 200 items per file for now
                try:
                    # Extract text content
                    if 'reddit' in filename:
                        text = f"{item.get('title', '')}\n\n{item.get('body', '')}".strip()
                        url = item.get('url') or item.get('canonical_url')
                    elif 'linkedin' in filename:
                        text = item.get('content', '')
                        url = item.get('linkedinUrl')
                    elif 'youtube' in filename:
                        if not item.get('title'):
                            continue
                        text = item.get('description', item.get('title', ''))
                        url = item.get('url')
                    elif 'twitter' in filename:
                        text = item.get('text', '')
                        url = item.get('url')
                    elif 'google' in filename:
                        text = item.get('description', '')
                        url = item.get('url')
                    else:
                        text = item.get('text', item.get('description', ''))
                        url = item.get('url')
                    
                    if text and len(text) > 20:
                        transformed.append({
                            'text': text,
                            'url': url,
                            'title': item.get('title'),
                        })
                except Exception as e:
                    continue
            
            if not transformed:
                print(f"  ⚠️  No valid items found, skipping\n")
                continue
            
            # Create request
            request = IngestRequest(
                source_name=source_name,
                source_type=source_type,
                payload={'items': transformed}
            )
            
            # Ingest
            result = await service.ingest(db, request)
            print(f"  ✅ Ingested {len(transformed)} items\n")
            total_items += len(transformed)
            
        except Exception as e:
            print(f"  ❌ Error: {e}\n")
            continue
    
    db.close()
    print(f"\n✅ Total items ingested: {total_items}")
    print("\nNext steps:")
    print("  1. Normalize: POST http://localhost:8000/normalize")
    print("  2. Classify: POST http://localhost:8000/classify")
    print("  3. View: GET http://localhost:8000/benchmark\n")


if __name__ == '__main__':
    asyncio.run(process_datasets())
