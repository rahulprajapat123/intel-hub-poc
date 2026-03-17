# Intel Partner Experience Hub - System Flow Explanation

## 📊 **System Architecture Overview**

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES (Your Datasets)                     │
├─────────────────────────────────────────────────────────────────────────┤
│  • Reddit (1800 posts) → r/hardware, r/sysadmin, etc.                  │
│  • Twitter (200 tweets) → Tech discussions                              │
│  • LinkedIn (74 posts) → Company updates from Intel, AMD, Nvidia        │
│  • YouTube (110 videos) → Dell, HPE, Supermicro channels               │
│  • Google Search → Competitor partner program pages                     │
│  • Manual imports → CRN news, industry reports                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│              STAGE 1: INGESTION (What You Just Did!)                    │
├─────────────────────────────────────────────────────────────────────────┤
│  File: backend/app/services/ingestion.py                               │
│  • Receives your Apify JSON datasets via API                            │
│  • ApifyAdapter extracts: title, text, url from each item               │
│  • Creates RawSource record in PostgreSQL database                      │
│  • Saves JSON snapshot to disk: /data/raw/reddit_apify/timestamp.json  │
│  • Returns 583 raw records from your datasets                           │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│         STAGE 2: NORMALIZATION (Automatic during ingestion)             │
├─────────────────────────────────────────────────────────────────────────┤
│  File: backend/app/services/normalizer.py                              │
│  • Each raw item → transformed to NormalizedRecord                      │
│  • Basic competitor detection (searches for "intel", "amd", "nvidia")  │
│  • Assigns default values:                                              │
│    - partner_type: "Large OEM"                                          │
│    - role: "Product / Business Lead"                                    │
│    - journey_stage: "evaluate"                                          │
│    - theme: "program clarity"                                           │
│    - evidence_strength: "medium"                                        │
│  • Calculates basic importance_score & confidence_score                 │
│  • Stores in normalized_records table                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│      STAGE 3: AI CLASSIFICATION (Uses OpenAI API - Optional)            │
├─────────────────────────────────────────────────────────────────────────┤
│  File: backend/app/services/classifier.py                              │
│  Triggered by: POST /classify                                           │
│                                                                          │
│  🤖 OPENAI API CALL #1: Evidence Tagging                               │
│  ────────────────────────────────────────────                           │
│  Input: record.evidence_text (Reddit post, tweet, etc.)                 │
│  Prompt: backend/app/prompts/evidence_tagging.md                       │
│                                                                          │
│  System Prompt:                                                          │
│    "You are an intelligence tagging engine. Tag evidence into JSON."    │
│                                                                          │
│  What OpenAI Analyzes:                                                  │
│    1. Which competitor is mentioned? (Intel/AMD/Nvidia/Qualcomm)       │
│    2. What type of partner? (OEM/ISV/SI/VAR)                           │
│    3. What role is speaking? (Developer/Sales/Executive)                │
│    4. What journey stage? (evaluate/onboard/certify/support)           │
│    5. What theme? (technical enablement/admin burden/pricing)          │
│    6. Signal type? (complaint/praise/announcement/friction)             │
│    7. Evidence strength? (high/medium/weak)                             │
│    8. Implications for Intel? (what should Intel do?)                   │
│                                                                          │
│  API Call:                                                               │
│    POST https://api.openai.com/v1/chat/completions                     │
│    Headers: Authorization: Bearer YOUR_OPENAI_API_KEY                   │
│    Body: {                                                               │
│      "model": "gpt-4.1-mini",                                           │
│      "temperature": 0.1,                                                 │
│      "response_format": {"type": "json_object"},                        │
│      "messages": [                                                       │
│        {"role": "system", "content": "evidence_tagging prompt"},       │
│        {"role": "user", "content": "Reddit post text here..."}         │
│      ]                                                                   │
│    }                                                                     │
│                                                                          │
│  OpenAI Response:                                                        │
│    {                                                                     │
│      "competitor": "AMD",                                               │
│      "partner_type": "ISV",                                             │
│      "role": "Developer",                                               │
│      "journey_stage": "learn / certify",                                │
│      "theme": "technical enablement",                                   │
│      "signal_type": "community praise",                                 │
│      "evidence_strength": "high",                                       │
│      "summary": "AMD's SDK documentation is clearer than Intel's",     │
│      "implication_for_intel": "Improve SDK docs clarity"               │
│    }                                                                     │
│                                                                          │
│  • Updates NormalizedRecord with AI classifications                     │
│  • Recalculates importance_score based on AI-detected attributes        │
│  • Costs: ~$0.0001-0.0003 per record (gpt-4.1-mini is cheap!)         │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│        STAGE 4: ANALYSIS MODULES (Use OpenAI for deeper insights)       │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  🤖 OPENAI API CALL #2: Persona Simulation                             │
│  ────────────────────────────────────────────────────────                │
│  File: backend/app/services/persona.py                                 │
│  Triggered by: POST /persona/ask                                        │
│                                                                          │
│  Process:                                                                │
│    1. User asks: "As an OEM architect, where is Intel behind Nvidia?"  │
│    2. System searches NormalizedRecords for relevant evidence           │
│       - Filters by role="Architect", partner_type="OEM"                │
│       - Ranks by keyword match + importance_score                       │
│       - Selects top 8 most relevant records                             │
│    3. Packages evidence + question → OpenAI                             │
│    4. OpenAI acts as the persona using only provided evidence           │
│    5. Returns grounded answer with citations                            │
│                                                                          │
│  Prompt: backend/app/prompts/persona_simulation.md                     │
│  API Cost: ~$0.001-0.003 per question                                  │
│                                                                          │
│  ────────────────────────────────────────────                           │
│  🤖 OPENAI API CALL #3: Change Significance                            │
│  ────────────────────────────────────────────                           │
│  File: backend/app/services/change_significance.py                     │
│  Triggered by: POST /radar/run                                          │
│                                                                          │
│  Process:                                                                │
│    • Detects website/portal changes (Wayback Machine data)             │
│    • OpenAI scores: How significant is this change for partners?       │
│    • Returns: 0-1 score + reasoning + Intel implications               │
│                                                                          │
│  ────────────────────────────────────────────                           │
│  🤖 OPENAI API CALL #4: Opportunity Ranking                            │
│  ────────────────────────────────────────────                           │
│  File: backend/app/services/opportunity.py                             │
│  Triggered by: POST /reports/opportunities                              │
│                                                                          │
│  Process:                                                                │
│    • Identifies high-importance friction points from data               │
│    • OpenAI ranks: Which should Intel prioritize?                       │
│    • Returns: Ordered list with impact/effort/confidence scores         │
│                                                                          │
│  ────────────────────────────────────────────                           │
│  🤖 OPENAI API CALL #5: Journey Friction Detection                     │
│  ────────────────────────────────────────────                           │
│  File: backend/app/services/journey.py                                 │
│  Triggered by: POST /journey/run                                        │
│                                                                          │
│  Process:                                                                │
│    • Groups records by journey_stage (onboard, certify, support, etc.) │
│    • OpenAI identifies friction patterns at each stage                  │
│    • Compares Intel vs competitors across journey stages               │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│              STAGE 5: REPORTING & VISUALIZATION                          │
├─────────────────────────────────────────────────────────────────────────┤
│  File: backend/app/services/reporting.py                               │
│  Endpoints:                                                              │
│    • GET /benchmark → Compare Intel vs AMD/Nvidia across metrics       │
│    • GET /reports/latest/markdown → Weekly digest in Markdown          │
│    • GET /reports/latest/csv → Export to CSV for analysis              │
│    • GET /reports/opportunities → Prioritized improvement list          │
│                                                                          │
│  Frontend Dashboard (Next.js):                                           │
│    • http://localhost:3000/overview → KPI summary                      │
│    • http://localhost:3000/benchmark → Competitor comparison charts     │
│    • http://localhost:3000/personas → Ask persona questions            │
│    • http://localhost:3000/journey → Journey stage heatmaps            │
│    • http://localhost:3000/radar → Recent changes timeline             │
│    • http://localhost:3000/signals → Browse all evidence records       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 💾 **Database Tables & Data Flow**

```
PostgreSQL Database: intel_hub
├── raw_sources (583 records from your ingestion)
│   ├── id, source_name (reddit_apify, twitter_apify, etc.)
│   ├── source_type (community, industry, media)
│   ├── raw_payload (original JSON from Apify)
│   └── captured_at (timestamp)
│
├── normalized_records (Main analysis table: 19 records currently)
│   ├── Evidence fields: title, evidence_text, source_url
│   ├── Classification: competitor, partner_type, role, journey_stage
│   ├── Analysis: theme, signal_type, evidence_strength
│   ├── Scores: importance_score (0-1), confidence_score (0-1)
│   └── Metadata: tags, implication_for_intel
│
├── change_events (Wayback/monitor diffs)
│   ├── change_summary, significance_score
│   └── detected_at
│
├── persona_queries (User Q&A history)
│   ├── persona, question, answer
│   └── evidence_ids (citations)
│
└── reports (Generated insights)
    ├── report_type, title, content_markdown
    └── created_at
```

---

## 🔄 **How Your Datasets Are Currently Used**

1. **Reddit Posts (199 items)**  
   - Extracting community complaints/praise about partner programs
   - Detecting friction points in certification, support, incentives
   - Example: "Intel's partner portal is confusing" → theme: "portal UX"

2. **Twitter Posts (200 items)**  
   - Real-time signals about partner sentiment
   - Competitive announcements and reactions
   - Example: "Just enrolled in AMD partner program, so easy!" → signal

3. **LinkedIn Posts (74 items)**  
   - Official company communications from Intel/AMD/Nvidia
   - Partner program updates and changes
   - Example: Intel posts new SDK → creates ChangeEvent

4. **YouTube Videos (110 items)**  
   - Partner tutorial availability (Dell, HPE using which chips)
   - Technical enablement quality comparison
   - Example: More AMD tutorials than Intel → theme: "technical enablement"

---

## 💰 **OpenAI API Usage & Costs**

**Current Configuration:**
```env
OPENAI_API_KEY=<OPENAI_API_KEY> (your key in .env)
OPENAI_MODEL=gpt-4.1-mini
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_TIMEOUT_SECONDS=45
```

**Cost Estimate for Your 583 Records:**

| Operation | Records | API Calls | Cost per Call | Total Cost |
|-----------|---------|-----------|---------------|------------|
| Classification | 583 | 583 | $0.0002 | ~$0.12 |
| Persona Q&A | 10 questions | 10 | $0.002 | ~$0.02 |
| Change Analysis | 5 changes | 5 | $0.001 | ~$0.005 |
| Opportunity Ranking | 1 report | 1 | $0.005 | ~$0.005 |
| **TOTAL** | | **599** | | **~$0.15** |

**Very cheap!** gpt-4.1-mini is optimized for structured tasks.

---

## 🚀 **Next Steps to Activate Full AI Pipeline**

### 1. Run Classification on Your 583 Records

```powershell
# Classify all records (will call OpenAI API 583 times)
Invoke-WebRequest -Uri "http://localhost:8000/classify" `
    -Method POST `
    -Body '{}' `
    -ContentType "application/json" `
    -UseBasicParsing
```

This will:
- Send each Reddit post/tweet/LinkedIn post to OpenAI
- Get back structured classifications
- Update database with AI-detected themes, roles, implications
- Cost: ~$0.12 total

### 2. Test Persona Simulation

```powershell
$body = @{
    persona = "ISV Developer"
    question = "Where is Intel behind AMD in technical documentation?"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/persona/ask" `
    -Method POST `
    -Body $body `
    -ContentType "application/json" `
    -UseBasicParsing
```

### 3. Generate Reports

```powershell
# Weekly benchmark report
Invoke-WebRequest -Uri "http://localhost:8000/reports/latest/markdown" `
    -UseBasicParsing | Select-Object -ExpandProperty Content

# Opportunity ranking
Invoke-WebRequest -Uri "http://localhost:8000/reports/opportunities" `
    -UseBasicParsing
```

### 4. View in Dashboard

Open http://localhost:3000 and explore:
- Real data from your 583 Apify records
- AI-powered insights
- Interactive charts and filters

---

## 🎯 **Summary: How It All Works Together**

1. **You downloaded datasets from Apify** → 7 JSON files in data/manual/
2. **Ingestion script loaded them** → 583 raw records in database + disk
3. **Normalization auto-ran** → Basic competitor detection, default fields
4. **Classification (not yet run)** → Will call OpenAI to deeply analyze each record
5. **Analysis modules (on-demand)** → Persona Q&A, change detection, journey mapping
6. **Frontend displays everything** → Visual dashboard with charts and insights

**The system is modular:**
- Works without OpenAI (uses defaults)
- Works with OpenAI (gets deep insights)
- You control when AI is invoked (cost optimization)
- All data persists in PostgreSQL for future analysis

**You're now ready to run the AI pipeline on your real partner intelligence data!** 🚀
