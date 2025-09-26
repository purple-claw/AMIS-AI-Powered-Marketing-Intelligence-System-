# AMIS (AI Powered Marketing Intelligence System)

> **A comprehensive, intelligent pipeline that transforms raw app market data into actionable business insights**  
> Engineered where data science meets artificial intelligence to create meaningful market intelligence.

---

## What Makes This System Special?

Imagine having a crystal ball that could analyze thousands of mobile applications across both Android and iOS platforms, uncovering hidden patterns and market opportunities that would take human analysts weeks to discover. That's exactly what AMIS delivers.

**AMIS is more than just a data processing tool** — it's an intelligent system that thinks like a market analyst, processes information like a data scientist, and communicates insights like a seasoned business consultant. By combining the power of modern AI with rigorous statistical validation, we've created a system that doesn't just crunch numbers, but actually understands what those numbers mean for your business.

**Why you'll love working with AMIS:**
- **Intelligent Data Fusion**: Seamlessly combines Google Play Store data with Apple App Store information, creating a unified view of the mobile app ecosystem
- **AI-Powered Insights**: Uses advanced language models to generate human-readable, actionable insights that go beyond simple statistics  
- **Statistical Confidence**: Every insight comes with a confidence score based on Cohen's d effect size analysis — no more guessing whether findings are statistically significant
- **End-to-End Automation**: From raw CSV files to executive-ready reports and interactive dashboards, the entire pipeline runs with minimal human intervention
- **Real Business Applications**: Extends beyond app analysis to D2C eCommerce, providing funnel analysis, SEO optimization recommendations, and AI-generated marketing copy

---

## Project Structure

```bash
.
├── app.py                          # Streamlit dashboard (Phase 4)
├── appStore_api.py                 # Full App Store API integration (Phase 2)
├── google_playStore.py             # Google Play cleaning (Phase 1)
├── openai_insights.py              # LLM insight generation (Phase 3)
├── generate_report.py              # Auto-report generator (Phase 4)
├── phase5_d2c.py                   # D2C funnel + SEO + creative copy (Phase 5)
│
├── data/
│   ├── raw/
│   │   ├── googleplaystore.csv                 # From Kaggle
│   │   └── Kasparro_Phase5_D2C_Synthetic_Dataset.xlsx  # Provided
│   └── processed/
│       ├── processed_play_store.csv
│       ├── unified_app_store.json
│       └── transformation_log_*.log
│
├── outputs/
│   ├── insights.json               # Cross-platform insights (Phase 3)
│   ├── report.md                   # Executive summary (Phase 4)
│   ├── d2c_insights.json           # Funnel + SEO metrics (Phase 5)
│   └── d2c_creative_outputs.txt    # AI-generated ad/SEO/PDP copy (Phase 5)
│
├── templates/
│   └── report_template.md.j2       # Jinja2 template for reports
│
├── requirements.txt                # All dependencies
└── README.md                       # You are here!
```

---

## Getting Started: Your Journey to AI-Powered Market Intelligence

Setting up AMIS is designed to be as smooth as possible. Think of this as preparing your workspace for some serious data science magic. We've carefully curated every dependency and streamlined the setup process so you can focus on what matters most — discovering actionable insights from your data.

### Step 1: Bring AMIS to Your Machine
```bash
git clone <your-repo-url>
cd AMIS-AI-Powered-Marketing-Intelligence-System-
```

**What's happening here?** You're downloading the entire AMIS ecosystem to your local machine. This includes all the Python scripts, data processing modules, visualization components, and the intelligent analysis engine that makes everything work together seamlessly.

### Step 2: Create Your Isolated Python Environment
```bash
python3 -m venv venv
source venv/bin/activate    # Linux/Mac users
venv\Scripts\activate       # Windows users
```

**Why do this?** Think of a virtual environment as your own private workspace where AMIS can install exactly the versions of libraries it needs without interfering with other Python projects on your system. It's like having a clean, organized desk specifically for this project.

### Step 3: Install the Intelligence Stack
```bash
pip install -r requirements.txt
```

**The power behind AMIS**: Our carefully selected technology stack includes industry-leading libraries for data manipulation (pandas, numpy), statistical analysis (scipy), interactive visualizations (plotly, streamlit), AI integration (openai), and professional report generation (jinja2). Each tool has been chosen for its reliability and power in handling real-world data challenges.

### Step 4: Connect to External Intelligence Sources

Create a `.env` file in your project root — this is where AMIS will securely store your API credentials:

```env
# RapidAPI - Your gateway to Apple App Store data
RAPIDAPI_KEY=your_rapidapi_key_here

# OpenAI - The AI brain that generates insights and creative copy
OPENAI_API_KEY=your_openai_key_here
```

**Getting your keys is straightforward:**
- **RapidAPI Key**: Visit [RapidAPI Hub](https://rapidapi.com/), sign up for free, and subscribe to the App Store Scraper API. This gives AMIS access to fresh iOS app data.
- **OpenAI Key**: Head to [OpenAI Platform](https://platform.openai.com/api-keys), create an account, and generate an API key. This powers the intelligent insight generation and creative copywriting features.

### Step 5: Prepare Your Data Foundation

AMIS needs two key datasets to work its magic:

**For App Market Analysis:**
- Download `googleplaystore.csv` from [Kaggle's Google Play Store Apps dataset](https://www.kaggle.com/datasets/lava18/google-play-store-apps)
- This dataset contains information about thousands of Android apps and serves as the foundation for cross-platform analysis

**For D2C eCommerce Analysis:**
- Place the provided `Kasparro_Phase5_D2C_Synthetic_Dataset.xlsx` in the `data/raw/` folder
- This dataset enables AMIS to perform funnel analysis, SEO scoring, and generate marketing copy

**Pro tip**: AMIS is designed to handle messy, real-world data gracefully. Don't worry if your datasets have inconsistencies — our intelligent preprocessing pipelines will clean and standardize everything automatically.

---

## The AMIS Intelligence Pipeline: From Raw Data to Business Gold

Think of AMIS as a sophisticated factory that takes raw, messy data and transforms it into polished business intelligence. Each phase builds upon the previous one, creating a cascade of increasingly valuable insights. Here's how the magic happens:

---

### Phase 1: The Foundation - Cleaning Google Play Store Data
```bash
python3 google_playStore.py
```

**What's happening behind the scenes?**  
This is where AMIS becomes a digital data janitor with the skills of a forensic analyst. The raw Kaggle dataset is notoriously messy — apps with impossible install counts, ratings that don't make sense, categories that are inconsistent. AMIS doesn't just clean this data; it intelligently validates each field using business logic.

**The intelligent cleanup process includes:**
- **Smart size parsing**: Converting cryptic size strings like "19M" or "Varies with device" into standardized numerical values
- **Install count normalization**: Transforming ranges like "10,000+" into meaningful statistical estimates
- **Rating validation**: Ensuring all ratings fall within valid ranges and handling edge cases gracefully
- **Duplicate detection**: Using sophisticated algorithms to identify and merge duplicate apps across different data points

**What you get**: A pristine dataset of 9,660+ Android apps, each record validated and ready for analysis.

---

### Phase 2: Cross-Platform Intelligence - iOS Integration & Data Unification
```bash
python3 appStore_api.py
```

**The technical marvel**: This phase transforms AMIS from an Android-only analyzer into a true cross-platform intelligence system. Using RapidAPI's App Store endpoints, AMIS carefully navigates Apple's data landscape while respecting rate limits and handling API quirks.

**How AMIS conquers the App Store:**
- **Multi-endpoint strategy**: Simultaneously queries five different API endpoints to build comprehensive app profiles
- **Intelligent rate limiting**: Uses exponential backoff algorithms to avoid hitting API limits while maintaining efficiency
- **Data schema harmonization**: Maps iOS app data structures to match Android formats, creating a unified data model
- **Smart error handling**: Gracefully handles network timeouts, API errors, and malformed responses

**The result**: A unified dataset containing 10,000+ apps from both platforms, with standardized schemas and enriched metadata. This creates the foundation for meaningful cross-platform comparisons.

---

### Phase 3: The AI Brain - Intelligent Insight Generation
```bash
python3 openai_insights.py
```

**Where statistics meets artificial intelligence**: This is arguably the most sophisticated component of AMIS. Rather than simply calculating averages and percentages, this phase employs advanced statistical methods combined with large language models to generate insights that rival those of human analysts.

**The intelligence process:**
- **Statistical rigor**: Uses Cohen's d effect size calculations to measure the practical significance of differences between platforms, categories, and metrics
- **Confidence calibration**: Converts statistical measures into intuitive confidence scores (0.3 to 1.0) that business stakeholders can easily understand
- **Contextual prompting**: Feeds the AI system with carefully structured data and asks it to explain patterns in plain English, avoiding hallucinations by grounding every insight in real numbers
- **Quality control**: Validates AI-generated insights against statistical thresholds to ensure reliability

**What makes this special**: Each insight comes with quantified confidence levels, supporting evidence, and explanations that make complex statistical relationships accessible to any business user.

---

### Phase 4: Professional Intelligence Delivery
#### Executive Report Generation
```bash
python3 generate_report.py
```
**Automated storytelling**: AMIS doesn't just find insights — it knows how to present them professionally. Using Jinja2 templating, it crafts executive-level reports that could be presented in any boardroom.

#### Interactive Intelligence Dashboard  
```bash
streamlit run app.py
```
**Real-time exploration hub**: The Streamlit dashboard transforms static insights into an interactive exploration tool. Business users can filter by confidence levels, dive deep into supporting evidence, and explore insights in real-time.

**Dashboard superpowers:**
- **Dynamic filtering**: Instantly adjust confidence thresholds and category filters to focus on the most relevant insights
- **Evidence transparency**: Click on any insight to see the underlying data and statistical calculations
- **Visual intelligence**: Interactive charts and visualizations make complex patterns immediately understandable
- **Responsive design**: Works beautifully on desktop, tablet, or mobile devices

**Access your intelligence hub at**: `http://localhost:8501`

---

### Phase 5: D2C Marketing Intelligence & Creative AI
```bash
python3 phase5_d2c.py
```

**Beyond app analysis**: This phase showcases AMIS's versatility by applying its intelligence to D2C eCommerce scenarios. It's like having a marketing analyst, SEO specialist, and creative copywriter all working together seamlessly.

**The comprehensive D2C analysis:**
- **Funnel intelligence**: Calculates Customer Acquisition Cost (CAC), Return on Ad Spend (ROAS), and retention rates with the precision of a financial analyst
- **SEO opportunity scoring**: Combines search volume, current rankings, and conversion rates into actionable SEO priorities
- **AI-powered creativity**: Generates platform-specific marketing copy that's grounded in actual performance data rather than generic templates

**Creative outputs that actually work:**
- **Instagram ad headlines**: Crafted for maximum engagement based on successful campaign patterns
- **SEO meta descriptions**: Optimized for both search engines and human psychology
- **Product page copy**: Written to convert visitors into customers using proven persuasion principles

**The deliverables**: Comprehensive JSON reports plus human-readable creative copy that marketing teams can implement immediately.

---

## See AMIS Intelligence in Action

The best way to understand AMIS's capabilities is to see the quality of intelligence it produces. These aren't just numbers and statistics — they're actionable insights that can drive real business decisions.

### Market Intelligence That Actually Matters
**What AMIS discovered about the Home Decor app market:**
```json
{
  "insight_id": "INSIGHT_001",
  "category": "Home Decor",
  "insight": "iOS apps in Home Decor have 0.42 higher average rating than Android (4.6 vs 4.2), with 3x higher median installs.",
  "confidence_score": 0.87,
  "supporting_evidence": {
    "ios_mean_rating": 4.6,
    "android_mean_rating": 4.2,
    "rating_cohens_d": 0.82
  }
}
```

**Why this insight is valuable:** This isn't just a statistical observation — it's a strategic opportunity. If you're developing a Home Decor app, this insight tells you that iOS users are more engaged with these apps, rate them higher, and install them more frequently. This could inform your platform prioritization, feature development, and marketing budget allocation.

**The confidence score of 0.87 means**: AMIS is highly confident this pattern is statistically significant and not just random variation. The Cohen's d effect size of 0.82 indicates a large, meaningful difference that has real business implications.

### AI-Generated Marketing Copy That Converts
**When AMIS analyzed a high-performing Skin Care campaign, here's the marketing intelligence it generated:**

```
Campaign Performance Context:
Category: Skin Care | ROAS: 4.81 | CAC: $32.14

AI-Generated Marketing Assets:

1. Instagram Ad Headline:
"Glow Now: Unlock Radiant Skin!"

2. SEO Meta Description:
"Discover radiant skin with our top-rated Skin Care products! Join the glow-up trend. Shop now for exclusive deals and transform your routine!"

3. Product Detail Page Copy:
"Unlock radiant skin with our trusted skin care formula, loved by thousands and backed by impressive results. Experience the transformative power that has made us a top choice in skin care, as seen on your favorite Instagram influencers."
```

**What makes this copy special:** Unlike generic marketing templates, this copy is grounded in actual campaign performance data. AMIS knows this campaign achieved a 4.81 ROAS (nearly 5x return on investment) and used that success pattern to inform the creative direction. The copy references social proof ("loved by thousands"), authority ("trusted formula"), and social validation ("Instagram influencers") — all based on what actually works in successful campaigns.

**Ready to use**: Marketing teams can implement this copy immediately, knowing it's based on proven performance patterns rather than guesswork.

### Made with Passion by NitinSri

---

