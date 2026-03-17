"""
Script to ingest manually downloaded Apify datasets from data/manual/ directory.
"""
import asyncio
import json
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.ingestion import IngestionService
from app.schemas.common import IngestRequest


def load_json_file(file_path: Path) -> list:
    """Load JSON file and ensure it's a list."""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data if isinstance(data, list) else [data]


def determine_source_type(filename: str) -> tuple[str, str]:
    """Determine source name and type from filename."""
    filename_lower = filename.lower()
    
    if 'reddit' in filename_lower:
        return 'reddit_apify', 'community'
    elif 'linkedin' in filename_lower:
        return 'linkedin_apify', 'industry'
    elif 'youtube' in filename_lower:
        return 'youtube_apify', 'media'
    elif 'twitter' in filename_lower:
        return 'twitter_apify', 'community'
    elif 'google-search' in filename_lower:
        return 'google_search_apify', 'search'
    elif 'website-change' in filename_lower or 'monitor' in filename_lower:
        return 'website_monitor_apify', 'scrape'
    else:
        return 'apify_unknown', 'api'


def transform_reddit_item(item: dict) -> dict:
    """Transform Reddit Apify data to normalized format."""
    text = f"{item.get('title', '')}\n\n{item.get('body', '')}".strip()
    return {
        'title': item.get('title'),
        'text': text,
        'url': item.get('url') or item.get('canonical_url'),
        'author': item.get('author'),
        'score': item.get('score'),
        'subreddit': item.get('subreddit'),
        'created_utc': item.get('created_utc'),
        'num_comments': item.get('num_comments'),
    }


def transform_linkedin_item(item: dict) -> dict:
    """Transform LinkedIn Apify data to normalized format."""
    author_info = item.get('author', {})
    return {
        'title': f"LinkedIn post by {author_info.get('name', 'Unknown')}",
        'text': item.get('content', ''),
        'url': item.get('linkedinUrl'),
        'author': author_info.get('name'),
        'company': author_info.get('universalName'),
        'type': item.get('type'),
        'post_id': item.get('id'),
    }


def transform_youtube_item(item: dict) -> dict:
    """Transform YouTube Apify data to normalized format."""
    return {
        'title': item.get('title'),
        'text': item.get('description', item.get('title', '')),
        'url': item.get('url'),
        'channel': item.get('channelName'),
        'channel_url': item.get('channelUrl'),
        'views': item.get('viewCount'),
        'likes': item.get('likes'),
        'date': item.get('date'),
        'duration': item.get('duration'),
        'subscribers': item.get('numberOfSubscribers'),
    }


def transform_twitter_item(item: dict) -> dict:
    """Transform Twitter Apify data to normalized format."""
    return {
        'title': f"Tweet by @{item.get('username', 'Unknown')}",
        'text': item.get('text', ''),
        'url': item.get('url'),
        'author': item.get('username'),
        'created_at': item.get('created_at'),
        'retweets': item.get('retweet_count'),
        'likes': item.get('favorite_count'),
    }


def transform_google_search_item(item: dict) -> dict:
    """Transform Google Search Apify data to normalized format."""
    return {
        'title': item.get('title'),
        'text': item.get('description', ''),
        'url': item.get('url'),
        'query': item.get('searchQuery'),
    }


def transform_website_monitor_item(item: dict) -> dict:
    """Transform Website Monitor Apify data to normalized format."""
    return {
        'title': item.get('title', item.get('url', 'Unknown')),
        'text': item.get('text', item.get('content', '')),
        'url': item.get('url'),
        'changed': item.get('changed'),
        'detected_at': item.get('detectedAt'),
    }


def transform_item(item: dict, source_name: str) -> dict:
    """Transform item based on source type."""
    if 'reddit' in source_name:
        return transform_reddit_item(item)
    elif 'linkedin' in source_name:
        return transform_linkedin_item(item)
    elif 'youtube' in source_name:
        return transform_youtube_item(item)
    elif 'twitter' in source_name:
        return transform_twitter_item(item)
    elif 'google_search' in source_name:
        return transform_google_search_item(item)
    elif 'monitor' in source_name:
        return transform_website_monitor_item(item)
    else:
        # Generic fallback
        return {
            'title': item.get('title', str(item)[:100]),
            'text': item.get('text', item.get('description', str(item)[:500])),
            'url': item.get('url', item.get('sourceUrl')),
        }


async def ingest_dataset(file_path: Path, service: IngestionService, db: Session) -> dict:
    """Ingest a single dataset file."""
    print(f"\n{'='*80}")
    print(f"Processing: {file_path.name}")
    print(f"{'='*80}")
    
    try:
        # Load data
        items = load_json_file(file_path)
        print(f"Loaded {len(items)} items from file")
        
        # Determine source type
        source_name, source_type = determine_source_type(file_path.name)
        print(f"Source: {source_name} ({source_type})")
        
        # Transform items
        transformed_items = []
        for item in items:
            try:
                transformed = transform_item(item, source_name)
                if transformed.get('url') or transformed.get('text'):
                    transformed_items.append(transformed)
            except Exception as e:
                print(f"  ⚠️  Error transforming item: {e}")
                continue
        
        print(f"Transformed {len(transformed_items)} valid items")
        
        # Create ingestion request
        request = IngestRequest(
            source_name=source_name,
            source_type=source_type,
            source_url=None,
            payload={'items': transformed_items, 'dataset_file': file_path.name}
        )
        
        # Ingest through service
        result = await service.ingest(db, request)
        
        print(f"✅ Success! Ingested from {file_path.name}")
        return {
            'file': file_path.name,
            'status': 'success',
            'items': len(transformed_items),
            'result': result
        }
        
    except Exception as e:
        print(f"❌ Error processing {file_path.name}: {e}")
        return {
            'file': file_path.name,
            'status': 'error',
            'error': str(e)
        }


async def main():
    """Main function to process all datasets."""
    print("\n" + "="*80)
    print("APIFY DATASET INGESTION")
    print("="*80)
    
    # Setup
    data_dir = Path(__file__).parent.parent.parent / 'data' / 'manual'
    dataset_files = list(data_dir.glob('dataset_*.json'))
    
    if not dataset_files:
        print("❌ No dataset files found in data/manual/")
        print("   Looking for files matching: dataset_*.json")
        return
    
    print(f"\nFound {len(dataset_files)} dataset files:")
    for f in dataset_files:
        print(f"  - {f.name}")
    
    # Process each dataset
    db = SessionLocal()
    service = IngestionService()
    results = []
    
    try:
        for file_path in dataset_files:
            result = await ingest_dataset(file_path, service, db)
            results.append(result)
            await asyncio.sleep(0.5)  # Small delay between files
        
        # Summary
        print("\n" + "="*80)
        print("INGESTION SUMMARY")
        print("="*80)
        
        successful = sum(1 for r in results if r['status'] == 'success')
        failed = sum(1 for r in results if r['status'] == 'error')
        total_items = sum(r.get('items', 0) for r in results if r['status'] == 'success')
        
        print(f"\n✅ Successful: {successful}/{len(results)}")
        print(f"❌ Failed: {failed}/{len(results)}")
        print(f"📊 Total items ingested: {total_items}")
        
        if failed > 0:
            print("\n⚠️  Failed files:")
            for r in results:
                if r['status'] == 'error':
                    print(f"  - {r['file']}: {r['error']}")
        
        print("\n" + "="*80)
        print("✅ INGESTION COMPLETE!")
        print("="*80)
        print("\nNext steps:")
        print("  1. Run normalization: POST http://localhost:8000/normalize")
        print("  2. Run classification: POST http://localhost:8000/classify")
        print("  3. View results: GET http://localhost:8000/benchmark")
        print()
        
    finally:
        db.close()


if __name__ == '__main__':
    asyncio.run(main())
