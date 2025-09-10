import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64
from datetime import datetime
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Set matplotlib style for better plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# ------------------------------------------------------------------
# 1. Configuration and Setup
# ------------------------------------------------------------------
st.set_page_config(page_title="Women Entrepreneurship Evaluation", layout="wide")
st.title("🚀 Women Entrepreneurship Evaluation Dashboard")
st.markdown("*Advanced assessment with AI-powered insights, file upload, and peer recommendations*")

# ------------------------------------------------------------------
# 2. Column Mapping and Scoring Configuration
# ------------------------------------------------------------------

# Map Excel column headers to our internal structure
COLUMN_MAPPING = {
    # Demographics
    "Q1_Age": "age",
    "Q2_Educational_Qualification": "education", 
    "Q3_Religion": "religion",
    "Q4_Caste": "caste",
    "Q5_Watch_TV": "watch_tv",
    "Q6_Have_Mobile": "mobile_phone",
    "Q7_Internet_Access": "internet_access",
    "Q8_Social_Media_Account": "social_media",
    "Q9_Business_Type": "business_type",
    "Q10_Business_Nature": "business_nature",
    "Q11_Motivation_to_Start_Business": "motivation",
    "Q12_Business_Age": "business_age",
    "Q13_Training_Encouragement": "training_encouragement",
    "Q14_Income_Before_Training": "income_before",
    "Q15_Income After Training/Pressent Income": "income_after",
    
    # Likert Scale Questions (1-5 ratings)
    # Entrepreneurial Intention (E1-E6)
    "E1": "ei_1", "E2": "ei_2", "E3": "ei_3", "E4": "ei_4", "E5": "ei_5", "E6": "ei_6",
    
    # Mentorship Support and Motivation (M1-M6) 
    "M1": "msm_1", "M2": "msm_2", "M3": "msm_3", "M4": "msm_4", "M5": "msm_5", "M6": "msm_6",
    
    # Networking (N1-N6)
    "N1": "net_1", "N2": "net_2", "N3": "net_3", "N4": "net_4", "N5": "net_5", "N6": "net_6",
    
    # Training (T1-T8)
    "T1": "train_1", "T2": "train_2", "T3": "train_3", "T4": "train_4", 
    "T5": "train_5", "T6": "train_6", "T7": "train_7", "T8": "train_8",
    
    # Entrepreneurial Education (EE1-EE6)
    "EE1": "ee_1", "EE2": "ee_2", "EE3": "ee_3", "EE4": "ee_4", "EE5": "ee_5", "EE6": "ee_6",
    
    # Entrepreneurial Attitude (EA1-EA5)
    "EA1": "ea_1", "EA2": "ea_2", "EA3": "ea_3", "EA4": "ea_4", "EA5": "ea_5",
    
    # Economic Empowerment (Eemp1-Eemp7)
    "Eemp1": "econ_1", "Eemp2": "econ_2", "Eemp3": "econ_3", "Eemp4": "econ_4", 
    "Eemp5": "econ_5", "Eemp6": "econ_6", "Eemp7": "econ_7",
    
    # Social Empowerment (SE1-SE6)
    "SE1": "social_1", "SE2": "social_2", "SE3": "social_3", 
    "SE4": "social_4", "SE5": "social_5", "SE6": "social_6"
}

# Demographic scoring schemes
DEMOGRAPHIC_SCORES = {
    "age": {
        1: {"score": 85, "weight": 0.8},  # 15-25
        2: {"score": 100, "weight": 0.8}, # 25-35
        3: {"score": 95, "weight": 0.8},  # 35-45
        4: {"score": 70, "weight": 0.8},  # 45-55
        5: {"score": 50, "weight": 0.8}   # 55-65
    },
    "education": {
        1: {"score": 50, "weight": 1.2},   # Illiterate
        2: {"score": 55, "weight": 1.2},   # Basic education
        3: {"score": 60, "weight": 1.2},   # 8th
        4: {"score": 65, "weight": 1.2},   # 10th
        5: {"score": 70, "weight": 1.2},   # 12th
        6: {"score": 85, "weight": 1.2},   # Graduation
        7: {"score": 100, "weight": 1.2},  # Post Graduation
        8: {"score": 95, "weight": 1.2},   # Professional
        9: {"score": 60, "weight": 1.2}    # Other
    },
    "religion": {
        1: {"score": 80, "weight": 0.6},   # Hindu
        2: {"score": 75, "weight": 0.6},   # Muslim
        3: {"score": 80, "weight": 0.6},   # Sikh
        4: {"score": 80, "weight": 0.6},   # Christian
        5: {"score": 80, "weight": 0.6},   # Buddhist
        6: {"score": 80, "weight": 0.6},   # Jain
        7: {"score": 75, "weight": 0.6}    # Other
    },
    "caste": {
        1: {"score": 85, "weight": 0.7},   # General
        2: {"score": 75, "weight": 0.7},   # EWS
        3: {"score": 90, "weight": 0.7},   # OBC
        4: {"score": 60, "weight": 0.7},   # SC
        5: {"score": 65, "weight": 0.7}    # ST
    },
    "watch_tv": {
        1: {"score": 70, "weight": 0.4},   # Yes
        2: {"score": 60, "weight": 0.4}    # No
    },
    "mobile_phone": {
        1: {"score": 100, "weight": 1.5},  # Yes
        2: {"score": 20, "weight": 1.5}    # No
    },
    "internet_access": {
        1: {"score": 100, "weight": 1.4},  # Yes
        2: {"score": 30, "weight": 1.4}    # No
    },
    "social_media": {
        1: {"score": 95, "weight": 1.1},   # Yes
        2: {"score": 40, "weight": 1.1}    # No
    },
    "business_type": {
        1: {"score": 60, "weight": 1.0},   # Offline
        2: {"score": 85, "weight": 1.0},   # Online
        3: {"score": 100, "weight": 1.0}   # Both
    },
    "business_nature": {
        1: {"score": 75, "weight": 0.9},   # Artificial jewelry
        2: {"score": 85, "weight": 0.9},   # Clothing Designer
        3: {"score": 80, "weight": 0.9},   # Hair Salon
        4: {"score": 70, "weight": 0.9},   # Buying/Selling Clothes
        5: {"score": 65, "weight": 0.9},   # Jute making
        6: {"score": 75, "weight": 0.9}    # Leather bags
    },
    "motivation": {
        1: {"score": 70, "weight": 1.3},   # Not initially interested
        2: {"score": 85, "weight": 1.3},   # Family support
        3: {"score": 100, "weight": 1.3},  # Self-reliant
        4: {"score": 60, "weight": 1.3}    # Other
    },
    "business_age": {
        1: {"score": 60, "weight": 1.1},   # Less than 1 year
        2: {"score": 85, "weight": 1.1},   # 1-5 years
        3: {"score": 95, "weight": 1.1},   # 5-10 years
        4: {"score": 100, "weight": 1.1}   # More than 10 years
    },
    "training_encouragement": {
        1: {"score": 100, "weight": 1.0},  # Enhance skills
        2: {"score": 85, "weight": 1.0},   # Networking
        3: {"score": 90, "weight": 1.0},   # Self-confidence
        4: {"score": 70, "weight": 1.0}    # Other
    },
    "income_before": {
        1: {"score": 30, "weight": 1.2},   # Not earning
        2: {"score": 60, "weight": 1.2},   # Less than 10k
        3: {"score": 80, "weight": 1.2},   # 10-20k
        4: {"score": 90, "weight": 1.2}    # More than 20k
    },
    "income_after": {
        1: {"score": 20, "weight": 1.6},   # Not earning
        2: {"score": 60, "weight": 1.6},   # Less than 10k
        3: {"score": 80, "weight": 1.6},   # 10-20k
        4: {"score": 100, "weight": 1.6}   # More than 20k
    }
}

# Likert scale domain groupings
LIKERT_DOMAINS = {
    "Entrepreneurial Intention": ["ei_1", "ei_2", "ei_3", "ei_4", "ei_5", "ei_6"],
    "Mentorship Support and Motivation": ["msm_1", "msm_2", "msm_3", "msm_4", "msm_5", "msm_6"],
    "Networking": ["net_1", "net_2", "net_3", "net_4", "net_5", "net_6"],
    "Training": ["train_1", "train_2", "train_3", "train_4", "train_5", "train_6", "train_7", "train_8"],
    "Entrepreneurial Education": ["ee_1", "ee_2", "ee_3", "ee_4", "ee_5", "ee_6"],
    "Entrepreneurial Attitude": ["ea_1", "ea_2", "ea_3", "ea_4", "ea_5"],
    "Economic Empowerment": ["econ_1", "econ_2", "econ_3", "econ_4", "econ_5", "econ_6", "econ_7"],
    "Social Empowerment": ["social_1", "social_2", "social_3", "social_4", "social_5", "social_6"]
}

# Resource mapping for recommendations
RESOURCE_MAPPING = {
    "financial_support": [
        {
            "name": "MUDRA Loan (PMMY)",
            "description": "Micro-credit up to ₹10 lakh for working-capital needs",
            "website": "https://www.mudra.org.in/",
            "target_scores": ["Economic Empowerment", "Entrepreneurial Intention"],
            "min_score_threshold": 60,
            "eligibility": "Women entrepreneurs, 18+ years, non-farm sector",
            "support_amount": "Up to ₹10 lakh"
        },
        {
            "name": "Stand-Up India",
            "description": "Bank loan ₹10 lakh-₹1 crore for green-field enterprises",
            "website": "https://www.standupmitra.in/",
            "target_scores": ["Economic Empowerment", "Entrepreneurial Attitude"],
            "min_score_threshold": 65,
            "eligibility": "Women entrepreneurs, at least 51% stake",
            "support_amount": "₹10 lakh - ₹1 crore"
        },
        {
            "name": "TREAD Scheme",
            "description": "30% project grant routed via NGOs for women MSMEs",
            "website": "https://www.nrlm.gov.in/",
            "target_scores": ["Social Empowerment", "Economic Empowerment"],
            "min_score_threshold": 55,
            "eligibility": "Women-led MSMEs through NGO partnerships",
            "support_amount": "30% grant component"
        }
    ],
    "training_programs": [
        {
            "name": "Women Entrepreneurship Development Program (WEDP)",
            "description": "4-week intensive venture-creation bootcamp by NIESBUD",
            "website": "https://www.niesbud.nic.in/",
            "target_scores": ["Entrepreneurial Attitude", "Training"],
            "min_score_threshold": 65,
            "duration": "4 weeks",
            "cost": "Subsidized/Free"
        },
        {
            "name": "Goldman Sachs 10,000 Women (NSRCEL)",
            "description": "3-month scaling program for existing businesses",
            "website": "https://www.nsrcel.org/",
            "target_scores": ["Entrepreneurial Attitude", "Entrepreneurial Intention"],
            "min_score_threshold": 75,
            "duration": "3 months",
            "cost": "Fully funded"
        }
    ],
    "mentorship_networks": [
        {
            "name": "TiE Delhi-NCR Scale-up",
            "description": "18-month high-growth mentoring for founders",
            "website": "https://delhi.tie.org/",
            "target_scores": ["Networking", "Entrepreneurial Intention"],
            "min_score_threshold": 70,
            "type": "Mentorship Program",
            "duration": "18 months"
        },
        {
            "name": "HEN India (Her Entrepreneur Network)",
            "description": "Premium community & events for collaboration",
            "website": "https://www.henindia.com/",
            "target_scores": ["Networking", "Social Empowerment"],
            "min_score_threshold": 65,
            "type": "Community Network",
            "duration": "Annual membership"
        }
    ]
}

# ------------------------------------------------------------------
# 3. Data Processing Functions
# ------------------------------------------------------------------

@st.cache_data
def load_and_process_excel_files(uploaded_files):
    """Load and combine multiple Excel files with error handling."""
    all_data = []
    
    for uploaded_file in uploaded_files:
        try:
            # Read Excel file
            df = pd.read_excel(uploaded_file, engine='openpyxl')
            
            # Add source file information
            df['source_file'] = uploaded_file.name
            all_data.append(df)
            
        except Exception as e:
            st.error(f"Error reading {uploaded_file.name}: {str(e)}")
            continue
    
    if not all_data:
        return None
    
    # Combine all dataframes
    combined_df = pd.concat(all_data, ignore_index=True)
    
    # Standardize column names
    combined_df.columns = combined_df.columns.str.strip()
    
    return combined_df

def calculate_demographic_score(row):
    """Calculate weighted demographic score for a candidate."""
    total_weighted_score = 0
    total_max_weighted_score = 0
    
    for demo_field, scores_config in DEMOGRAPHIC_SCORES.items():
        if demo_field in row and not pd.isna(row[demo_field]):
            try:
                value = int(row[demo_field])
                if value in scores_config:
                    score = scores_config[value]["score"]
                    weight = scores_config[value]["weight"]
                    total_weighted_score += score * weight
                    total_max_weighted_score += 100 * weight  # Max possible score
            except (ValueError, KeyError):
                continue
    
    # Normalize to 0-100 scale
    if total_max_weighted_score > 0:
        return (total_weighted_score / total_max_weighted_score) * 100
    else:
        return 0

def calculate_likert_scores(row):
    """Calculate Likert domain scores for a candidate."""
    domain_scores = {}
    
    for domain, questions in LIKERT_DOMAINS.items():
        scores = []
        for question in questions:
            if question in row and not pd.isna(row[question]):
                try:
                    scores.append(float(row[question]))
                except ValueError:
                    continue
        
        if scores:
            # Convert to 0-100 scale (assuming 1-5 Likert scale)
            domain_scores[domain] = (sum(scores) / len(scores) / 5) * 100
        else:
            domain_scores[domain] = 0
    
    return domain_scores

def calculate_overall_scores(df):
    """Calculate all scores for the entire dataframe."""
    # Map columns to internal names
    mapped_df = df.copy()
    
    # Handle missing mappings gracefully
    for excel_col, internal_col in COLUMN_MAPPING.items():
        if excel_col in df.columns:
            mapped_df[internal_col] = df[excel_col]
    
    results = []
    
    for idx, row in mapped_df.iterrows():
        candidate_id = row.get('Responses', f'Candidate_{idx+1}')
        
        # Calculate demographic score
        demo_score = calculate_demographic_score(row)
        
        # Calculate Likert scores
        likert_scores = calculate_likert_scores(row)
        
        # Calculate overall score
        all_scores = list(likert_scores.values()) + [demo_score]
        overall_score = sum(all_scores) / len(all_scores) if all_scores else 0
        
        result = {
            'candidate_id': candidate_id,
            'demographic_score': demo_score,
            'overall_score': overall_score,
            'location': row.get('location', 'Unknown'),
            **likert_scores
        }
        
        results.append(result)
    
    return pd.DataFrame(results)

# ------------------------------------------------------------------
# 4. Recommendation Engine
# ------------------------------------------------------------------

class EnhancedRecommendationEngine:
    def __init__(self, resource_mapping):
        self.resource_mapping = resource_mapping
    
    def get_strengths_weaknesses(self, scores):
        """Enhanced analysis with performance bands."""
        bands = {"Excellent": 80, "Good": 65, "Average": 50}
        analysis = {"strengths": [], "weaknesses": [], "average": []}
        
        key_domains = ["Entrepreneurial Attitude", "Entrepreneurial Intention", 
                      "Social Empowerment", "Economic Empowerment"]
        
        for domain in key_domains:
            if domain in scores:
                score = scores[domain]
                if score >= bands["Excellent"]:
                    analysis["strengths"].append((domain, score, "Excellent"))
                elif score >= bands["Good"]:
                    analysis["strengths"].append((domain, score, "Good"))
                elif score >= bands["Average"]:
                    analysis["average"].append((domain, score, "Average"))
                else:
                    analysis["weaknesses"].append((domain, score, "Needs Improvement"))
        
        return analysis
    
    def get_peer_recommendations(self, target_candidate, all_scores_df, max_peers=5):
        """Find high-performing peers from same location in weak domains."""
        target_location = target_candidate.get('location', 'Unknown')
        target_weaknesses = self.get_strengths_weaknesses(target_candidate)['weaknesses']
        
        if not target_weaknesses or target_location == 'Unknown':
            return []
        
        # Get candidates from same location
        location_peers = all_scores_df[all_scores_df['location'] == target_location].copy()
        
        # Remove the target candidate
        location_peers = location_peers[
            location_peers['candidate_id'] != target_candidate['candidate_id']
        ]
        
        if location_peers.empty:
            return []
        
        peer_recommendations = []
        
        for weak_domain, weak_score, _ in target_weaknesses:
            if weak_domain in location_peers.columns:
                # Find peers who score well in this weak domain (>75th percentile)
                domain_threshold = location_peers[weak_domain].quantile(0.75)
                
                strong_peers = location_peers[
                    location_peers[weak_domain] >= max(domain_threshold, 70)
                ].copy()
                
                if not strong_peers.empty:
                    # Sort by domain score and overall score
                    strong_peers['combined_score'] = (
                        strong_peers[weak_domain] * 0.7 + 
                        strong_peers['overall_score'] * 0.3
                    )
                    
                    top_peers = strong_peers.nlargest(3, 'combined_score')
                    
                    for _, peer in top_peers.iterrows():
                        peer_recommendations.append({
                            'peer_id': peer['candidate_id'],
                            'location': peer['location'],
                            'strength_domain': weak_domain,
                            'peer_score': peer[weak_domain],
                            'target_score': weak_score,
                            'improvement_potential': peer[weak_domain] - weak_score,
                            'overall_score': peer['overall_score']
                        })
        
        # Remove duplicates and limit results
        seen_peers = set()
        unique_recommendations = []
        
        for rec in sorted(peer_recommendations, 
                         key=lambda x: x['improvement_potential'], reverse=True):
            if rec['peer_id'] not in seen_peers and len(unique_recommendations) < max_peers:
                seen_peers.add(rec['peer_id'])
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def get_resource_recommendations(self, scores):
        """Get resource recommendations based on scores."""
        recommendations = {}
        
        for category, resources in self.resource_mapping.items():
            category_recs = []
            
            for resource in resources:
                target_scores = [scores.get(domain, 0) for domain in resource["target_scores"]]
                avg_score = sum(target_scores) / len(target_scores) if target_scores else 0
                
                if avg_score >= resource["min_score_threshold"]:
                    category_recs.append({
                        **resource,
                        "match_score": round(avg_score, 1)
                    })
            
            recommendations[category] = sorted(category_recs, 
                                             key=lambda x: x["match_score"], reverse=True)
        
        return recommendations

# ------------------------------------------------------------------
# 5. Visualization Functions
# ------------------------------------------------------------------

def create_candidate_dashboard(candidate_scores, peer_recommendations):
    """Create comprehensive dashboard for a candidate."""
    
    # Overall performance gauge
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = candidate_scores['overall_score'],
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Overall Entrepreneurship Score"},
        delta = {'reference': 70},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 70], 'color': "yellow"},
                {'range': [70, 90], 'color': "lightgreen"},
                {'range': [90, 100], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    # Domain comparison radar chart
    key_domains = ["Entrepreneurial Attitude", "Entrepreneurial Intention", 
                   "Social Empowerment", "Economic Empowerment"]
    
    domain_scores = [candidate_scores.get(domain, 0) for domain in key_domains]
    
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=domain_scores,
        theta=key_domains,
        fill='toself',
        name='Current Scores'
    ))
    
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title="Key Domain Performance"
    )
    
    return fig_gauge, fig_radar

def create_peer_comparison_chart(target_candidate, peer_recommendations):
    """Create peer comparison visualization."""
    if not peer_recommendations:
        return None
    
    # Prepare data for comparison
    comparison_data = []
    
    for peer in peer_recommendations:
        comparison_data.append({
            'Peer ID': peer['peer_id'],
            'Domain': peer['strength_domain'],
            'Your Score': peer['target_score'],
            'Peer Score': peer['peer_score'],
            'Gap': peer['improvement_potential']
        })
    
    df_comparison = pd.DataFrame(comparison_data)
    
    # Create grouped bar chart
    fig = px.bar(df_comparison, 
                 x='Peer ID', 
                 y=['Your Score', 'Peer Score'],
                 title="Performance Comparison with Location Peers",
                 barmode='group',
                 color_discrete_map={
                     'Your Score': '#ff7f7f',
                     'Peer Score': '#7fbf7f'
                 })
    
    fig.update_layout(
        xaxis_title="Peer Candidates",
        yaxis_title="Score (%)",
        legend_title="Performance"
    )
    
    return fig

# ------------------------------------------------------------------
# 6. Report Generation Functions
# ------------------------------------------------------------------

def create_full_analysis_report(all_scores_df, recommendations_summary):
    """Create comprehensive Excel report with all candidates."""
    
    with BytesIO() as buffer:
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            # Sheet 1: All candidates summary
            summary_df = all_scores_df[['candidate_id', 'location', 'overall_score', 
                                      'demographic_score', 'Entrepreneurial Attitude',
                                      'Entrepreneurial Intention', 'Social Empowerment', 
                                      'Economic Empowerment']].copy()
            
            summary_df.columns = ['Candidate ID', 'Location', 'Overall Score (%)', 
                                 'Demographics (%)', 'Entrepreneurial Attitude (%)',
                                 'Entrepreneurial Intention (%)', 'Social Empowerment (%)', 
                                 'Economic Empowerment (%)']
            
            summary_df.to_excel(writer, sheet_name='Candidates Summary', index=False)
            
            # Sheet 2: Detailed scores for all domains
            detailed_df = all_scores_df.copy()
            detailed_df.to_excel(writer, sheet_name='Detailed Scores', index=False)
            
            # Sheet 3: Recommendations summary
            recs_data = []
            for candidate_id, recs in recommendations_summary.items():
                for category, resources in recs['resources'].items():
                    for resource in resources:
                        recs_data.append({
                            'Candidate ID': candidate_id,
                            'Category': category.replace('_', ' ').title(),
                            'Resource Name': resource['name'],
                            'Match Score': resource['match_score'],
                            'Website': resource['website']
                        })
            
            if recs_data:
                recs_df = pd.DataFrame(recs_data)
                recs_df.to_excel(writer, sheet_name='Resource Recommendations', index=False)
            
            # Sheet 4: Peer recommendations
            peer_data = []
            for candidate_id, recs in recommendations_summary.items():
                for peer in recs['peers']:
                    peer_data.append({
                        'Candidate ID': candidate_id,
                        'Peer ID': peer['peer_id'],
                        'Shared Location': peer['location'],
                        'Strength Domain': peer['strength_domain'],
                        'Peer Score': peer['peer_score'],
                        'Improvement Potential': peer['improvement_potential']
                    })
            
            if peer_data:
                peer_df = pd.DataFrame(peer_data)
                peer_df.to_excel(writer, sheet_name='Peer Recommendations', index=False)
        
        buffer.seek(0)
        return buffer.getvalue()

# ------------------------------------------------------------------
# 7. Main Streamlit Application
# ------------------------------------------------------------------

def main():
    # Sidebar for file upload
    with st.sidebar:
        st.header("📁 Upload Data Files")
        uploaded_files = st.file_uploader(
            "Choose Excel files (.xlsx, .xls)",
            type=['xlsx', 'xls'],
            accept_multiple_files=True,
            help="Upload one or more Excel files containing candidate data"
        )
        
        st.header("ℹ️ About This System")
        st.markdown("""
        **Enhanced Features:**
        - ✅ Multi-file Excel upload
        - ✅ Candidate selection & analysis  
        - ✅ Location-based peer recommendations
        - ✅ AI-powered resource matching
        - ✅ Comprehensive reporting
        - ✅ Interactive visualizations
        """)
    
    # Main application logic
    if not uploaded_files:
        st.info("👆 Please upload Excel files using the sidebar to begin analysis.")
        
        # Show sample data format
        st.subheader("📋 Expected Data Format")
        st.markdown("""
        Your Excel file should contain columns with these headers:
        
        **Required Columns:**
        - `Responses`: Candidate identifier
        - `Q1_Age` through `Q15_Income After Training/Pressent Income`: Demographic questions
        - `E1` through `E6`: Entrepreneurial Intention ratings (1-5)
        - `M1` through `M6`: Mentorship ratings (1-5)
        - `N1` through `N6`: Networking ratings (1-5)
        - `T1` through `T8`: Training ratings (1-5)
        - `EE1` through `EE6`: Entrepreneurial Education ratings (1-5)
        - `EA1` through `EA5`: Entrepreneurial Attitude ratings (1-5)
        - `Eemp1` through `Eemp7`: Economic Empowerment ratings (1-5)
        - `SE1` through `SE6`: Social Empowerment ratings (1-5)
        - `location`: Candidate location
        """)
        return
    
    # Load and process data
    with st.spinner("📊 Loading and processing data..."):
        combined_df = load_and_process_excel_files(uploaded_files)
    
    if combined_df is None:
        st.error("❌ Failed to load data. Please check your Excel files and try again.")
        return
    
    # Display data summary
    st.success(f"✅ Successfully loaded {len(combined_df)} records from {len(uploaded_files)} file(s)")
    
    # Calculate scores for all candidates
    with st.spinner("🔄 Calculating scores..."):
        all_scores_df = calculate_overall_scores(combined_df)
    
    # Store in session state
    if 'all_scores_df' not in st.session_state:
        st.session_state.all_scores_df = all_scores_df
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs([
        "🏠 Overview", 
        "👤 Individual Analysis", 
        "🤝 Peer Recommendations", 
        "📊 Batch Reports"
    ])
    
    with tab1:
        st.header("📈 Dataset Overview")
        
        # Summary statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Candidates", len(all_scores_df))
        
        with col2:
            avg_score = all_scores_df['overall_score'].mean()
            st.metric("Average Overall Score", f"{avg_score:.1f}%")
        
        with col3:
            top_performer = all_scores_df['overall_score'].max()
            st.metric("Top Performer Score", f"{top_performer:.1f}%")
        
        with col4:
            locations = all_scores_df['location'].nunique()
            st.metric("Unique Locations", locations)
        
        # Distribution charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Overall score distribution
            fig_hist = px.histogram(
                all_scores_df, 
                x='overall_score',
                title="Overall Score Distribution",
                nbins=20,
                color_discrete_sequence=['#1f77b4']
            )
            fig_hist.update_layout(
                xaxis_title="Overall Score (%)",
                yaxis_title="Number of Candidates"
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            # Location-wise performance
            location_avg = all_scores_df.groupby('location')['overall_score'].mean().reset_index()
            location_avg = location_avg.sort_values('overall_score', ascending=False)
            
            fig_bar = px.bar(
                location_avg.head(10), 
                x='location', 
                y='overall_score',
                title="Top 10 Locations by Average Score",
                color='overall_score',
                color_continuous_scale='Viridis'
            )
            fig_bar.update_layout(
                xaxis_title="Location",
                yaxis_title="Average Score (%)"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Data preview
        st.subheader("🔍 Data Preview")
        display_df = all_scores_df[['candidate_id', 'location', 'overall_score', 
                                   'Entrepreneurial Attitude', 'Entrepreneurial Intention',
                                   'Social Empowerment', 'Economic Empowerment']].copy()
        
        # Format scores to 1 decimal place
        numeric_cols = ['overall_score', 'Entrepreneurial Attitude', 'Entrepreneurial Intention',
                       'Social Empowerment', 'Economic Empowerment']
        for col in numeric_cols:
            display_df[col] = display_df[col].round(1)
        
        st.dataframe(display_df, use_container_width=True)
    
    with tab2:
        st.header("👤 Individual Candidate Analysis")
        
        # Candidate selection
        candidate_options = all_scores_df['candidate_id'].tolist()
        selected_candidate_id = st.selectbox(
            "Select a candidate for detailed analysis:",
            candidate_options,
            help="Choose a candidate to view their detailed performance report"
        )
        
        if selected_candidate_id:
            # Get candidate data
            candidate_data = all_scores_df[
                all_scores_df['candidate_id'] == selected_candidate_id
            ].iloc[0].to_dict()
            
            # Initialize recommendation engine
            rec_engine = EnhancedRecommendationEngine(RESOURCE_MAPPING)
            
            # Get analysis
            strengths_weaknesses = rec_engine.get_strengths_weaknesses(candidate_data)
            resource_recommendations = rec_engine.get_resource_recommendations(candidate_data)
            peer_recommendations = rec_engine.get_peer_recommendations(
                candidate_data, all_scores_df
            )
            
            # Display candidate info
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.info(f"**Candidate:** {selected_candidate_id}")
            
            with col2:
                st.info(f"**Location:** {candidate_data['location']}")
            
            with col3:
                st.info(f"**Overall Score:** {candidate_data['overall_score']:.1f}%")
            
            # Visualizations
            col1, col2 = st.columns(2)
            
            with col1:
                fig_gauge, fig_radar = create_candidate_dashboard(candidate_data, peer_recommendations)
                st.plotly_chart(fig_gauge, use_container_width=True)
            
            with col2:
                st.plotly_chart(fig_radar, use_container_width=True)
            
            # Strengths and weaknesses
            st.subheader("💪 Strengths & Areas for Improvement")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.success("**Key Strengths**")
                if strengths_weaknesses['strengths']:
                    for domain, score, level in strengths_weaknesses['strengths']:
                        st.write(f"✅ **{domain}**: {score:.1f}% ({level})")
                else:
                    st.write("No domains identified as key strengths")
            
            with col2:
                st.error("**Areas for Improvement**")
                if strengths_weaknesses['weaknesses']:
                    for domain, score, level in strengths_weaknesses['weaknesses']:
                        st.write(f"🎯 **{domain}**: {score:.1f}% ({level})")
                else:
                    st.write("No critical improvement areas identified")
            
            # Resource recommendations
            st.subheader("🎁 Recommended Resources")
            
            for category, resources in resource_recommendations.items():
                if resources:
                    with st.expander(f"💼 {category.replace('_', ' ').title()} ({len(resources)} matches)"):
                        for resource in resources:
                            st.markdown(f"""
                            **[{resource['name']}]({resource['website']})** ({resource['match_score']}% match)
                            
                            {resource['description']}
                            
                            📋 **Eligibility:** {resource.get('eligibility', 'See website for details')}
                            
                            💰 **Support:** {resource.get('support_amount', resource.get('duration', 'See website'))}
                            
                            ---
                            """)
    
    with tab3:
        st.header("🤝 Peer Network Recommendations")
        
        # Candidate selection for peer analysis
        peer_candidate_id = st.selectbox(
            "Select candidate for peer recommendations:",
            candidate_options,
            help="Find high-performing peers from the same location",
            key="peer_candidate_select"
        )
        
        if peer_candidate_id:
            # Get candidate data
            candidate_data = all_scores_df[
                all_scores_df['candidate_id'] == peer_candidate_id
            ].iloc[0].to_dict()
            
            # Get peer recommendations
            rec_engine = EnhancedRecommendationEngine(RESOURCE_MAPPING)
            peer_recommendations = rec_engine.get_peer_recommendations(
                candidate_data, all_scores_df
            )
            
            st.subheader(f"🎯 Peer Recommendations for {peer_candidate_id}")
            st.markdown(f"**Location:** {candidate_data['location']}")
            
            if peer_recommendations:
                # Peer comparison visualization
                fig_peer_comparison = create_peer_comparison_chart(
                    candidate_data, peer_recommendations
                )
                
                if fig_peer_comparison:
                    st.plotly_chart(fig_peer_comparison, use_container_width=True)
                
                # Detailed peer information
                st.subheader("📋 Detailed Peer Analysis")
                
                for i, peer in enumerate(peer_recommendations, 1):
                    with st.expander(f"Peer #{i}: {peer['peer_id']} - {peer['strength_domain']}"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Peer's Score", f"{peer['peer_score']:.1f}%")
                        
                        with col2:
                            st.metric("Your Score", f"{peer['target_score']:.1f}%")
                        
                        with col3:
                            st.metric("Gap to Close", f"{peer['improvement_potential']:.1f}%")
                        
                        st.markdown(f"""
                        **Strength Area:** {peer['strength_domain']}
                        
                        **Why connect with this peer:**
                        - They excel in {peer['strength_domain']} where you could improve
                        - Located in {peer['location']} (same as you)
                        - Overall performance score: {peer['overall_score']:.1f}%
                        
                        **Potential learning opportunities:**
                        - Best practices in {peer['strength_domain'].lower()}
                        - Local networking and resource sharing
                        - Mentorship and collaboration possibilities
                        """)
            else:
                st.info(f"""
                🔍 **No peer recommendations found**
                
                This could be because:
                - No other candidates in location '{candidate_data['location']}'
                - No peers with significantly higher scores in your weak areas
                - You're already performing well across all domains
                
                Consider:
                - Connecting with top performers from other locations
                - Focusing on resource recommendations instead
                - Sharing your expertise with others in your location
                """)
    
    with tab4:
        st.header("📊 Comprehensive Batch Reports")
        
        # Generate comprehensive recommendations for all candidates
        if st.button("🔄 Generate Full Analysis Report", type="primary"):
            
            with st.spinner("🔍 Analyzing all candidates and generating recommendations..."):
                rec_engine = EnhancedRecommendationEngine(RESOURCE_MAPPING)
                recommendations_summary = {}
                
                progress_bar = st.progress(0)
                
                for idx, (_, candidate_row) in enumerate(all_scores_df.iterrows()):
                    candidate_data = candidate_row.to_dict()
                    candidate_id = candidate_data['candidate_id']
                    
                    # Get recommendations
                    resource_recs = rec_engine.get_resource_recommendations(candidate_data)
                    peer_recs = rec_engine.get_peer_recommendations(candidate_data, all_scores_df)
                    
                    recommendations_summary[candidate_id] = {
                        'resources': resource_recs,
                        'peers': peer_recs
                    }
                    
                    # Update progress
                    progress_bar.progress((idx + 1) / len(all_scores_df))
            
            # Store in session state
            st.session_state.recommendations_summary = recommendations_summary
            
            st.success("✅ Analysis complete! Reports are ready for download.")
        
        # Download options
        if 'recommendations_summary' in st.session_state:
            st.subheader("📥 Download Reports")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📊 Download Full Excel Report"):
                    excel_data = create_full_analysis_report(
                        all_scores_df, 
                        st.session_state.recommendations_summary
                    )
                    
                    st.download_button(
                        label="💾 Download Complete Analysis",
                        data=excel_data,
                        file_name=f"Women_Entrepreneurship_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
            
            with col2:
                # Summary statistics
                total_recommendations = sum(
                    len(data['resources']['financial_support']) + 
                    len(data['resources']['training_programs']) + 
                    len(data['resources']['mentorship_networks']) + 
                    len(data['peers'])
                    for data in st.session_state.recommendations_summary.values()
                )
                
                st.info(f"""
                **Report Summary:**
                - 📊 {len(all_scores_df)} candidates analyzed
                - 🎯 {total_recommendations} total recommendations generated
                - 📍 {all_scores_df['location'].nunique()} locations covered
                - 📈 {len([c for c in all_scores_df['overall_score'] if c >= 70])} high performers (≥70%)
                """)

if __name__ == "__main__":
    main()
