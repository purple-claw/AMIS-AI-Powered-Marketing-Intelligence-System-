import os
import json
import pandas as pd
from dotenv import load_dotenv
from scipy import stats
import numpy as np
from openai import OpenAI

load_dotenv()

def load_unified_data():
    #First what we have to is load and view the Json
    with open("/data/processed/unified_app_store.json", "r") as f:
        unified_data = json.load(f)
    
    df = pd.DataFrame(unified_data)
    print(f"Loaded {len(df)} apps ({df['platform'].value_counts().to_dict()})")
    print("Categories:", df["category"].unique()[:10])  # We only need the first 10 categories
    return df

def compute_category_stats(df):
    #Next we need to Compute statistical metrics per category and platform
    stats_by_cat = {}
    
    # Expanded mapping for more categories to get ~25 insights
    android_to_kasparro = {
        "HOUSE_AND_HOME": "Home Decor",
        "LIFESTYLE": "Astrology Services",  
        "HEALTH_AND_FITNESS": "Fitness Gear",
        "BEAUTY": "Skin Care",
        "MEDICAL": "Supplements",
        "ART_AND_DESIGN": "Creative Tools",
        "BUSINESS": "Business Apps",
        "COMMUNICATION": "Communication",
        "DATING": "Dating & Social",
        "EDUCATION": "Education",
        "ENTERTAINMENT": "Entertainment",
        "FINANCE": "Finance & Banking",
        "FOOD_AND_DRINK": "Food & Dining",
        "GAME": "Gaming",
        "NEWS_AND_MAGAZINES": "News & Media",
        "PHOTOGRAPHY": "Photography",
        "PRODUCTIVITY": "Productivity",
        "SHOPPING": "E-commerce",
        "SOCIAL": "Social Media",
        "SPORTS": "Sports",
        "TOOLS": "Utilities",
        "TRAVEL_AND_LOCAL": "Travel & Navigation",
        "WEATHER": "Weather",
        "AUTO_AND_VEHICLES": "Automotive",
        "BOOKS_AND_REFERENCE": "Books & Reference"
    }
    
    # Now I'm creating a unified category mapping
    df_mapped = df.copy()
    df_mapped.loc[df_mapped['platform'] == 'Android', 'unified_category'] = df_mapped[df_mapped['platform'] == 'Android']['category'].map(android_to_kasparro)
    df_mapped.loc[df_mapped['platform'] == 'iOS', 'unified_category'] = df_mapped[df_mapped['platform'] == 'iOS']['category']
    
    # Get all available categories from the mapping
    available_categories = list(set(df_mapped['unified_category'].dropna().unique()))
    
    for category in available_categories:
        cat_df = df_mapped[df_mapped["unified_category"] == category]
        ios = cat_df[cat_df["platform"] == "iOS"]
        android = cat_df[cat_df["platform"] == "Android"]

        # Handle cases with single platform data
        if len(ios) == 0 and len(android) == 0:
            print(f"Skipping {category}: No data available")
            continue

        # Ratings
        ios_rating = ios["rating"].dropna() if len(ios) > 0 else pd.Series(dtype=float)
        android_rating = android["rating"].dropna() if len(android) > 0 else pd.Series(dtype=float)

        # Installs
        ios_installs = ios["downloads_or_installs"] if len(ios) > 0 else pd.Series(dtype=int)
        android_installs = android["downloads_or_installs"] if len(android) > 0 else pd.Series(dtype=int)

        # Cohen's d function for effect size calculation
        def cohens_d(x, y):
            nx, ny = len(x), len(y)
            if nx == 0 or ny == 0:
                return 0
            dof = nx + ny - 2
            if dof == 0:
                return 0
            pooled_std = np.sqrt(((nx-1)*x.var() + (ny-1)*y.var()) / dof)
            if pooled_std == 0:
                return 0
            return (x.mean() - y.mean()) / pooled_std

        rating_d = cohens_d(ios_rating, android_rating) if len(ios_rating) > 0 and len(android_rating) > 0 else 0
        installs_d = cohens_d(ios_installs, android_installs) if len(ios_installs) > 0 and len(android_installs) > 0 else 0

        stats_by_cat[category] = {
            "ios": {
                "mean_rating": ios_rating.mean() if len(ios_rating) > 0 else 0,
                "median_installs": int(ios_installs.median()) if len(ios_installs) > 0 else 0,
                "app_count": len(ios),
                "free_pct": (ios["is_free"].sum() / len(ios)) * 100 if len(ios) > 0 else 0
            },
            "android": {
                "mean_rating": android_rating.mean() if len(android_rating) > 0 else 0,
                "median_installs": int(android_installs.median()) if len(android_installs) > 0 else 0,
                "app_count": len(android),
                "free_pct": (android["is_free"].sum() / len(android)) * 100 if len(android) > 0 else 0
            },
            "effect_size": {
                "rating_cohens_d": rating_d,
                "installs_cohens_d": installs_d
            }
        }
    
    return stats_by_cat

def generate_insight_for_category(category, stats):
    # Generating the LLM insight grounded in statistical data
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    ios = stats["ios"]
    android = stats["android"]
    es = stats["effect_size"]

    # Build fact-based context
    context = f"""
    Category: {category}
    iOS Apps: {ios['app_count']} apps, avg rating: {ios['mean_rating']:.2f}, median installs: {int(ios['median_installs'])}, {ios['free_pct']:.1f}% free
    Android Apps: {android['app_count']} apps, avg rating: {android['mean_rating']:.2f}, median installs: {int(android['median_installs'])}, {android['free_pct']:.1f}% free
    Rating difference (Cohen's d): {es['rating_cohens_d']:.2f}
    Installs difference (Cohen's d): {es['installs_cohens_d']:.2f}
    """
    has_ios = ios['app_count'] > 0
    has_android = android['app_count'] > 0
    
    if has_ios and has_android:
        focus = "Focus on platform (iOS vs Android) differences and opportunities."
    elif has_ios:
        focus = "Focus on iOS market characteristics and opportunities for this category."
    else:
        focus = "Focus on Android market characteristics and opportunities for this category."

    prompt = f"""
    You are a senior market intelligence analyst. Based ONLY on the following data, provide analysis for the {category} app market.

    Rules:
    - Do NOT invent data. Use ONLY the numbers provided.
    - {focus}
    - Keep responses concise and actionable.

    Data:
    {context}

    Please provide:
    1. INSIGHT (1-2 sentences analyzing the market data):
    2. RECOMMENDATION (1-2 sentences with specific actionable advice):

    Format your response as:
    INSIGHT: [your insight here]
    RECOMMENDATION: [your recommendation here]
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=200
        )
        
        content = response.choices[0].message.content.strip()
        
        # Parse insight and recommendation
        insight = ""
        recommendation = ""
        
        lines = content.split('\n')
        for line in lines:
            if line.startswith('INSIGHT:'):
                insight = line.replace('INSIGHT:', '').strip()
            elif line.startswith('RECOMMENDATION:'):
                recommendation = line.replace('RECOMMENDATION:', '').strip()
        
        # Fallback if parsing fails
        if not insight:
            insight = content.split('RECOMMENDATION:')[0].replace('INSIGHT:', '').strip()
        if not recommendation:
            recommendation_part = content.split('RECOMMENDATION:')
            recommendation = recommendation_part[1].strip() if len(recommendation_part) > 1 else "Consider platform-specific strategy based on data."
        
        return {"insight": insight, "recommendation": recommendation}
        
    except Exception as e:
        return {"insight": f"LLM error: {str(e)}", "recommendation": "Review data manually for strategic decisions."}

def calculate_confidence(stats):
    #Calculate confidence score based on effect size
    d_rating = abs(stats["effect_size"]["rating_cohens_d"])
    d_installs = abs(stats["effect_size"]["installs_cohens_d"])
    max_d = max(d_rating, d_installs)

    if max_d >= 0.8:
        return min(0.95, 0.7 + max_d * 0.3)
    elif max_d >= 0.5:
        return 0.6 + (max_d - 0.5) * 0.4
    elif max_d > 0:
        return 0.4 + max_d * 0.4
    else:
        return 0.3

def main():
    print("Starting Phase 3: AI-Powered Insight Generation")
    
    # Stage 3.1: Load unified dataset
    df = load_unified_data()
    
    # Stage 3.2: Compute statistical metrics
    category_stats = compute_category_stats(df)
    print(f"\nCategory stats computed for {len(category_stats)} categories.")
    
    # Stage 3.3: Generate LLM insights (grounded in stats)
    insights = []
    for category, stats in category_stats.items():
        print(f"\nGenerating insight for {category}..., Please wait....")
        llm_response = generate_insight_for_category(category, stats)
        insights.append({
            "category": category,
            "raw_stats": stats,
            "llm_insight": llm_response["insight"],
            "llm_recommendation": llm_response["recommendation"]
        })
        print(f"{category}:")
        print(f"Insight: {llm_response['insight']}")
        print(f"Recommendation: {llm_response['recommendation']}")
    
    # Stage 3.4: Assigning confidence scores
    final_insights = []
    for i, item in enumerate(insights):
        conf = calculate_confidence(item["raw_stats"])
        final_insights.append({
            "insight_id": f"INSIGHT_{i+1:03d}",
            "category": item["category"],
            "insight": item["llm_insight"],
            "confidence_score": round(conf, 2),
            "supporting_evidence": {
                "ios_mean_rating": round(item["raw_stats"]["ios"]["mean_rating"], 2),
                "android_mean_rating": round(item["raw_stats"]["android"]["mean_rating"], 2),
                "rating_cohens_d": round(item["raw_stats"]["effect_size"]["rating_cohens_d"], 2),
                "ios_median_installs": int(item["raw_stats"]["ios"]["median_installs"]),
                "android_median_installs": int(item["raw_stats"]["android"]["median_installs"])
            },
            "recommendation": item["llm_recommendation"]
        })

    # Save results
    os.makedirs("/outputs", exist_ok=True)
    with open("/outputs/insights.json", "w") as f:
        json.dump(final_insights, f, indent=2)

    print("\nGeneration complete!")
    print("Output: outputs/insights.json")
    print(f"Generated {len(final_insights)} insights with confidence scores")

if __name__ == "__main__":
    main()