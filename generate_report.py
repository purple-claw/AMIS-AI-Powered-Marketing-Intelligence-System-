import os
import json
from datetime import datetime
from jinja2 import Environment, FileSystemLoader

def generate_report():
    """Generate executive report from insights.json using Jinja2 template"""
    
    # Load insights
    print("📊 Loading insights data...")
    try:
        with open("/outputs/insights.json", "r") as f:
            insights = json.load(f)
        print(f"✅ Loaded {len(insights)} insights")
    except FileNotFoundError:
        print("❌ Error: outputs/insights.json not found. Run Phase 3 first.")
        return
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing insights.json: {e}")
        return
    
    # Calculate high-confidence insights (≥80% confidence)
    high_confidence_insights = [i for i in insights if i["confidence_score"] >= 0.8]
    
    print(f"🎯 Found {len(high_confidence_insights)} high-confidence insights")
    
    # Setup Jinja2
    print("📝 Setting up report template...")
    try:
        env = Environment(loader=FileSystemLoader("/templates"))
        template = env.get_template("report_template.md.j2")
    except Exception as e:
        print(f"❌ Error loading template: {e}")
        return
    
    # Render report
    print("🚀 Generating report...")
    try:
        report = template.render(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_insights=len(insights),
            insights=insights,
            high_confidence_insights=high_confidence_insights,
            high_confidence_count=len(high_confidence_insights)
        )
    except Exception as e:
        print(f"❌ Error rendering template: {e}")
        return
    
    # Save report
    os.makedirs("outputs", exist_ok=True)
    try:
        with open("/outputs/report.md", "w") as f:
            f.write(report)
        print("✅ Executive report generated: outputs/report.md")
        
        # Show report stats
        print(f"\n📈 Report Statistics:")
        print(f"  • Total insights: {len(insights)}")
        print(f"  • High-confidence: {len(high_confidence_insights)}")
        print(f"  • Report length: {len(report)} characters")
        print(f"  • File size: {os.path.getsize('outputs/report.md')} bytes")
        
    except Exception as e:
        print(f"❌ Error saving report: {e}")

if __name__ == "__main__":
    print("Starting.. Executive Report Generation")
    generate_report()
    print("Report Generation Complete")