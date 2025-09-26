import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px
from datetime import datetime

# Page config
st.set_page_config(
    page_title="AMIS(AI Market Intelligence System)",
    page_icon="",
    layout="centered"
)

# Load insights
@st.cache_data
def load_insights():
    if os.path.exists("outputs/insights.json"):
        with open("outputs/insights.json", "r") as f:
            return json.load(f)
    else:
        st.error("insights.json not found. Run Insight Generator first.")
        return []

@st.cache_data
def load_d2c_insights():
    if os.path.exists("outputs/d2c_insights.json"):
        with open("outputs/d2c_insights.json", "r") as f:
            return json.load(f)
    else:
        return None

# Load data
insights = load_insights()

# Header
st.title("AI-Powered Market Intelligence Dashboard")
st.markdown("**Marketing Intelligence System**")
st.markdown("Explore cross-platform app market insights with statistical confidence scoring.")

# Metrics row
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Apps", "9,675", delta="9,660 Android + 15 iOS")
with col2:
    st.metric("Total Insights", len(insights))
with col3:
    high_conf_count = len([i for i in insights if i["confidence_score"] >= 0.8])
    st.metric("High Confidence", high_conf_count, delta="≥80% confidence")
with col4:
    avg_confidence = sum(i["confidence_score"] for i in insights) / len(insights) if insights else 0
    st.metric("Avg Confidence", f"{avg_confidence:.2f}")

# Sidebar filters
st.sidebar.title("Filter Insights")

# Category filter
categories = sorted(list(set(i["category"] for i in insights)))
selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=categories,
    default=categories,
    help="Choose specific app categories to analyze"
)

# Confidence filter
min_confidence = st.sidebar.slider(
    "Minimum Confidence Score", 
    min_value=0.0, 
    max_value=1.0, 
    value=0.3, 
    step=0.1,
    help="Filter insights by statistical confidence level"
)

# Platform filter
platforms_available = []
for insight in insights:
    if insight["supporting_evidence"]["ios_mean_rating"] > 0:
        platforms_available.append("iOS")
    if insight["supporting_evidence"]["android_mean_rating"] > 0:
        platforms_available.append("Android")

platform_filter = st.sidebar.selectbox(
    "Platform Focus",
    options=["All", "iOS Available", "Android Only", "Both Platforms"],
    help="Filter by platform availability"
)

# Apply filters
filtered_insights = []
for insight in insights:
    # Category filter
    if insight["category"] not in selected_categories:
        continue
        
    # Confidence filter
    if insight["confidence_score"] < min_confidence:
        continue
    
    # Platform filter
    has_ios = insight["supporting_evidence"]["ios_mean_rating"] > 0
    has_android = insight["supporting_evidence"]["android_mean_rating"] > 0
    
    if platform_filter == "iOS Available" and not has_ios:
        continue
    elif platform_filter == "Android Only" and has_ios:
        continue
    elif platform_filter == "Both Platforms" and not (has_ios and has_android):
        continue
    
    filtered_insights.append(insight)

# Show filtered count
st.sidebar.markdown(f"**Showing {len(filtered_insights)} of {len(insights)} insights**")

# Main content tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Insights", "Analytics", "Confidence Scores", "Executive Summary", "D2C Analysis"])

with tab1:
    st.header("Market Insights")
    
    if not filtered_insights:
        st.warning("No insights match your current filters. Please adjust the criteria.")
    else:
        # Sort by confidence score
        sorted_insights = sorted(filtered_insights, key=lambda x: x["confidence_score"], reverse=True)
        
        for i, insight in enumerate(sorted_insights):
            # Confidence color coding
            if insight["confidence_score"] >= 0.8:
                conf_color = "🟢"
            elif insight["confidence_score"] >= 0.6:
                conf_color = "🟡"
            else:
                conf_color = "🔴"
            
            with st.expander(f"{conf_color} **{insight['category']}** — Confidence: {insight['confidence_score']:.0%}"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**AI Insight:**")
                    st.write(insight['insight'])
                    
                    st.markdown(f"**Recommendation:**")
                    st.write(insight['recommendation'])
                
                with col2:
                    st.markdown("**Supporting Evidence**")
                    
                    # Platform comparison
                    ios_rating = insight["supporting_evidence"]["ios_mean_rating"]
                    android_rating = insight["supporting_evidence"]["android_mean_rating"]
                    ios_installs = insight["supporting_evidence"]["ios_median_installs"]
                    android_installs = insight["supporting_evidence"]["android_median_installs"]
                    
                    if ios_rating > 0 and android_rating > 0:
                        # Both platforms
                        st.metric("iOS Rating", f"{ios_rating:.2f}")
                        st.metric("Android Rating", f"{android_rating:.2f}")
                        st.metric("Effect Size", f"{insight['supporting_evidence']['rating_cohens_d']:.2f}")
                    elif ios_rating > 0:
                        # iOS only
                        st.metric("iOS Rating", f"{ios_rating:.2f}")
                        st.metric("iOS Installs", f"{ios_installs:,}")
                        st.info("Android opportunity exists")
                    else:
                        # Android only
                        st.metric("Android Rating", f"{android_rating:.2f}")
                        st.metric("Android Installs", f"{android_installs:,}")
                        st.info("iOS opportunity exists")

with tab2:
    st.header("Market Analytics")
    
    if filtered_insights:
        # Create DataFrame for analysis
        df_data = []
        for insight in filtered_insights:
            df_data.append({
                "Category": insight["category"],
                "Confidence": insight["confidence_score"],
                "iOS Rating": insight["supporting_evidence"]["ios_mean_rating"],
                "Android Rating": insight["supporting_evidence"]["android_mean_rating"],
                "iOS Installs": insight["supporting_evidence"]["ios_median_installs"],
                "Android Installs": insight["supporting_evidence"]["android_median_installs"],
                "Effect Size": insight["supporting_evidence"]["rating_cohens_d"]
            })
        
        df = pd.DataFrame(df_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Confidence distribution
            fig_conf = px.histogram(
                df, 
                x="Confidence", 
                title="Confidence Score Distribution",
                nbins=10,
                color_discrete_sequence=["#1f77b4"]
            )
            st.plotly_chart(fig_conf, use_container_width=True)
        
        with col2:
            # Platform ratings comparison
            platforms_data = []
            for _, row in df.iterrows():
                if row["iOS Rating"] > 0:
                    platforms_data.append({"Category": row["Category"], "Platform": "iOS", "Rating": row["iOS Rating"]})
                if row["Android Rating"] > 0:
                    platforms_data.append({"Category": row["Category"], "Platform": "Android", "Rating": row["Android Rating"]})
            
            if platforms_data:
                platforms_df = pd.DataFrame(platforms_data)
                fig_ratings = px.box(
                    platforms_df, 
                    x="Platform", 
                    y="Rating", 
                    title="Rating Distribution by Platform"
                )
                st.plotly_chart(fig_ratings, use_container_width=True)
        
        # Top categories by confidence
        st.subheader("🏆 Top Categories by Confidence")
        top_categories = df.nlargest(10, "Confidence")[["Category", "Confidence", "Effect Size"]]
        st.dataframe(top_categories, use_container_width=True)

with tab3:
    st.header("Confidence Scoring Methodology")
    
    st.markdown("""
    Our confidence scores are based on **statistical effect size analysis** using Cohen's d:
    
    - **High Confidence (80-95%)**: Cohen's d ≥ 0.8 (large effect size)
    - **Medium Confidence (60-80%)**: Cohen's d 0.5-0.8 (medium effect size)  
    - **Low Confidence (30-60%)**: Cohen's d < 0.5 (small effect size)
    """)
    
    if filtered_insights:
        conf_distribution = {}
        for insight in filtered_insights:
            conf = insight["confidence_score"]
            if conf >= 0.8:
                conf_distribution["High (≥80%)"] = conf_distribution.get("High (≥80%)", 0) + 1
            elif conf >= 0.6:
                conf_distribution["Medium (60-80%)"] = conf_distribution.get("Medium (60-80%)", 0) + 1
            else:
                conf_distribution["Low (30-60%)"] = conf_distribution.get("Low (30-60%)", 0) + 1
        
        # Confidence pie chart
        if conf_distribution:
            fig_pie = px.pie(
                values=list(conf_distribution.values()),
                names=list(conf_distribution.keys()),
                title="Confidence Level Distribution"
            )
            st.plotly_chart(fig_pie, use_container_width=True)

with tab4:
    st.header("Executive Summary")
    
    if os.path.exists("outputs/report.md"):
        st.success("Full executive report available at: `outputs/report.md`")
        
        # Show key stats
        st.subheader("Key Statistics")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Categories", len(categories))
            st.metric("Data Sources", 2, delta="Play Store + App Store")
        with col2:
            high_conf = len([i for i in insights if i["confidence_score"] >= 0.8])
            st.metric("High-Confidence Insights", high_conf)
            st.metric("Statistical Method", "Cohen's d")
        with col3:
            st.metric("Apps Analyzed", "9,675")
            st.metric("AI Model", "GPT-4o-mini")
        
        # Show methodology
        st.subheader("🔬 Methodology")
        st.markdown("""
        1. **Data Collection**: Combined Google Play Store (9,660 apps) + App Store API (15 premium apps)
        2. **Statistical Analysis**: Calculated Cohen's d effect sizes for platform comparisons  
        3. **AI Processing**: Used GPT-4o-mini with grounded prompts (no hallucinations)
        4. **Confidence Scoring**: Mapped effect sizes to confidence percentages
        5. **Validation**: All insights backed by computed statistical evidence
        """)
        
        # Download report button
        try:
            with open("outputs/report.md", "r") as f:
                report_content = f.read()
            st.download_button(
                label="📥 Download Full Executive Report",
                data=report_content,
                file_name=f"market_intelligence_report_{datetime.now().strftime('%Y%m%d')}.md",
                mime="text/markdown"
            )
        except:
            st.error("Could not load report file")
    else:
        st.warning("Executive report not found. Run `python src/generate_report.py` first.")

with tab5:
    st.header("D2C eCommerce Analysis")
    
    d2c_data = load_d2c_insights()
    
    if d2c_data:
        st.success("✅ Phase 5 D2C Analysis Complete")
        
        # Summary metrics
        summary = d2c_data["summary"]
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Campaigns", summary["total_campaigns"])
        with col2:
            st.metric("Overall ROAS", f"{summary['overall_roas']}")
        with col3:
            st.metric("Total Revenue", f"${summary['total_revenue']:,.0f}")
        with col4:
            st.metric("Avg CAC", f"${summary['avg_cac']:.2f}")
        
        # Category performance
        st.subheader("Category Performance Rankings")
        
        categories_df = pd.DataFrame([
            {
                "Category": cat["category"],
                "SEO Score": cat["seo_metrics"]["opportunity_score"],
                "Avg ROAS": cat["funnel_metrics"]["avg_roas"],
                "Avg CAC": f"${cat['funnel_metrics']['avg_cac']:.2f}",
                "Retention Rate": f"{cat['funnel_metrics']['avg_retention_rate']:.1%}",
                "Total Revenue": f"${cat['funnel_metrics']['total_revenue']:,.0f}",
                "Performance Grade": cat["performance_grade"],
                "Monthly Searches": f"{cat['seo_metrics']['monthly_search_volume']:,}",
                "SEO Position": cat['seo_metrics']['avg_seo_position']
            }
            for cat in d2c_data["category_analysis"]
        ])
        
        st.dataframe(categories_df, use_container_width=True)
        
        # Creative outputs
        st.subheader("AI-Generated Creative Copy")
        
        if os.path.exists("outputs/d2c_creative_outputs.txt"):
            with open("outputs/d2c_creative_outputs.txt", "r") as f:
                creative_content = f.read()
            
            # Extract the key parts
            st.markdown("**Based on Top Performing Campaign:**")
            
            # Find best category
            best_category = d2c_data["category_analysis"][0]["category"]
            st.info(f"📊 Analysis based on: **{best_category}** (Highest SEO Opportunity Score)")
            
            # Show creative outputs in expandable sections
            with st.expander("🎯 Ad Headline (Instagram)", expanded=True):
                lines = creative_content.split('\n')
                headline = next((line.split(':', 1)[1].strip(' "') for line in lines if 'Ad Headline' in line), "N/A")
                st.code(headline, language=None)
            
            with st.expander("🔍 SEO Meta Description", expanded=True):
                meta_desc = next((line.split(':', 1)[1].strip(' "') for line in lines if 'SEO Meta Description' in line), "N/A")
                st.code(meta_desc, language=None)
            
            with st.expander("📄 Product Detail Page (PDP) Snippet", expanded=True):
                # PDP is multi-line, need to extract it differently
                pdp_start = next(i for i, line in enumerate(lines) if 'PDP Snippet' in line)
                pdp_content = []
                for line in lines[pdp_start+1:]:
                    if line.strip() and not line.startswith('Generation Method'):
                        pdp_content.append(line.strip(' "'))
                    elif line.startswith('Generation Method'):
                        break
                pdp_text = ' '.join(pdp_content)
                st.write(pdp_text)
        else:
            st.warning("Creative outputs not found. Run Phase 5 analysis first.")
            
        # Methodology
        with st.expander("📊 D2C Analysis Methodology"):
            st.markdown("""
            **Funnel Metrics:**
            - **CAC (Customer Acquisition Cost)**: spend_usd ÷ first_purchase
            - **ROAS (Return on Ad Spend)**: revenue_usd ÷ spend_usd  
            - **Retention Rate**: repeat_purchase ÷ first_purchase
            
            **SEO Opportunity Score:**
            - 40% Search Volume (normalized)
            - 40% SEO Position (inverted, lower is better)
            - 20% Conversion Rate (normalized)
            
            **Performance Grades:**
            - A+: ROAS ≥ 4.0 & SEO Score ≥ 0.7
            - A: ROAS ≥ 3.0 & SEO Score ≥ 0.6  
            - B+: ROAS ≥ 2.0 & SEO Score ≥ 0.5
            - B: ROAS ≥ 1.5 & SEO Score ≥ 0.4
            - C: Below thresholds
            """)
    else:
        st.warning("⚠️ D2C analysis not found. Run Phase 5 first:")
        st.code("python src/phase5_d2c.py", language="bash")
        
        st.markdown("""
        **Phase 5 will generate:**
        - 📊 Funnel insights (CAC, ROAS, retention)
        - 🔍 SEO opportunity analysis  
        - 🎨 AI-powered creative copy (headlines, meta descriptions, PDP text)
        """)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
    Powered by AI • Data: Google Play + App Store API • Confidence via Statistical Effect Size<br>
    <small>AMIS (AI Powered Marketing Intelligence System) - Kasparro Phase 5 D2C Project</small>
    </div>
    """, 
    unsafe_allow_html=True
)