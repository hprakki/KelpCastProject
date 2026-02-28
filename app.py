"""
KelpCast - Kelp Restoration Site Selection Dashboard
Clean, Notion-inspired design with AI chat assistant.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from streamlit_folium import st_folium
from datetime import datetime
import io
from reportlab.lib import colors as pdf_colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from data_fetcher import (
    get_all_sites, get_site_by_id, get_historical_sst, get_historical_cuti,
    get_planting_risk_calendar, get_suitability_rating, get_confidence_level
)

# Page config
st.set_page_config(
    page_title="KelpCast",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Notion-inspired colors
colors = {
    'bg': '#ffffff',
    'bg_secondary': '#f7f6f3',
    'bg_hover': '#f1f1ef',
    'text': '#37352f',
    'text_secondary': '#787774',
    'text_light': '#9b9a97',
    'border': '#e9e9e7',
    'accent': '#2eaadc',
    'green': '#0f7b6c',
    'green_bg': '#dbeddb',
    'yellow': '#cb912f',
    'yellow_bg': '#fdecc8',
    'red': '#e03e3e',
    'red_bg': '#ffe2dd',
    'blue': '#2eaadc',
    'blue_bg': '#d3e5ef',
}

# Clean Notion-style CSS
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    .stApp {{
        background: {colors['bg']};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    
    #MainMenu, footer, header {{visibility: hidden;}}
    .block-container {{padding: 2rem 3rem; max-width: 1400px;}}
    
    /* Typography */
    h1, h2, h3 {{
        color: {colors['text']};
        font-weight: 600;
    }}
    
    .page-title {{
        font-size: 2.5rem;
        font-weight: 700;
        color: {colors['text']};
        margin-bottom: 0.25rem;
    }}
    
    .page-subtitle {{
        font-size: 1.1rem;
        color: {colors['text_secondary']};
        margin-bottom: 2rem;
    }}
    
    .section-title {{
        font-size: 1.25rem;
        font-weight: 600;
        color: {colors['text']};
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid {colors['border']};
    }}
    
    .helper-text {{
        color: {colors['text_secondary']};
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }}
    
    /* Cards */
    .card {{
        background: {colors['bg']};
        border: 1px solid {colors['border']};
        border-radius: 8px;
        padding: 1.25rem;
        margin-bottom: 0.75rem;
        transition: background 0.15s;
    }}
    
    .card:hover {{
        background: {colors['bg_hover']};
    }}
    
    .card-selected {{
        background: {colors['blue_bg']};
        border-color: {colors['accent']};
    }}
    
    /* Answer boxes */
    .answer-box {{
        background: {colors['bg_secondary']};
        border-radius: 8px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }}
    
    .answer-label {{
        font-size: 0.75rem;
        font-weight: 600;
        color: {colors['text_secondary']};
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
    }}
    
    .answer-value {{
        font-size: 1.5rem;
        font-weight: 600;
        color: {colors['text']};
    }}
    
    .answer-detail {{
        font-size: 0.85rem;
        color: {colors['text_secondary']};
        margin-top: 0.25rem;
    }}
    
    /* Status badges */
    .badge {{
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: 500;
    }}
    
    .badge-green {{background: {colors['green_bg']}; color: {colors['green']};}}
    .badge-yellow {{background: {colors['yellow_bg']}; color: {colors['yellow']};}}
    .badge-red {{background: {colors['red_bg']}; color: {colors['red']};}}
    .badge-blue {{background: {colors['blue_bg']}; color: {colors['blue']};}}
    
    /* Callout boxes */
    .callout {{
        border-radius: 6px;
        padding: 1rem 1.25rem;
        margin: 1rem 0;
        display: flex;
        gap: 0.75rem;
        align-items: flex-start;
    }}
    
    .callout-success {{background: {colors['green_bg']};}}
    .callout-warning {{background: {colors['yellow_bg']};}}
    .callout-error {{background: {colors['red_bg']};}}
    .callout-info {{background: {colors['blue_bg']};}}
    
    .callout-icon {{font-size: 1.25rem;}}
    .callout-text {{color: {colors['text']}; font-size: 0.9rem;}}
    
    /* Metrics */
    .metric {{
        text-align: center;
        padding: 1rem;
    }}
    
    .metric-value {{
        font-size: 1.75rem;
        font-weight: 700;
        color: {colors['text']};
    }}
    
    .metric-label {{
        font-size: 0.75rem;
        color: {colors['text_secondary']};
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 0.25rem;
    }}
    
    /* Site list */
    .site-item {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        margin-bottom: 0.25rem;
        cursor: pointer;
        transition: background 0.1s;
    }}
    
    .site-item:hover {{
        background: {colors['bg_hover']};
    }}
    
    .site-item-selected {{
        background: {colors['blue_bg']};
    }}
    
    .site-name {{
        font-weight: 500;
        color: {colors['text']};
    }}
    
    .site-region {{
        font-size: 0.85rem;
        color: {colors['text_secondary']};
    }}
    
    .site-score {{
        font-weight: 600;
        font-size: 1.1rem;
    }}
    
    /* Buttons */
    .stButton > button {{
        background: {colors['text']};
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.6rem 1rem;
        font-weight: 500;
        font-size: 0.9rem;
    }}
    
    .stButton > button:hover {{
        background: {colors['text_secondary']};
    }}
    
    /* Selectbox */
    .stSelectbox > div > div {{
        background: {colors['bg']};
        border: 1px solid {colors['border']};
        border-radius: 6px;
    }}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        background: transparent;
        gap: 0;
        border-bottom: 1px solid {colors['border']};
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        color: {colors['text_secondary']};
        border-radius: 0;
        padding: 0.75rem 1rem;
        font-weight: 500;
        border-bottom: 2px solid transparent;
    }}
    
    .stTabs [aria-selected="true"] {{
        color: {colors['text']};
        border-bottom: 2px solid {colors['text']};
        background: transparent;
    }}
    
    /* Chat */
    .chat-container {{
        background: {colors['bg_secondary']};
        border-radius: 8px;
        padding: 1rem;
        max-height: 400px;
        overflow-y: auto;
    }}
    
    .chat-message {{
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }}
    
    .chat-user {{
        background: {colors['blue_bg']};
        margin-left: 2rem;
    }}
    
    .chat-assistant {{
        background: {colors['bg']};
        border: 1px solid {colors['border']};
        margin-right: 2rem;
    }}
    
    /* Divider */
    hr {{
        border: none;
        border-top: 1px solid {colors['border']};
        margin: 2rem 0;
    }}
    
    /* Streamlit chat styling */
    .stChatMessage {{
        background: {colors['bg_secondary']} !important;
        border-radius: 12px !important;
        padding: 0.75rem 1rem !important;
        margin-bottom: 0.75rem !important;
    }}
    
    [data-testid="stChatMessageContent"] {{
        background: transparent !important;
    }}
    
    .stChatInputContainer {{
        border: 1px solid {colors['border']} !important;
        border-radius: 24px !important;
        padding: 0.25rem !important;
    }}
    
    .stChatInputContainer input {{
        border: none !important;
    }}
    
    [data-testid="stChatInput"] {{
        border-radius: 24px !important;
    }}
</style>
""", unsafe_allow_html=True)


# ========== HELPER FUNCTIONS ==========

def get_color(score):
    if score >= 75: return colors['green']
    elif score >= 55: return colors['yellow']
    else: return colors['red']

def get_badge_class(score):
    if score >= 75: return "badge-green"
    elif score >= 55: return "badge-yellow"
    else: return "badge-red"

def make_temp_chart(site):
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    temps = site['monthly_sst']
    
    fig = go.Figure()
    
    # Optimal zone
    fig.add_hrect(y0=12, y1=15, fillcolor="rgba(15, 123, 108, 0.1)", line_width=0)
    
    # Line
    fig.add_trace(go.Scatter(
        x=months, y=temps,
        mode='lines+markers',
        line=dict(color=colors['accent'], width=2),
        marker=dict(size=8, color=[colors['green'] if t <= 15 else colors['yellow'] if t <= 17 else colors['red'] for t in temps]),
        fill='tozeroy',
        fillcolor='rgba(46, 170, 220, 0.08)',
        hovertemplate='%{x}: %{y:.1f}°C<extra></extra>'
    ))
    
    # Threshold
    fig.add_hline(y=17, line_dash="dash", line_color=colors['red'], line_width=1,
                  annotation_text="Stress threshold", annotation_position="right",
                  annotation_font_color=colors['text_secondary'], annotation_font_size=11)
    
    fig.update_layout(
        xaxis=dict(tickfont=dict(color=colors['text_secondary'], size=11), showgrid=False),
        yaxis=dict(title="°C", tickfont=dict(color=colors['text_secondary'], size=11), 
                   gridcolor=colors['border'], range=[10, 20]),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=280,
        margin=dict(l=40, r=20, t=20, b=40),
        showlegend=False,
        hovermode='x unified'
    )
    return fig


def make_trend_chart(sst_df, site):
    yearly = sst_df.groupby('year')['sst'].mean().reset_index()
    
    fig = go.Figure()
    
    # Historical
    fig.add_trace(go.Scatter(
        x=yearly['year'], y=yearly['sst'],
        mode='lines+markers',
        line=dict(color=colors['accent'], width=2),
        marker=dict(size=5),
        name='Historical'
    ))
    
    # Trend
    z = np.polyfit(yearly['year'], yearly['sst'], 1)
    trend_y = np.poly1d(z)(yearly['year'])
    fig.add_trace(go.Scatter(
        x=yearly['year'], y=trend_y,
        mode='lines',
        line=dict(color=colors['text_secondary'], width=1, dash='dash'),
        name='Trend'
    ))
    
    # Projection
    future = list(range(yearly['year'].max() + 1, yearly['year'].max() + 11))
    future_y = [z[0] * y + z[1] for y in future]
    fig.add_trace(go.Scatter(
        x=future, y=future_y,
        mode='lines',
        line=dict(color=colors['yellow'], width=2, dash='dot'),
        name='Projected'
    ))
    
    fig.add_hline(y=17, line_dash="dash", line_color=colors['red'], line_width=1)
    
    fig.update_layout(
        xaxis=dict(title="Year", tickfont=dict(color=colors['text_secondary'], size=11), gridcolor=colors['border']),
        yaxis=dict(title="Summer SST (°C)", tickfont=dict(color=colors['text_secondary'], size=11), gridcolor=colors['border']),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=300,
        margin=dict(l=50, r=20, t=20, b=50),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, font=dict(size=11))
    )
    return fig


def make_calendar(calendar_df):
    color_map = {
        'Optimal': colors['green'],
        'Cold': colors['accent'],
        'Moderate': colors['yellow'],
        'High': colors['red']
    }
    bar_colors = [color_map[r] for r in calendar_df['risk_level']]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=calendar_df['month_name'],
        y=[1] * 12,
        marker_color=bar_colors,
        text=[f"{row['sst']:.0f}°" for _, row in calendar_df.iterrows()],
        textposition='inside',
        textfont=dict(color='white', size=11),
        hovertemplate='%{x}: %{customdata}<extra></extra>',
        customdata=calendar_df['risk_level']
    ))
    
    fig.update_layout(
        xaxis=dict(tickfont=dict(color=colors['text_secondary'], size=10)),
        yaxis=dict(visible=False),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=80,
        margin=dict(l=0, r=0, t=5, b=25),
        bargap=0.15
    )
    return fig


def generate_chat_response(question, site, all_sites):
    """Generate AI-like response to user questions."""
    q = question.lower()
    
    # Site comparison questions
    if 'best' in q or 'top' in q or 'recommend' in q:
        top3 = all_sites.head(3)
        return f"""Based on my analysis, the **top 3 sites** are:

1. **{top3.iloc[0]['name']}** — Score: {top3.iloc[0]['suitability_score']}/100
2. **{top3.iloc[1]['name']}** — Score: {top3.iloc[1]['suitability_score']}/100  
3. **{top3.iloc[2]['name']}** — Score: {top3.iloc[2]['suitability_score']}/100

These sites have the best combination of cool water temperatures, stable conditions, and historical kelp presence."""

    # Temperature questions
    elif 'temperature' in q or 'temp' in q or 'warm' in q or 'cold' in q or 'hot' in q:
        return f"""**{site['name']}** has a summer average of **{site['summer_mean_sst']}°C**.

{'This is excellent for kelp — well within the optimal 12-15°C range.' if site['summer_mean_sst'] <= 15 else 'This is good, though slightly above the ideal 12-15°C range.' if site['summer_mean_sst'] <= 16.5 else 'This is on the warm side. Kelp may experience some stress during peak summer.' if site['summer_mean_sst'] <= 17.5 else 'This is concerning — close to the thermal stress threshold of 17-18°C.'}

The peak temperature reaches {site['max_sst']}°C in late summer."""

    # When to plant
    elif 'when' in q or 'plant' in q or 'month' in q or 'time' in q:
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        optimal = [months[m-1] for m in site['optimal_months']] if site['optimal_months'] else []
        stress = [months[m-1] for m in site['stress_months']] if site['stress_months'] else []
        
        if optimal:
            return f"""For **{site['name']}**, I recommend planting in **{optimal[0]}–{optimal[-1] if len(optimal) > 1 else optimal[0]}**.

During these months, water temperatures are in the ideal 12-15°C range, giving kelp the best chance to establish strong holdfasts before summer heat.

{'**Avoid:** ' + ', '.join(stress) + ' — temperatures exceed 17°C.' if stress else 'Good news: no months exceed the stress threshold at this site!'}"""
        else:
            return f"""This site has a narrow optimal window. I'd suggest **November–February** when water is coolest.

Be prepared for some thermal stress during summer months."""

    # Long-term / viability
    elif 'long' in q or 'year' in q or 'future' in q or 'viable' in q or 'last' in q:
        years = site['years_until_marginal']
        warming = site['warming_rate']
        
        if years >= 50:
            outlook = "excellent"
            detail = "This site should remain suitable for kelp for many decades."
        elif years >= 20:
            outlook = "good"
            detail = "Viable for medium to long-term projects."
        else:
            outlook = "concerning"
            detail = "May become unsuitable within typical grant/project cycles."
        
        return f"""**Long-term outlook: {outlook.upper()}**

At the current warming rate of +{warming:.3f}°C/year, **{site['name']}** is projected to remain viable for approximately **{years if years < 200 else '100+'}** years before summer temperatures consistently exceed kelp tolerance.

{detail}"""

    # Score / suitability
    elif 'score' in q or 'suitable' in q or 'good' in q or 'rate' in q:
        rating = get_suitability_rating(site['suitability_score'])
        return f"""**{site['name']}** has a suitability score of **{site['suitability_score']}/100** ({rating}).

**Score breakdown:**
- Thermal stress: {site['sst_score']}/100
- Temperature stability: {site['stability_score']}/100  
- Nutrient availability: {site['cuti_score']}/100
- Historical kelp presence: {site['kelp_score']}/100

{'This is one of the best sites on the California coast!' if site['suitability_score'] >= 85 else 'A solid candidate for restoration.' if site['suitability_score'] >= 70 else 'Viable but with some considerations.' if site['suitability_score'] >= 55 else 'This site has significant challenges.'}"""

    # Why this site
    elif 'why' in q:
        pros = []
        cons = []
        
        if site['summer_mean_sst'] <= 15.5: pros.append("excellent summer temperatures")
        elif site['summer_mean_sst'] >= 17: cons.append("warm summer temperatures")
        
        if site['thermal_stability'] >= 70: pros.append("stable thermal conditions")
        elif site['thermal_stability'] < 50: cons.append("variable temperatures")
        
        if site['summer_cuti'] >= 1.0: pros.append("strong upwelling (nutrients)")
        elif site['summer_cuti'] < 0.6: cons.append("limited upwelling")
        
        if site['kelp_presence'] >= 0.8: pros.append("strong historical kelp presence")
        
        response = f"**{site['name']}**\n\n"
        if pros:
            response += "**Strengths:** " + ", ".join(pros) + "\n\n"
        if cons:
            response += "**Considerations:** " + ", ".join(cons) + "\n\n"
        
        confidence, conf_text = get_confidence_level(site)
        response += f"**Overall:** {conf_text}"
        
        return response

    # Compare sites
    elif 'compare' in q or 'vs' in q or 'versus' in q or 'difference' in q:
        top = all_sites.iloc[0]
        return f"""**Comparing {site['name']} to the top-ranked site ({top['name']}):**

| Metric | {site['name'].split(' - ')[-1]} | {top['name'].split(' - ')[-1]} |
|--------|---------|---------|
| Score | {site['suitability_score']} | {top['suitability_score']} |
| Summer SST | {site['summer_mean_sst']}°C | {top['summer_mean_sst']}°C |
| Stability | {site['thermal_stability']} | {top['thermal_stability']} |
| Viability | ~{site['years_until_marginal']}yr | ~{top['years_until_marginal']}yr |

{'Your selected site is actually the top-ranked site!' if site['id'] == top['id'] else f"The main difference is {('temperature — ' + top['name'].split(' - ')[-1] + ' is cooler') if top['summer_mean_sst'] < site['summer_mean_sst'] else 'overall conditions favor ' + top['name'].split(' - ')[-1]}."}"""

    # Default
    else:
        return f"""I can help you with questions about **{site['name']}** or kelp restoration sites in general. Try asking:

• "What's the best site for restoration?"
• "When should I plant at this site?"
• "Is the temperature okay here?"
• "How long will this site stay viable?"
• "Why is this site good/bad?"
• "Compare this to the top site"

What would you like to know?"""


def generate_pdf(site):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, spaceAfter=15, alignment=1)
    heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontSize=12, spaceBefore=12, spaceAfter=6, textColor=pdf_colors.HexColor('#37352f'))
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, spaceAfter=6)
    
    elements = []
    
    elements.append(Paragraph("KelpCast Site Report", title_style))
    elements.append(Paragraph(f"{datetime.now().strftime('%B %d, %Y')}", body_style))
    elements.append(Spacer(1, 10))
    
    rating = get_suitability_rating(site['suitability_score'])
    confidence, conf_text = get_confidence_level(site)
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    optimal = [months[m-1] for m in site['optimal_months']] if site['optimal_months'] else ['—']
    
    elements.append(Paragraph("Summary", heading_style))
    data = [
        ['Site', site['name']],
        ['Region', site['region']],
        ['Coordinates', f"{site['lat']:.2f}°N, {abs(site['lon']):.2f}°W"],
        ['Score', f"{site['suitability_score']}/100 ({rating})"],
        ['Confidence', confidence],
        ['Summer Temp', f"{site['summer_mean_sst']}°C"],
        ['Best Months', ', '.join(optimal)],
        ['Viable For', f"~{site['years_until_marginal'] if site['years_until_marginal'] < 200 else '100+'} years"],
    ]
    
    table = Table(data, colWidths=[1.5*inch, 4*inch])
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, pdf_colors.HexColor('#e9e9e7')),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('BACKGROUND', (0, 0), (0, -1), pdf_colors.HexColor('#f7f6f3')),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("Assessment", heading_style))
    elements.append(Paragraph(conf_text, body_style))
    
    elements.append(Spacer(1, 15))
    elements.append(Paragraph("Data: NOAA MUR SST, CUTI, CA Kelp Recovery Project", 
                              ParagraphStyle('Footer', fontSize=8, textColor=pdf_colors.gray, alignment=1)))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


# ========== LOAD DATA ==========
@st.cache_data
def load_sites():
    return get_all_sites()

sites_df = load_sites()

# Session state
if 'selected_site_id' not in st.session_state:
    st.session_state.selected_site_id = sites_df.iloc[0]['id']
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

selected_site = sites_df[sites_df['id'] == st.session_state.selected_site_id].iloc[0].to_dict()


# ========== HEADER ==========
st.markdown('<div class="page-title">🌿 KelpCast</div>', unsafe_allow_html=True)
st.markdown('<div class="page-subtitle">Find the best places to restore kelp forests on the California coast</div>', unsafe_allow_html=True)

# Summary section
st.markdown(f"""
<div style="background: {colors['bg_secondary']}; border-radius: 12px; padding: 1.5rem; margin: 1.5rem 0 2rem 0;">
    <div style="display: flex; gap: 1rem; align-items: flex-start; margin-bottom: 1rem;">
        <span style="font-size: 1.5rem;">🎯</span>
        <div>
            <h3 style="margin: 0 0 0.5rem 0; color: {colors['text']}; font-size: 1.1rem;">Why this matters</h3>
            <p style="margin: 0; color: {colors['text_secondary']}; font-size: 0.95rem; line-height: 1.6;">
                Kelp forests are collapsing along California's coast due to warming oceans. Restoration efforts often fail because teams plant in the wrong locations or at the wrong times. <strong>KelpCast uses ocean temperature and upwelling data to predict which sites will support healthy kelp—now and in the future.</strong>
            </p>
        </div>
    </div>
    <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-top: 1rem;">
        <div style="text-align: center; padding: 0.75rem; background: {colors['bg']}; border-radius: 8px;">
            <div style="font-size: 1.25rem; margin-bottom: 0.25rem;">📍</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: {colors['text']};">Where to plant</div>
            <div style="font-size: 0.75rem; color: {colors['text_secondary']};">Ranked by thermal suitability</div>
        </div>
        <div style="text-align: center; padding: 0.75rem; background: {colors['bg']}; border-radius: 8px;">
            <div style="font-size: 1.25rem; margin-bottom: 0.25rem;">📅</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: {colors['text']};">When to plant</div>
            <div style="font-size: 0.75rem; color: {colors['text_secondary']};">Optimal windows & risk periods</div>
        </div>
        <div style="text-align: center; padding: 0.75rem; background: {colors['bg']}; border-radius: 8px;">
            <div style="font-size: 1.25rem; margin-bottom: 0.25rem;">📈</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: {colors['text']};">Long-term viability</div>
            <div style="font-size: 0.75rem; color: {colors['text_secondary']};">Warming trends & projections</div>
        </div>
        <div style="text-align: center; padding: 0.75rem; background: {colors['bg']}; border-radius: 8px;">
            <div style="font-size: 1.25rem; margin-bottom: 0.25rem;">📄</div>
            <div style="font-size: 0.8rem; font-weight: 600; color: {colors['text']};">Justify your choice</div>
            <div style="font-size: 0.75rem; color: {colors['text_secondary']};">Exportable reports for funders</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ========== MAIN LAYOUT ==========
left_col, right_col = st.columns([2, 1])

with left_col:
    # Map
    st.markdown('<div class="section-title">📍 Site Map</div>', unsafe_allow_html=True)
    
    m = folium.Map(location=[36.5, -121.5], zoom_start=6, tiles='CartoDB positron')
    
    for _, site in sites_df.iterrows():
        score = site['suitability_score']
        color = get_color(score)
        is_selected = site['id'] == st.session_state.selected_site_id
        
        folium.CircleMarker(
            location=[site['lat'], site['lon']],
            radius=12 if is_selected else 7,
            popup=f"<b>{site['name']}</b><br>Score: {score}",
            color='#37352f' if is_selected else color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            weight=3 if is_selected else 1
        ).add_to(m)
    
    map_data = st_folium(m, width=None, height=400, use_container_width=True)
    
    if map_data and map_data.get('last_object_clicked'):
        click = map_data['last_object_clicked']
        if isinstance(click, dict) and 'lat' in click:
            closest = sites_df.iloc[((sites_df['lat'] - click['lat'])**2 + (sites_df['lon'] - click['lng'])**2).idxmin()]
            if closest['id'] != st.session_state.selected_site_id:
                st.session_state.selected_site_id = closest['id']
                st.rerun()
    
    # Refresh selected site
    selected_site = sites_df[sites_df['id'] == st.session_state.selected_site_id].iloc[0].to_dict()
    
    # Selected site details
    st.markdown("---")
    
    score = selected_site['suitability_score']
    rating = get_suitability_rating(score)
    badge_class = get_badge_class(score)
    
    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
        <div>
            <h2 style="margin: 0; color: {colors['text']};">{selected_site['name']}</h2>
            <p style="color: {colors['text_secondary']}; margin: 0.25rem 0 0 0;">{selected_site['region']} · {selected_site['lat']:.2f}°N, {abs(selected_site['lon']):.2f}°W</p>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 2rem; font-weight: 700; color: {colors['text']};">{score}</div>
            <span class="badge {badge_class}">{rating}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Key answers
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    optimal = [months[m-1] for m in selected_site['optimal_months']] if selected_site['optimal_months'] else []
    optimal_text = f"{optimal[0]}–{optimal[-1]}" if len(optimal) > 1 else (optimal[0] if optimal else "Limited")
    years = selected_site['years_until_marginal']
    
    a1, a2, a3 = st.columns(3)
    
    with a1:
        sst_color = colors['green'] if selected_site['summer_mean_sst'] <= 15.5 else colors['yellow'] if selected_site['summer_mean_sst'] <= 17 else colors['red']
        st.markdown(f"""
        <div class="answer-box">
            <div class="answer-label">Summer Temperature</div>
            <div class="answer-value" style="color: {sst_color};">{selected_site['summer_mean_sst']}°C</div>
            <div class="answer-detail">{'Ideal for kelp' if selected_site['summer_mean_sst'] <= 15.5 else 'Acceptable' if selected_site['summer_mean_sst'] <= 17 else 'May cause stress'}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with a2:
        st.markdown(f"""
        <div class="answer-box">
            <div class="answer-label">Best Planting Time</div>
            <div class="answer-value">{optimal_text}</div>
            <div class="answer-detail">When water is 12-15°C</div>
        </div>
        """, unsafe_allow_html=True)
    
    with a3:
        years_color = colors['green'] if years >= 50 else colors['yellow'] if years >= 15 else colors['red']
        st.markdown(f"""
        <div class="answer-box">
            <div class="answer-label">Viable For</div>
            <div class="answer-value" style="color: {years_color};">~{years if years < 200 else '100+'}yr</div>
            <div class="answer-detail">{'Excellent outlook' if years >= 50 else 'Good for projects' if years >= 15 else 'Short-term only'}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Confidence callout
    confidence, conf_text = get_confidence_level(selected_site)
    callout_class = "callout-success" if confidence == "High" else "callout-warning" if confidence == "Medium" else "callout-error"
    icon = "✅" if confidence == "High" else "⚠️" if confidence == "Medium" else "❌"
    
    st.markdown(f"""
    <div class="callout {callout_class}">
        <span class="callout-icon">{icon}</span>
        <span class="callout-text"><b>{confidence} confidence:</b> {conf_text}</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Detail tabs
    tab1, tab2, tab3 = st.tabs(["Temperature", "Planting Calendar", "Long-term Trend"])
    
    with tab1:
        st.plotly_chart(make_temp_chart(selected_site), use_container_width=True)
        
        st.markdown(f"""
        <div style="display: flex; gap: 2rem; justify-content: center; color: {colors['text_secondary']}; font-size: 0.85rem;">
            <span>🟢 Optimal (≤15°C)</span>
            <span>🟡 Warm (15-17°C)</span>
            <span>🔴 Stress (>17°C)</span>
        </div>
        """, unsafe_allow_html=True)
    
    with tab2:
        planting_month = st.select_slider("If I plant in:", options=list(range(1, 13)), 
                                          format_func=lambda x: months[x-1], value=11)
        
        calendar_df = get_planting_risk_calendar(selected_site, planting_month)
        st.plotly_chart(make_calendar(calendar_df), use_container_width=True)
        
        high_stress = len(calendar_df[calendar_df['risk_level'] == 'High'])
        if high_stress >= 3:
            st.markdown(f'<div class="callout callout-error"><span class="callout-icon">⚠️</span><span class="callout-text">{high_stress} months of high stress — consider a different time</span></div>', unsafe_allow_html=True)
        elif high_stress > 0:
            st.markdown(f'<div class="callout callout-warning"><span class="callout-icon">⚠️</span><span class="callout-text">{high_stress} month(s) of stress — plan for monitoring</span></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="callout callout-success"><span class="callout-icon">✓</span><span class="callout-text">No high-stress months with this timing</span></div>', unsafe_allow_html=True)
    
    with tab3:
        sst_history = get_historical_sst(selected_site, years=20)
        st.plotly_chart(make_trend_chart(sst_history, selected_site), use_container_width=True)
        
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="metric"><div class="metric-value">+{selected_site["warming_rate"]:.2f}°C</div><div class="metric-label">per year</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric"><div class="metric-value">{selected_site["years_until_marginal"] if selected_site["years_until_marginal"] < 200 else "100+"}</div><div class="metric-label">years viable</div></div>', unsafe_allow_html=True)
        with m3:
            proj = selected_site['summer_mean_sst'] + (selected_site['warming_rate'] * 10)
            st.markdown(f'<div class="metric"><div class="metric-value">{proj:.1f}°C</div><div class="metric-label">2036 projected</div></div>', unsafe_allow_html=True)


with right_col:
    # Site list
    st.markdown('<div class="section-title">All Sites</div>', unsafe_allow_html=True)
    
    region_filter = st.selectbox("Filter:", ['All'] + sorted(sites_df['region'].unique().tolist()), 
                                  label_visibility="collapsed")
    
    filtered = sites_df if region_filter == 'All' else sites_df[sites_df['region'] == region_filter]
    
    for _, site in filtered.iterrows():
        is_selected = site['id'] == st.session_state.selected_site_id
        bg = colors['blue_bg'] if is_selected else 'transparent'
        
        if st.button(
            f"{site['name'].split(' - ')[-1] if ' - ' in site['name'] else site['name']} — **{site['suitability_score']}**",
            key=f"btn_{site['id']}",
            use_container_width=True,
            type="primary" if is_selected else "secondary"
        ):
            st.session_state.selected_site_id = site['id']
            st.rerun()
    
    # Export
    st.markdown("---")
    if st.button("📄 Download Report", use_container_width=True):
        pdf = generate_pdf(selected_site)
        st.download_button(
            "⬇️ Save PDF",
            data=pdf,
            file_name=f"KelpCast_{selected_site['id']}.pdf",
            mime="application/pdf",
            use_container_width=True
        )


# ========== CHAT ASSISTANT SECTION ==========
st.markdown("---")
st.markdown('<div class="section-title">💬 KelpCast Assistant</div>', unsafe_allow_html=True)
st.markdown(f'<p class="helper-text">Ask questions about sites, planting times, temperature data, or get recommendations</p>', unsafe_allow_html=True)

# Example questions
st.markdown(f"""
<div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1rem;">
    <span style="background: {colors['bg_secondary']}; padding: 0.4rem 0.75rem; border-radius: 20px; font-size: 0.8rem; color: {colors['text_secondary']};">Try: "What's the best site?"</span>
    <span style="background: {colors['bg_secondary']}; padding: 0.4rem 0.75rem; border-radius: 20px; font-size: 0.8rem; color: {colors['text_secondary']};">"When should I plant?"</span>
    <span style="background: {colors['bg_secondary']}; padding: 0.4rem 0.75rem; border-radius: 20px; font-size: 0.8rem; color: {colors['text_secondary']};">"Is this site viable long-term?"</span>
</div>
""", unsafe_allow_html=True)

# Chat container with history
chat_col1, chat_col2 = st.columns([3, 1])

with chat_col1:
    # Display chat history
    for msg in st.session_state.chat_history[-8:]:
        with st.chat_message(msg['role'], avatar="🌿" if msg['role'] == 'assistant' else "👤"):
            st.markdown(msg['content'])
    
    # Chat input at bottom
    if prompt := st.chat_input("Type your question here...", key="chat_input"):
        # Add user message
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)
        
        # Generate and display response
        with st.chat_message("assistant", avatar="🌿"):
            response = generate_chat_response(prompt, selected_site, sites_df)
            st.markdown(response)
        
        # Save response
        st.session_state.chat_history.append({"role": "assistant", "content": response})

with chat_col2:
    st.markdown(f"""
    <div style="background: {colors['bg_secondary']}; border-radius: 8px; padding: 1rem; font-size: 0.85rem;">
        <p style="font-weight: 600; margin-bottom: 0.5rem; color: {colors['text']};">Questions I can answer:</p>
        <ul style="color: {colors['text_secondary']}; padding-left: 1.2rem; margin: 0;">
            <li>Best sites for restoration</li>
            <li>Optimal planting times</li>
            <li>Temperature analysis</li>
            <li>Long-term viability</li>
            <li>Site comparisons</li>
            <li>Why a site is good/bad</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()


# Footer
st.markdown(f"""
<div style="text-align: center; color: {colors['text_light']}; padding: 2rem; margin-top: 2rem; border-top: 1px solid {colors['border']};">
    <p><b>KelpCast</b> — Helping restore California's kelp forests</p>
    <p style="font-size: 0.8rem;">Data: NOAA CoastWatch · CUTI · CA Kelp Recovery Project</p>
</div>
""", unsafe_allow_html=True)
