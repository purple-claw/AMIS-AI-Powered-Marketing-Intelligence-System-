import os
import pandas as pd
import numpy as np
import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

def main():
    print("=" * 60)
    print("KASPARRO D2C EXTENSION")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Stage 5.1: Load Data & Compute Funnel Metrics
    print("\nStage 5.1: Loading D2C Data & Computing Funnel Metrics")
    print("-" * 50)
    
    # Load the dataset
    df = pd.read_excel("data/raw/Kasparro_Phase5_D2C_Synthetic_Dataset.xlsx")
    print(f"Loaded {len(df)} D2C campaigns")
    print(f"Channels: {df['channel'].unique()}")
    print(f"Categories: {df['seo_category'].unique()}")
    
    # Compute funnel metrics
    print("\nComputing funnel metrics...")
    
    # CAC (Customer Acquisition Cost) = spend_usd / first_purchase
    df["cac"] = np.where(df["first_purchase"] > 0, 
                        df["spend_usd"] / df["first_purchase"], 
                        np.inf)
    
    # ROAS (Return on Ad Spend) = revenue_usd / spend_usd  
    df["roas"] = np.where(df["spend_usd"] > 0, 
                         df["revenue_usd"] / df["spend_usd"], 
                         0)
    
    # Retention Rate = repeat_purchase / first_purchase
    df["retention_rate"] = np.where(df["first_purchase"] > 0, 
                                   df["repeat_purchase"] / df["first_purchase"], 
                                   0)
    
    # Handle infinite CAC values (no first purchases)
    df["cac"] = df["cac"].replace([np.inf, -np.inf], np.nan)
    
    print("Funnel metrics computed: CAC, ROAS, Retention Rate")
    
    # Display sample metrics
    print(f"\nSample Metrics:")
    print(f"   Average ROAS: {df['roas'].mean():.2f}")
    print(f"   Average CAC: ${df['cac'].mean():.2f}")
    print(f"   Average Retention: {df['retention_rate'].mean():.1%}")
    
    # Stage 5.2: SEO Opportunity Analysis
    print("\nStage 5.2: SEO Opportunity Analysis")
    print("-" * 50)
    
    # Normalize metrics for SEO scoring (min-max normalization)
    df["norm_search_vol"] = (df["monthly_search_volume"] - df["monthly_search_volume"].min()) / \
                           (df["monthly_search_volume"].max() - df["monthly_search_volume"].min())
    
    # Lower position is better, so invert the scale
    df["norm_position"] = 1 - (df["avg_position"] / 50)  # Assume max position is 50
    df["norm_position"] = df["norm_position"].clip(0, 1)  # Ensure 0-1 range
    
    df["norm_conv"] = df["conversion_rate"] / df["conversion_rate"].max()
    
    # SEO Opportunity Score = weighted combination
    # 40% search volume + 40% position (inverted) + 20% conversion rate
    df["seo_score"] = (0.4 * df["norm_search_vol"] + 
                      0.4 * df["norm_position"] + 
                      0.2 * df["norm_conv"])
    
    # Aggregate by SEO category
    seo_opportunities = df.groupby("seo_category").agg({
        "monthly_search_volume": "mean",
        "avg_position": "mean", 
        "conversion_rate": "mean",
        "seo_score": "mean",
        "roas": "mean",
        "cac": "mean",
        "retention_rate": "mean",
        "revenue_usd": "sum",
        "spend_usd": "sum"
    }).round(2).sort_values("seo_score", ascending=False)
    
    print("Top SEO Opportunities (by SEO Score):")
    print(seo_opportunities[["seo_score", "avg_position", "monthly_search_volume", "conversion_rate", "roas"]].head())
    
    # Stage 5.3: Generate AI Creative Outputs
    print("\nStage 5.3: Generating AI Creative Outputs")
    print("-" * 50)
    
    # Check for OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Warning: OPENAI_API_KEY not found. Using mock creative outputs.")
        use_openai = False
    else:
        print("OpenAI API key found. Generating real creative outputs...")
        use_openai = True
        client = OpenAI(api_key=api_key)
    
    # Find the best campaign in the top SEO category
    top_category = seo_opportunities.index[0]
    best_campaign = df[df["seo_category"] == top_category].sort_values("roas", ascending=False).iloc[0]
    
    print(f"\nSelected Campaign for Creative Generation:")
    print(f"   Category: {best_campaign['seo_category']}")
    print(f"   Channel: {best_campaign['channel']}")
    print(f"   ROAS: {best_campaign['roas']:.2f}")
    print(f"   CAC: ${best_campaign['cac']:.2f}")
    print(f"   Conversion Rate: {best_campaign['conversion_rate']}%")
    
    # Build context for AI generation
    context = f"""
Category: {best_campaign['seo_category']}
Channel: {best_campaign['channel']}
ROAS: {best_campaign['roas']:.2f}
CAC: ${best_campaign['cac']:.2f}
Conversion Rate: {best_campaign['conversion_rate']}%
Avg SEO Position: {best_campaign['avg_position']:.1f}
Monthly Search Volume: {int(best_campaign['monthly_search_volume']):,}
Revenue: ${best_campaign['revenue_usd']:,.2f}
Retention Rate: {best_campaign['retention_rate']:.1%}
"""
    
    def generate_copy(prompt):
        if not use_openai:
            # Return mock outputs if no API key
            if "headline" in prompt.lower():
                return f"Transform Your {best_campaign['seo_category']} Game Today!"
            elif "meta" in prompt.lower():
                return f"Discover premium {best_campaign['seo_category'].lower()} products with proven results. Shop now for exclusive deals and fast shipping!"
            else:
                return f"Experience the difference with our award-winning {best_campaign['seo_category'].lower()} collection. Trusted by thousands, backed by our satisfaction guarantee."
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=100
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API Error: {e}")
            return f"AI Generation Error - Using fallback copy for {best_campaign['seo_category']}"
    
    # 1. Generate Ad Headline
    headline_prompt = f"""
You are a world-class D2C copywriter. Create a SHORT, compelling Instagram ad headline (under 40 characters) for a {best_campaign['seo_category']} brand.

Performance context:
{context}

Make it urgent, benefit-focused, and scroll-stopping. Headline:
"""
    
    headline = generate_copy(headline_prompt)
    
    # 2. Generate SEO Meta Description  
    meta_prompt = f"""
Write an SEO meta description (under 160 characters) for a {best_campaign['seo_category']} product page.

Include primary keyword and a clear CTA. Use performance context:

{context}

Meta Description:
"""
    
    meta_desc = generate_copy(meta_prompt)
    
    # 3. Generate PDP Snippet
    pdp_prompt = f"""
Write a persuasive 2-sentence Product Detail Page (PDP) snippet for a {best_campaign['seo_category']} product.

Highlight value, trust, and results. Use this context:

{context}

PDP Snippet:
"""
    
    pdp_snippet = generate_copy(pdp_prompt)
    
    # Create creative output text
    creative_output = f"""AI-Generated Creative Copy (Based on Top Campaign)

Campaign Analysis:
================
Category: {best_campaign['seo_category']}
Campaign ID: {best_campaign['campaign_id']}
Channel: {best_campaign['channel']}
ROAS: {best_campaign['roas']:.2f}
CAC: ${best_campaign['cac']:.2f}
Conversion Rate: {best_campaign['conversion_rate']}%
SEO Position: {best_campaign['avg_position']:.1f}
Monthly Searches: {int(best_campaign['monthly_search_volume']):,}

Creative Outputs:
================

1. Ad Headline (Instagram):
"{headline}"

2. SEO Meta Description:
"{meta_desc}"

3. PDP Snippet:
"{pdp_snippet}"

Generation Method: {'OpenAI GPT-4o-mini' if use_openai else 'Fallback Templates'}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    print("\n" + "="*60)
    print("CREATIVE OUTPUTS GENERATED")
    print("="*60)
    print(creative_output)
    print("="*60)
    
    # Final Output: Save Insights
    print("\nSaving Outputs...")
    print("-" * 30)
    
    # Prepare funnel insights JSON
    funnel_insights = []
    for category in df["seo_category"].unique():
        cat_df = df[df["seo_category"] == category]
        
        # Calculate aggregated metrics
        total_campaigns = len(cat_df)
        avg_roas = cat_df["roas"].mean()
        avg_cac = cat_df["cac"].mean() 
        avg_retention = cat_df["retention_rate"].mean()
        total_revenue = cat_df["revenue_usd"].sum()
        total_spend = cat_df["spend_usd"].sum()
        
        # Get SEO metrics from aggregated data
        seo_score = seo_opportunities.loc[category, "seo_score"]
        avg_position = seo_opportunities.loc[category, "avg_position"] 
        avg_search_vol = seo_opportunities.loc[category, "monthly_search_volume"]
        avg_conv_rate = seo_opportunities.loc[category, "conversion_rate"]
        
        funnel_insights.append({
            "category": category,
            "total_campaigns": total_campaigns,
            "funnel_metrics": {
                "avg_roas": round(avg_roas, 2),
                "avg_cac": round(avg_cac, 2),
                "avg_retention_rate": round(avg_retention, 3),
                "total_revenue": round(total_revenue, 2),
                "total_spend": round(total_spend, 2),
                "roi_percentage": round((avg_roas - 1) * 100, 1)
            },
            "seo_metrics": {
                "opportunity_score": round(seo_score, 3),
                "avg_seo_position": round(avg_position, 1),
                "monthly_search_volume": int(avg_search_vol),
                "avg_conversion_rate": round(avg_conv_rate, 2)
            },
            "performance_grade": get_performance_grade(avg_roas, seo_score),
            "recommendations": get_category_recommendations(category, avg_roas, seo_score, avg_position)
        })
    
    # Sort by SEO opportunity score
    funnel_insights.sort(key=lambda x: x["seo_metrics"]["opportunity_score"], reverse=True)
    
    # Create summary
    summary_stats = {
        "total_campaigns": len(df),
        "total_categories": len(df["seo_category"].unique()),
        "total_revenue": round(df["revenue_usd"].sum(), 2),
        "total_spend": round(df["spend_usd"].sum(), 2),
        "overall_roas": round(df["revenue_usd"].sum() / df["spend_usd"].sum(), 2),
        "avg_cac": round(df["cac"].mean(), 2),
        "best_performing_category": funnel_insights[0]["category"],
        "analysis_date": datetime.now().isoformat()
    }
    
    # Final insights structure
    final_insights = {
        "summary": summary_stats,
        "category_analysis": funnel_insights,
        "methodology": {
            "cac_formula": "spend_usd / first_purchase",
            "roas_formula": "revenue_usd / spend_usd", 
            "retention_formula": "repeat_purchase / first_purchase",
            "seo_score_formula": "0.4*norm_search_vol + 0.4*norm_position + 0.2*norm_conversion"
        }
    }
    
    # Ensure outputs directory exists
    os.makedirs("outputs", exist_ok=True)
    
    # Save insights JSON
    with open("outputs/d2c_insights.json", "w") as f:
        json.dump(final_insights, f, indent=2)
    
    # Save creative outputs
    with open("outputs/d2c_creative_outputs.txt", "w") as f:
        f.write(creative_output)
    
    print("Phase 5 Complete!")
    print("\nGenerated Outputs:")
    print("   ├── outputs/d2c_insights.json")
    print("   └── outputs/d2c_creative_outputs.txt")
    
    print(f"\nTop Performing Category: {funnel_insights[0]['category']}")
    print(f"   ROAS: {funnel_insights[0]['funnel_metrics']['avg_roas']}")
    print(f"   SEO Score: {funnel_insights[0]['seo_metrics']['opportunity_score']}")
    
    return True

def get_performance_grade(roas, seo_score):
    """Assign performance grade based on ROAS and SEO opportunity"""
    if roas >= 4.0 and seo_score >= 0.7:
        return "A+"
    elif roas >= 3.0 and seo_score >= 0.6:
        return "A"
    elif roas >= 2.0 and seo_score >= 0.5:
        return "B+"
    elif roas >= 1.5 and seo_score >= 0.4:
        return "B"
    else:
        return "C"

def get_category_recommendations(category, roas, seo_score, avg_position):
    """Generate category-specific recommendations"""
    recommendations = []
    
    if roas < 2.0:
        recommendations.append("Optimize ad spend allocation to improve ROAS")
    if seo_score < 0.5:
        recommendations.append("Focus on SEO content strategy for organic growth")  
    if avg_position > 10:
        recommendations.append("Improve SEO ranking with targeted keyword optimization")
    if roas >= 3.0 and seo_score >= 0.6:
        recommendations.append("Scale successful campaigns with increased budget")
        recommendations.append("Consider expanding to related product categories")
    
    if not recommendations:
        recommendations.append("Strong performance - maintain current strategy")
    
    return recommendations

if __name__ == "__main__":
    main()