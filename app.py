import requests
import time
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import textwrap

# ==========================================================
# RUSA INTELLIGENCE — ENTERPRISE DATA INTELLIGENCE PLATFORM
# Frontend foundation | Databricks Genie integration pending
# ==========================================================

st.set_page_config(
    page_title="RUSA Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- BRAND COLORS -------------------------

RED = "#EF233C"
NAVY = "#071225"
CARD = "#0E203B"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
BLUE = "#3B82F6"
GREEN = "#22C55E"
YELLOW = "#F59E0B"

# -------------------- LOAD CSS -----------------------------

css_path = Path("styles/theme.css")

if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )

# -------------------- VERIFIED DEMO DATA -------------------

products = pd.DataFrame({
    "Product": [
        "Golden Gate Ginger",
        "Outback Oatmeal",
        "Austin Almond Biscotti",
        "Tokyo Tidbits",
        "Pearly Pies",
        "Orchard Oasis"
    ],
    "Revenue": [11595, 11199, 11148, 10986, 10785, 10758],
    "Transactions": [586, 561, 530, 583, 550, 523],
    "Units Sold": [3865, 3733, 3716, 3662, 3595, 3586]
})

sentiment = pd.DataFrame({
    "Sentiment": ["Negative", "Positive", "Neutral"],
    "Reviews": [122, 52, 30]
})

daily_sales = pd.DataFrame({
    "Date": pd.date_range("2024-05-01", periods=17, freq="D"),
    "Transactions": [
        207, 190, 204, 190, 181, 195, 191, 219, 219,
        181, 206, 202, 229, 218, 192, 203, 106
    ],
    "Revenue": [
        4128, 4074, 4278, 3822, 3945, 4500, 3894, 3921,
        4320, 3729, 3747, 4398, 4044, 4221, 3804, 3714, 1932
    ],
    "Units Sold": [
        1376, 1358, 1426, 1274, 1315, 1500, 1298, 1307,
        1440, 1243, 1249, 1466, 1348, 1407, 1268, 1238, 644
    ],
    "Average Transaction Value": [
        19.9420, 21.4421, 20.9706, 20.1158, 21.7956,
        23.0769, 20.3874, 17.9041, 19.7260, 20.6022,
        18.1893, 21.7723, 17.6594, 19.3624, 19.8125,
        18.2956, 18.2264
    ]
})

# -------------------- SESSION STATE ------------------------

if "active_page" not in st.session_state:
    st.session_state.active_page = "Executive Overview"

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to RUSA Intelligence. I am your central AI "
                "Copilot interface. Ask questions about sales, products, "
                "franchises, customers, suppliers or sentiment. "
                "Databricks Genie integration is not connected yet."
            )
        }
    ]

if "selected_agent" not in st.session_state:
    st.session_state.selected_agent = None

# -------------------- HELPER FUNCTIONS ---------------------

def section_title(title, subtitle=None):
    st.markdown(f"""
        <div style="margin-bottom:18px;">
            <h2 style="margin-bottom:5px;">{title}</h2>
            <p style="color:{MUTED};margin-top:0;">{subtitle or ""}</p>
        </div>
    """, unsafe_allow_html=True)


def info_card(title, value, description="", icon=""):
    st.markdown(f"""
        <div class="rusa-card">
            <div style="font-size:25px;">{icon}</div>
            <h3>{title}</h3>
            <h2 style="margin:5px 0;">{value}</h2>
            <p>{description}</p>
        </div>
    """, unsafe_allow_html=True)


def insight_card(icon, title, description):
    st.markdown(f"""
        <div class="rusa-insight">
            <div class="rusa-insight-title">{icon} {title}</div>
            <div class="rusa-insight-text">{description}</div>
        </div>
    """, unsafe_allow_html=True)


def agent_card(icon, name, description, purpose, agent_key):
    st.markdown(f"""
        <div class="rusa-agent-card">
            <div class="rusa-agent-icon">{icon}</div>
            <h3>{name}</h3>
            <p>{description}</p>
        </div>
    """, unsafe_allow_html=True)

    if st.button(
        "Explore Agent →",
        key=f"agent_{agent_key}",
        use_container_width=True
    ):
        st.session_state.selected_agent = agent_key


def call_genie(question, conversation_key="genie_conversation_id"):
    """Send a question to Databricks Genie and return its live answer."""

    try:
        host = st.secrets["DATABRICKS_HOST"].rstrip("/")
        space_id = st.secrets["GENIE_SPACE_ID"]
        token = st.secrets["DATABRICKS_TOKEN"]

    except Exception as error:
        raise RuntimeError(
            f"Could not load Databricks credentials: {error}"
        )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    conversation_id = st.session_state.get(conversation_key)

    try:
        if conversation_id:
            message_url = (
                f"{host}/api/2.0/genie/spaces/{space_id}/"
                f"conversations/{conversation_id}/messages"
            )

            response = requests.post(
                message_url,
                headers=headers,
                json={"content": question},
                timeout=30
            )

        else:
            start_url = (
                f"{host}/api/2.0/genie/spaces/{space_id}/"
                "start-conversation"
            )

            response = requests.post(
                start_url,
                headers=headers,
                json={"content": question},
                timeout=30
            )

        if response.status_code != 200:
            raise RuntimeError(
                f"Genie API returned HTTP {response.status_code}: "
                f"{response.text[:1000]}"
            )

        data = response.json()

        conversation_id = data["conversation_id"]
        message_id = data["message_id"]

        st.session_state[conversation_key] = conversation_id

        poll_url = (
            f"{host}/api/2.0/genie/spaces/{space_id}/"
            f"conversations/{conversation_id}/messages/{message_id}"
        )

        for attempt in range(60):
            result = requests.get(
                poll_url,
                headers=headers,
                timeout=30
            )

            if result.status_code != 200:
                raise RuntimeError(
                    f"Genie polling failed with HTTP "
                    f"{result.status_code}: {result.text[:1000]}"
                )

            message = result.json()
            status = message.get("status")

            if status == "COMPLETED":
                attachments = message.get("attachments", [])

                answer_attachments = [
                    item for item in attachments
                    if item.get("purpose") == "TEXT_ATTACHMENT_PURPOSE_ANSWER"
                    and item.get("text")
                ]

                if not answer_attachments:
                    answer_attachments = [
                        item for item in attachments if item.get("text")
                    ]

                answer_parts = []

                for attachment in answer_attachments:
                    content = attachment.get("text", {}).get("content", "")

                    if isinstance(content, str) and content.strip():
                        if content not in answer_parts:
                            answer_parts.append(content.strip())

                if answer_parts:
                    return "\n\n".join(answer_parts)

                raise RuntimeError(
                    "Genie completed the question but did not return "
                    "a readable text answer."
                )

            elif status in ("FAILED", "CANCELLED"):
                raise RuntimeError(
                    f"Genie processing {status.lower()}: "
                    f"{message.get('error', 'No error details provided.')}"
                )

            time.sleep(2)

        raise RuntimeError(
            "Genie did not finish processing within 120 seconds. "
            "Please try again."
        )

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "The Databricks request timed out. Please try again."
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Databricks network/API error: {error}"
        )


PLOTLY_CONFIG = {
    "displayModeBar": True,
    "displaylogo": False,
    "scrollZoom": True,
    "toImageButtonOptions": {
        "format": "png",
        "filename": "RUSA_Intelligence_Chart",
        "height": 900,
        "width": 1600,
        "scale": 2
    }
}
def make_chart_layout(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial, sans-serif",
            size=13,
            color=WHITE
        ),
        title=dict(
            font=dict(size=19, color=WHITE),
            x=0.02,
            xanchor="left"
        ),
        legend=dict(
            font=dict(size=12, color=WHITE),
            title_font=dict(size=13, color=WHITE)
        ),
        height=height,
        margin=dict(l=55, r=25, t=55, b=50),
        hoverlabel=dict(
            bgcolor=NAVY,
            font=dict(size=13, color=WHITE),
            bordercolor=RED
        )
    )

    fig.update_xaxes(
        title_font=dict(size=14, color=WHITE),
        tickfont=dict(size=12, color=WHITE),
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        title_font=dict(size=14, color=WHITE),
        tickfont=dict(size=12, color=WHITE),
        gridcolor="rgba(248,250,252,0.12)",
        zeroline=False
    )

    return fig


# ==========================================================
# SIDEBAR NAVIGATION
# ==========================================================

pages = [
    "Executive Overview",
    "AI Copilot",
    "AI Agent Studio",
    "Business Analytics",
    "Root Cause Analysis",
    "Forecasting",
    "AI Insights",
    "Reports Studio",
    "Smart Alerts",
    "Integrations & Data"
]

with st.sidebar:

    st.markdown(f"""
        <div style="padding:12px 0 20px 0;">
            <h2 style="margin-bottom:0;">🧠 RUSA</h2>
            <h3 style="color:{RED};margin-top:3px;">INTELLIGENCE</h3>
            <p style="color:{MUTED};font-size:13px;">
                Enterprise Decision Platform
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("### WORKSPACE")

    selected_page = st.radio(
        "Navigation",
        pages,
        index=pages.index(st.session_state.active_page),
        label_visibility="collapsed"
    )

    st.session_state.active_page = selected_page

    st.divider()

    st.markdown("### PLATFORM STATUS")
    st.caption("Data platform: Databricks")
    st.caption("Genie connection: Pending")
    st.caption("Agent execution: Pending")

    st.divider()

    st.markdown(f"""
        <div style="padding-top:8px;">
            <p style="color:{MUTED};font-size:12px;">
                RUSA Intelligence | Demo 1
            </p>
            <p style="color:{MUTED};font-size:12px;">
                Enterprise Data Intelligence
            </p>
        </div>
    """, unsafe_allow_html=True)


# ==========================================================
# MAIN HEADER
# ==========================================================

header_left, header_right = st.columns([5, 1])

with header_left:
    st.markdown("""
        <div style="display:flex;align-items:center;gap:14px;">
            <span style="font-size:42px;">🧠</span>
            <div>
                <h1 style="margin:0;">RUSA Intelligence</h1>
                <p style="color:#94A3B8;margin:0;">
                    Enterprise Data Intelligence & Decision Support Platform
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)

with header_right:
    st.markdown(f"""
        <div style="text-align:right;padding-top:12px;">
            <span style="color:{GREEN};">● Demo Workspace</span>
            <p style="color:{MUTED};font-size:12px;">
                Databricks Platform
            </p>
        </div>
    """, unsafe_allow_html=True)

st.divider()


# ==========================================================
# 1. EXECUTIVE OVERVIEW
# ==========================================================

if selected_page == "Executive Overview":

    section_title(
        "Executive Intelligence Overview",
        "A unified view of business performance, intelligence and decision support."
    )

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Revenue", "$66,471")
    k2.metric("Transactions", "3,333")
    k3.metric("Units Sold", "22,157")
    k4.metric("Average Transaction Value", "$19.94")

    st.divider()

    left, right = st.columns([1.5, 1])

    with left:
        section_title("Revenue Performance", "Daily sales | May 1–17, 2024")

        fig = px.line(
            daily_sales,
            x="Date",
            y="Revenue",
            markers=True
        )

        fig.update_traces(
            line_color=RED,
            marker_color=RED,
            line_width=3
        )

        fig.update_yaxes(title="Revenue (USD)", tickprefix="$")

        st.plotly_chart(
    make_chart_layout(fig, 350),
    use_container_width=True,
    config=PLOTLY_CONFIG
)

    with right:
        section_title("Customer Sentiment", "204 analyzed customer reviews")

        fig = go.Figure(data=[go.Pie(
            labels=sentiment["Sentiment"],
            values=sentiment["Reviews"],
            hole=0.65,
            marker=dict(colors=[RED, GREEN, BLUE])
        )])

        fig.update_traces(textinfo="percent")

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color=WHITE,
            height=350,
            margin=dict(l=10, r=10, t=20, b=20),
            annotations=[dict(
                text="204<br>Reviews",
                x=0.5,
                y=0.5,
                showarrow=False,
                font_size=19,
                font_color=WHITE
            )]
        )

        st.plotly_chart(
    fig,
    use_container_width=True,
    config=PLOTLY_CONFIG
)

    st.divider()

    summary_col, insight_col = st.columns(2)

    with summary_col:
        section_title("Business Summary")

        info_card(
            "Revenue Performance",
            "$66,471",
            "Total revenue across 3,333 transactions.",
            "💰"
        )

        info_card(
            "Leading Product",
            "Golden Gate Ginger",
            "$11,595 product revenue.",
            "🍪"
        )

    with insight_col:
        section_title("Executive Insights")

        insight_card(
            "📈",
            "Leading Product",
            "Golden Gate Ginger generated $11,595 in revenue."
        )

        insight_card(
            "⚠️",
            "Customer Sentiment",
            "Negative reviews account for 59.80% of the 204 reviews."
        )

        insight_card(
            "💡",
            "Decision Opportunity",
            "Investigate franchises with high negative sentiment."
        )


# ==========================================================
# 2. AI COPILOT
# ==========================================================


elif selected_page == "AI Copilot":

    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("copilot_prompt", "")

    # --------------------------------------------------
    # COPILOT HELPER FUNCTIONS
    # --------------------------------------------------
    
    def set_copilot_prompt(question):
        st.session_state.copilot_prompt = question

    def route_copilot_question(question):

        question_lower = question.lower()

        # 1. Decision Support Agent
        decision_keywords = [
            "recommend", "recommendation", "should we",
            "what should", "prioritize", "priority",
            "decision", "action plan", "next steps",
            "investigate first"
        ]

        # 2. Writing Agent
        writing_keywords = [
            "write", "draft", "prepare a report",
            "generate a report", "executive summary",
            "business report", "document", "memo"
        ]

        # 3. Research Agent
        research_keywords = [
            "research", "business context",
            "background", "overview", "research findings"
        ]

        if any(word in question_lower for word in decision_keywords):

            agent_name = "Decision Support Agent"
            conversation_key = "decision_agent_genie_conversation_id"

            prompt = (
                "Act as an evidence-based enterprise decision support assistant. "
                "Analyze this business decision question: "
                f"{question}\n\n"
                "Use only verified business data. Do not invent metrics, ROI, "
                "profit margins, growth rates, or unsupported facts. "
                "Do not claim causation from correlations or comparisons. "
                "If data is insufficient, state the limitation. "
                "Structure the response using: Decision Question, Verified Evidence, "
                "Business Implications, Potential Actions, Risks and Data Limitations, "
                "and Metrics to Monitor. Present actions as options, not guarantees."
            )

        elif any(word in question_lower for word in writing_keywords):

            agent_name = "Writing Agent"
            conversation_key = "writing_agent_genie_conversation_id"

            prompt = (
                "Prepare a professional enterprise business report based on "
                f"this request: {question}\n\n"
                "Use only verified information available in the connected "
                "business data. Do not invent metrics or unsupported facts. "
                "Structure the report using: Executive Summary, Key Findings, "
                "Business Implications, Recommendations, and Data Limitations."
            )

        elif any(word in question_lower for word in research_keywords):

            agent_name = "Research Agent"
            conversation_key = "research_agent_genie_conversation_id"

            prompt = (
                "Act as a business research assistant. Research the following "
                f"question using available verified business information: {question}\n\n"
                "Present relevant findings, supporting evidence, business context, "
                "and data limitations. Do not invent facts or metrics."
            )

        else:

            agent_name = "Analysis Agent"
            conversation_key = "analysis_agent_genie_conversation_id"
            prompt = question

        response = call_genie(
            prompt,
            conversation_key=conversation_key
        )

        return agent_name, response


    def submit_copilot_question(question):

        question = question.strip()

        if not question:
            return False

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

    
        try:
            with st.spinner(
                "RUSA Copilot is selecting the appropriate AI agent..."
            ):
                agent_name, response = route_copilot_question(question)

            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "source": "agent",
                "agent_name": agent_name
            })

        except Exception as error:
            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "**Agent Execution Error**\n\n"
                    f"{str(error)}\n\n"
                    "Please check the Databricks connection and try again."
                ),
                "source": "error"
            })

        return True


    # --------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------

    section_title(
        "RUSA AI Copilot",
        "Your central intelligence assistant for enterprise data, "
        "business analysis and decision support."
    )

    st.markdown("""
        <div class="rusa-copilot-header">
            <span style="font-size:38px;">🧠</span>
            <div>
                <h2 style="margin:0;">RUSA Central Copilot</h2>
                <p style="color:#94A3B8;margin:5px 0 0 0;">
                    Enterprise Intelligence & Decision Support Engine
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # --------------------------------------------------
    # SYSTEM STATUS
    # --------------------------------------------------

    status_col, genie_col, agent_col = st.columns(3)

    with status_col:
        st.markdown("""
            <div class="rusa-card">
                <p>Copilot Interface</p>
                <h3 style="color:#22C55E;">Available</h3>
                <small>Frontend interface ready</small>
            </div>
        """, unsafe_allow_html=True)

    with genie_col:

        try:
            genie_configured = all([
                st.secrets.get("DATABRICKS_HOST"),
                st.secrets.get("GENIE_SPACE_ID"),
                st.secrets.get("DATABRICKS_TOKEN")
            ])
        except Exception:
            genie_configured = False

        if genie_configured:
            genie_status = "Configured"
            genie_color = "#22C55E"
            genie_description = "Databricks Genie credentials available"
        else:
            genie_status = "Not Configured"
            genie_color = "#EF4444"
            genie_description = "Check Streamlit secrets configuration"

        st.markdown(f"""
            <div class="rusa-card">
                <p>Databricks Genie</p>
                <h3 style="color:{genie_color};">{genie_status}</h3>
                <small>{genie_description}</small>
            </div>
        """, unsafe_allow_html=True)

    with agent_col:
        st.markdown("""
            <div class="rusa-card">
                <p>AI Agent Execution</p>
                <h3 style="color:#F59E0B;">Available</h3>
                <small>Rule-based routing to 4 specialized Genie workflows</small>
            </div>
        """, unsafe_allow_html=True)

    st.divider()

    # --------------------------------------------------
    # MAIN COPILOT LAYOUT
    # --------------------------------------------------

    chat_col, intelligence_col = st.columns(
        [2.15, 1],
        gap="medium"
    )

    with chat_col:

        st.markdown("### 💬 Business Conversation")

        st.caption(
            "Ask questions about sales, products, customers, "
            "franchises, suppliers and customer sentiment. "
            "Powered by Databricks Genie."
        )

        toolbar_col1, toolbar_col2 = st.columns([3, 1])

        with toolbar_col1:
            st.caption(
                f"Conversation messages: {len(st.session_state.messages)}"
            )

        with toolbar_col2:
            if st.button(
                "＋ New Chat",
                key="rusa_new_chat",
                use_container_width=True
            ):
                st.session_state.messages = []
                st.session_state.copilot_prompt = ""

                st.session_state.pop("genie_conversation_id", None)
                st.session_state.pop("analysis_agent_genie_conversation_id", None)
                st.session_state.pop("research_agent_genie_conversation_id", None)
                st.session_state.pop("writing_agent_genie_conversation_id", None)
                st.session_state.pop("decision_agent_genie_conversation_id", None)

                
                st.rerun()

        # Conversation area

        with st.container(border=True):

            if not st.session_state.messages:

                st.markdown("""
                    <div style="
                        text-align:center;
                        padding:18px 12px;
                        background:#0B1930;
                        border-radius:12px;
                    ">
                        <div style="font-size:36px;">🧠</div>
                        <h3 style="color:#F8FAFC;">
                            Welcome to RUSA Intelligence
                        </h3>
                        <p style="color:#94A3B8;">
                            Your central enterprise intelligence assistant.
                            Start a conversation using a business question.
                        </p>
                    </div>
                """, unsafe_allow_html=True)

            else:

                for message in st.session_state.messages:

                    with st.chat_message(message["role"]):

                        if message["role"] == "assistant":

                            st.markdown("**RUSA Copilot**")

                            if "Customer Sentiment Distribution" in message["content"]:

                                st.markdown(
                                    "### Customer Sentiment Distribution"
                                )

                                col1, col2, col3, col4 = st.columns(4)

                                with col1:
                                    st.metric(
                                        label="Total Reviews",
                                        value="204"
                                    )

                                with col2:
                                    st.markdown("""
                                        <div style="
                                            background:#2a1118;
                                            padding:16px;
                                            border-radius:10px;
                                            border-left:4px solid #ef4444;
                                        ">
                                            <div style="color:#fca5a5;font-size:14px;">
                                                Negative
                                            </div>
                                            <div style="
                                                color:#ef4444;
                                                font-size:30px;
                                                font-weight:700;
                                            ">122</div>
                                            <div style="color:#fca5a5;font-size:14px;">
                                                59.80%
                                            </div>
                                        </div>
                                    """, unsafe_allow_html=True)

                                with col3:
                                    st.markdown("""
                                        <div style="
                                            background:#10251e;
                                            padding:16px;
                                            border-radius:10px;
                                            border-left:4px solid #22c55e;
                                        ">
                                            <div style="color:#86efac;font-size:14px;">
                                                Positive
                                            </div>
                                            <div style="
                                                color:#22c55e;
                                                font-size:30px;
                                                font-weight:700;
                                            ">52</div>
                                            <div style="color:#86efac;font-size:14px;">
                                                25.49%
                                            </div>
                                        </div>
                                    """, unsafe_allow_html=True)

                                with col4:
                                    st.metric(
                                        label="Neutral",
                                        value="30",
                                        delta="14.71%",
                                        delta_color="off"
                                    )

                                st.caption(
                                    "Review period: May 20–31, 2024"
                                )

                                st.markdown(
                                    "**Note:** The review period is separate "
                                    "from the sales period. This data does not "
                                    "establish a direct relationship between "
                                    "sentiment and sales."
                                )

                            else:
                                st.markdown(message["content"])

                        else:
                            st.markdown(message["content"])

                        # Correct Genie response status placement

                        if message["role"] == "assistant":

                            
                            source = message.get("source", "demo")

                            if source == "agent":
                                agent_name = message.get(
                                    "agent_name",
                                    "AI Agent"
                                )
                                st.caption(
                                    f"Live response • {agent_name} • Databricks Genie"
                                )

                            elif source == "error":
                                st.caption(
                                    "Agent execution issue • Check Databricks Genie"
                                )

                            else:
                                st.caption(
                                    "Demo insight • Verified sample data"
                                )

        # --------------------------------------------------
        # SUGGESTED QUESTIONS - MOVED UNDER CONVERSATION
        # --------------------------------------------------

        st.markdown("### 💡 Suggested Questions")

        suggested_questions = [
            "Which product generated the highest revenue?",
            "Show daily sales performance.",
            "What is the customer sentiment distribution?",
            "Which franchises have high negative sentiment?",
            "Show the top 10 customers by spending.",
            "Which franchises have the lowest revenue?"
        ]

        suggestion_col1, suggestion_col2 = st.columns(2)

        for i, question in enumerate(suggested_questions):

            target_col = (
                suggestion_col1 if i % 2 == 0
                else suggestion_col2
            )

            with target_col:
                st.button(
                    question,
                    key=f"copilot_suggestion_{i}",
                    use_container_width=True,
                    on_click=set_copilot_prompt,
                    args=(question,)
                )

        # --------------------------------------------------
        # ASK YOUR QUESTION
        # --------------------------------------------------

        st.markdown("### ✍️ Ask Your Question")

        with st.form(
            key="rusa_copilot_question_form",
            clear_on_submit=True
        ):

            prompt = st.text_area(
                "Ask your business question",
                key="copilot_prompt",
                placeholder=(
                    "Example: Which product generated the highest revenue?"
                ),
                height=75,
                label_visibility="collapsed"
            )

            submit_col, info_col = st.columns([1, 2])

            with submit_col:
                submitted = st.form_submit_button(
                    "➤ Send Question",
                    use_container_width=True
                )

            with info_col:
                st.caption(
                    "Connected to Databricks Genie • "
                    "Questions are processed using enterprise demo data."
                )

            if submitted:

                if submit_copilot_question(prompt):
                    st.rerun()
                else:
                    st.warning("Please enter a business question.")

        if st.button(
            "🗑️ Clear Conversation",
            key="clear_copilot_conversation",
            use_container_width=True
        ):
            st.session_state.messages = []
            st.session_state.copilot_prompt = ""

            st.session_state.pop("genie_conversation_id", None)
            st.session_state.pop("analysis_agent_genie_conversation_id", None)
            st.session_state.pop("research_agent_genie_conversation_id", None)
            st.session_state.pop("writing_agent_genie_conversation_id", None)
            st.session_state.pop("decision_agent_genie_conversation_id", None)

            st.rerun()

    # --------------------------------------------------
    # RIGHT SIDE - INTELLIGENCE WORKSPACE
    # --------------------------------------------------

    with intelligence_col:

        st.markdown("### ✨ Intelligence Workspace")

        st.markdown("""
            <div class="rusa-card">
                <h3>📊 Data Intelligence</h3>
                <p>
                    Explore business performance across curated
                    Databricks datasets.
                </p>
                <span class="rusa-status-pending">
                    Databricks data available
                </span>
            </div>

            <div class="rusa-card">
                <h3>🤖 Multi-Agent Intelligence</h3>
                                <p>
                    Routes business questions to specialized agents
                    for research, analysis, writing and decision support.
                </p>
                <span class="rusa-status-pending">
                    Agent routing active
                </span>
            </div>

            <div class="rusa-card">
                <h3>📈 Advanced Analytics</h3>
                <p>
                    Explore business patterns, anomalies,
                    performance comparisons and forecasts.
                </p>
                                <span class="rusa-status-pending">
                    Core features implemented • Development and validation in progress
                </span>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("### 🤖 Specialized AI Agents")

        agents = [
            (
                "🔍",
                "Research Agent",
                "Research business context and supporting information."
            ),
            (
                "📊",
                "Analysis Agent",
                "Analyze business data and identify patterns."
            ),
            (
                "📝",
                "Writing Agent",
                "Prepare business reports and executive summaries."
            ),
            (
                "💡",
                "Decision Support Agent",
                "Organize evidence-based recommendations."
            )
        ]

        for icon, name, description in agents:

            st.markdown(f"""
                <div class="rusa-agent-card"
                     style="margin-bottom:12px;">
                    <div class="rusa-agent-icon">{icon}</div>
                    <h3>{name}</h3>
                    <p>{description}</p>
                    <small style="color:#F59E0B;">
                        Execution integration pending
                    </small>
                </div>
            """, unsafe_allow_html=True)

    # --------------------------------------------------
    # HOW RUSA COPILOT WORKS
    # --------------------------------------------------

    st.divider()

    st.markdown("### ⚙️ How RUSA Copilot Works")

    step1, step2, step3, step4 = st.columns(4)

    with step1:
        info_card(
            "01",
            "Understand",
            "Understand the user's business question.",
            "💬"
        )

    with step2:
        info_card(
            "02",
            "Retrieve",
            "Retrieve relevant information from connected data services.",
            "🔍"
        )

    with step3:
        info_card(
            "03",
            "Analyze",
            "Analyze evidence and coordinate specialized agents.",
            "🤖"
        )

    with step4:
        info_card(
            "04",
            "Respond",
            "Present findings, charts and decision-support insights.",
            "💡"
        )

# ==========================================================
# 3. AI AGENT STUDIO
# ==========================================================

elif selected_page == "AI Agent Studio":

    section_title(
        "AI Agent Studio",
        "Specialized agents coordinated by the central RUSA Copilot."
    )

    st.markdown("""
        <div class="rusa-card">
            <h3>🧠 Central Agent Orchestration</h3>
            <p>
                Central Copilot → Specialized Agents → Combined Results
            </p>
                        <p>
                Four specialized agent workflows are connected to Databricks Genie.
                Research, Analysis, Writing and Decision Support agents use
                dedicated Genie conversations to retrieve and process business information.
            </p>
            <p>
                Each agent handles its assigned task and returns results
                through the RUSA Intelligence interface.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### Specialized Enterprise Agents")

    a1, a2 = st.columns(2)

    with a1:
        agent_card(
            "🔍",
            "Research Agent",
            "Research approved business information and context.",
            "Gather relevant information from approved sources.",
            "research"
        )

    with a2:
        agent_card(
            "📊",
            "Analysis Agent",
            "Analyze business data, metrics and performance patterns.",
            "Analyze verified datasets and identify measurable patterns.",
            "analysis"
        )

    a3, a4 = st.columns(2)

    with a3:
        agent_card(
            "📝",
            "Writing Agent",
            "Prepare reports, summaries and business documents.",
            "Convert verified findings into clear business reports.",
            "writing"
        )

    with a4:
        agent_card(
            "💡",
            "Decision Support Agent",
            "Provide evidence-based business recommendations.",
            "Support business decisions using verified analytical insights.",
            "decision"
        )

    # ---------------- SELECTED AGENT WORKSPACE ----------------

    selected_agent = st.session_state.selected_agent

    agent_details = {
        "research": (
            "Research Agent",
            "Research approved business information and context."
        ),
        "analysis": (
            "Analysis Agent",
            "Analyze verified business datasets using Databricks Genie."
        ),
        "writing": (
            "Writing Agent",
            "Prepare reports and business summaries from verified findings."
        ),
        "decision": (
            "Decision Support Agent",
            "Generate evidence-based business recommendations."
        )
    }

    if selected_agent in agent_details:

        agent_name, agent_description = agent_details[selected_agent]

        st.divider()
        section_title(agent_name, agent_description)

        if selected_agent == "analysis":

            with st.form("analysis_agent_form"):

                analysis_question = st.text_area(
                    "Enter your business analysis question",
                    placeholder="Example: Which product generated the highest revenue?",
                    key="analysis_agent_question"
                )

                run_analysis = st.form_submit_button(
                    "Run Analysis Agent",
                    use_container_width=True
                )

            if run_analysis and analysis_question.strip():

                try:
                    with st.spinner("Analysis Agent is querying Databricks Genie..."):

                        analysis_answer = call_genie(
                            analysis_question.strip(),
                            conversation_key="analysis_agent_genie_conversation_id"
                        )

                    st.markdown(
    """
    <div style="
        background-color: #0E203B;
        border: 1px solid #EF233C;
        border-left: 5px solid #EF233C;
        border-radius: 10px;
        padding: 14px 18px;
        color: #F8FAFC;
        font-weight: 600;
        margin-bottom: 15px;
    ">
        ✓ Analysis completed successfully!
    </div>
    """,
    unsafe_allow_html=True
)
                    st.markdown("### Analysis Results")
                    st.markdown(analysis_answer)

                except Exception as error:
                    st.error(f"Analysis Agent error: {error}")

        
        elif selected_agent == "research":

            with st.form("research_agent_form"):

                research_question = st.text_area(
                    "Enter your business research question",
                    placeholder="Example: What are the key business performance findings across products and franchises?",
                    key="research_agent_question"
                )

                run_research = st.form_submit_button(
                    "Run Research Agent",
                    use_container_width=True
                )

            if run_research and research_question.strip():

                try:
                    with st.spinner("Research Agent is retrieving business information from Databricks Genie..."):

                        research_answer = call_genie(
                            research_question.strip(),
                            conversation_key="research_agent_genie_conversation_id"
                        )

                    st.markdown(
    """
    <div style="
        background-color: #0E203B;
        border: 1px solid #EF233C;
        border-left: 5px solid #EF233C;
        border-radius: 10px;
        padding: 14px 18px;
        color: #F8FAFC;
        font-weight: 600;
        margin-bottom: 15px;
    ">
        ✓ Research completed successfully!
    </div>
    """,
    unsafe_allow_html=True
)
                    st.markdown("### Research Findings")
                    st.markdown(research_answer)

                except Exception as error:
                    st.error(f"Research Agent error: {error}")

        
        elif selected_agent == "writing":

            with st.form("writing_agent_form"):

                writing_request = st.text_area(
                    "Describe the business report you want to create",
                    placeholder="Example: Prepare an executive report summarizing product revenue, franchise performance and key business findings.",
                    key="writing_agent_request"
                )

                run_writing = st.form_submit_button(
                    "Generate Business Report",
                    use_container_width=True
                )

            if run_writing and writing_request.strip():

                try:
                    writing_prompt = (
                        "Prepare a professional enterprise business report "
                        "based on the following request: "
                        f"{writing_request.strip()}\n\n"
                        "Use only verified information available in the connected "
                        "business data. Do not invent metrics or unsupported facts. "
                        "Structure the report using these sections: "
                        "Executive Summary, Key Findings, Business Implications, "
                        "Recommendations, and Data Limitations."
                    )

                    with st.spinner("Writing Agent is preparing your business report..."):

                        writing_answer = call_genie(
                            writing_prompt,
                            conversation_key="writing_agent_genie_conversation_id"
                        )

                    st.markdown(
    """
    <div style="
        background-color: #0E203B;
        border: 1px solid #EF233C;
        border-left: 5px solid #EF233C;
        border-radius: 10px;
        padding: 14px 18px;
        color: #F8FAFC;
        font-weight: 600;
        margin-bottom: 15px;
    ">
        ✓ Business report generated successfully!
    </div>
    """,
    unsafe_allow_html=True
)
                    st.markdown("### Business Report")
                    st.markdown(writing_answer)

                except Exception as error:
                    st.error(f"Writing Agent error: {error}")

        elif selected_agent == "decision":

            with st.form("decision_agent_form"):

                decision_question = st.text_area(
                    "Enter your business decision question",
                    placeholder="Example: Which franchises should management investigate first based on revenue performance and customer sentiment?",
                    key="decision_agent_question"
                )

                run_decision = st.form_submit_button(
                    "Generate Decision Support",
                    use_container_width=True
                )

            if run_decision and decision_question.strip():

                try:
                    decision_prompt = (
                        "Act as an evidence-based enterprise decision support assistant. "
                        "Analyze the following business decision question: "
                        f"{decision_question.strip()}\n\n"
                        "Use only verified information available in the connected "
                        "business datasets. Do not invent metrics, ROI, profit margins, "
                        "growth rates, or unsupported facts. Do not claim causation "
                        "from correlations or comparisons. "
                        "If the available data is insufficient, clearly state the limitation. "
                        "Structure your response using these sections: "
                        "Decision Question, Verified Evidence, Business Implications, "
                        "Potential Actions, Risks and Data Limitations, and Metrics to Monitor. "
                        "Present potential actions as evidence-based options, not guaranteed outcomes."
                    )

                    with st.spinner("Decision Support Agent is evaluating business evidence..."):

                        decision_answer = call_genie(
                            decision_prompt,
                            conversation_key="decision_agent_genie_conversation_id"
                        )

                    st.markdown(
    """
    <div style="
        background-color: #0E203B;
        border: 1px solid #EF233C;
        border-left: 5px solid #EF233C;
        border-radius: 10px;
        padding: 14px 18px;
        color: #F8FAFC;
        font-weight: 600;
        margin-bottom: 15px;
    ">
        ✓ Decision support analysis completed!
    </div>
    """,
    unsafe_allow_html=True
)
                    st.markdown("### Decision Support Results")
                    st.markdown(decision_answer)

                except Exception as error:
                    st.error(f"Decision Support Agent error: {error}")

        else:
            st.info(
                f"{agent_name} workspace selected. "
                "Execution workflow is not available for this agent."
            )



        if st.button("Close Agent Workspace", key="close_agent_workspace"):
            st.session_state.selected_agent = None
            st.rerun()

    st.divider()

    section_title("Agent Workflow Preview")

    workflow = st.columns(4)

    workflow_steps = [
        ("01", "Receive Request"),
        ("02", "Analyze Task"),
        ("03", "Run Specialized Agent"),
        ("04", "Return Combined Result")
    ]

    for col, (number, label) in zip(workflow, workflow_steps):
        with col:
            info_card(number, label, "Planned workflow step", "⚙️")


# ==========================================================
# 4. BUSINESS ANALYTICS
# ==========================================================

elif selected_page == "Business Analytics":

    section_title(
        "Business Intelligence Workspaces",
        "Explore the six business domains in the RUSA Bakehouse dataset."
    )

    tabs = st.tabs([
        "Sales",
        "Products",
        "Franchises",
        "Customers",
        "Suppliers",
        "Sentiment"
    ])

    # -------------------- SALES ----------------------------

    with tabs[0]:

        section_title(
            "Sales Intelligence",
            "Verified sales performance | May 1–17, 2024"
        )

        total_revenue = daily_sales["Revenue"].sum()
        total_transactions = daily_sales["Transactions"].sum()
        total_units = daily_sales["Units Sold"].sum()

        average_transaction_value = (
            total_revenue / total_transactions
            if total_transactions else 0
        )

        highest_day = daily_sales.loc[
            daily_sales["Revenue"].idxmax()
        ]

        lowest_day = daily_sales.loc[
            daily_sales["Revenue"].idxmin()
        ]

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Revenue", f"${total_revenue:,.0f}")
        c2.metric("Transactions", f"{total_transactions:,}")
        c3.metric("Units Sold", f"{total_units:,}")

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Average Transaction Value",
            f"${average_transaction_value:.2f}"
        )

        with c5:
            st.markdown(
                f"""
                <div class="revenue-kpi-card" style="background:#0E203B;border:1px solid #263B59;
                            border-radius:12px;padding:18px 20px;min-height:105px;">
                    <div style="color:#E2E8F0;font-size:14px;">
                        Highest Daily Revenue
                    </div>
                    <div style="color:#F8FAFC;font-size:34px;font-weight:700;margin-top:8px;">
                        ${highest_day['Revenue']:,.0f}
                    </div>
                    <div style="color:#22C55E;font-size:13px;font-weight:700;margin-top:8px;">
                        ↑ {highest_day['Date'].strftime('%b %d, %Y')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c6:
            st.markdown(
                f"""
                <div class="revenue-kpi-card" style="background:#0E203B;border:1px solid #263B59;
                            border-radius:12px;padding:18px 20px;min-height:105px;">
                    <div style="color:#E2E8F0;font-size:14px;">
                        Lowest Daily Revenue
                    </div>
                    <div style="color:#F8FAFC;font-size:34px;font-weight:700;margin-top:8px;">
                        ${lowest_day['Revenue']:,.0f}
                    </div>
                    <div style="color:#EF233C;font-size:13px;font-weight:700;margin-top:8px;">
                        ↓ {lowest_day['Date'].strftime('%b %d, %Y')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()

        section_title(
            "Daily Revenue Trend",
            "Verified daily sales records"
        )

        fig = px.line(
            daily_sales,
            x="Date",
            y="Revenue",
            markers=True,
            hover_data=["Transactions", "Units Sold"]
        )

        fig.update_traces(
            line_color=RED,
            line_width=3,
            marker_size=8
        )

        fig.update_yaxes(
            title="Revenue (USD)",
            tickprefix="$"
        )

        st.plotly_chart(
    make_chart_layout(fig, 380),
    use_container_width=True,
    config=PLOTLY_CONFIG
)

        with st.expander("View daily sales records"):
            st.dataframe(
                daily_sales,
                use_container_width=True,
                hide_index=True
            )

    # -------------------- PRODUCTS -------------------------

    with tabs[1]:

        section_title(
            "Product Intelligence",
            "Product revenue, sales volume and contribution analysis."
        )

        # Calculate product metrics
        product_data = products.copy()

        product_data["Revenue Contribution (%)"] = (
            product_data["Revenue"] /
            product_data["Revenue"].sum() * 100
        )

        product_data = product_data.sort_values(
            "Revenue",
            ascending=False
        ).reset_index(drop=True)

        product_data.insert(
            0,
            "Rank",
            range(1, len(product_data) + 1)
        )

        total_product_revenue = product_data["Revenue"].sum()
        total_product_transactions = product_data["Transactions"].sum()
        total_product_units = product_data["Units Sold"].sum()
        total_products = len(product_data)

        top_product = product_data.iloc[0]
        lowest_product = product_data.iloc[-1]

        # KPI cards
        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "Total Product Revenue",
            f"${total_product_revenue:,.0f}"
        )

        k2.metric(
            "Product Transactions",
            f"{total_product_transactions:,}"
        )

        k3.metric(
            "Units Sold",
            f"{total_product_units:,}"
        )

        k4.metric(
            "Products Analyzed",
            total_products
        )

        st.divider()

        # Product Revenue Comparison
        section_title(
            "Product Revenue Comparison",
            "Revenue generated by each product."
        )

        fig = px.bar(
            product_data.sort_values("Revenue"),
            x="Revenue",
            y="Product",
            orientation="h",
            text="Revenue"
        )

        fig.update_traces(
            marker_color=RED,
            texttemplate="$%{text:,.0f}",
            textposition="outside",
            textfont=dict(color=WHITE, size=13),
            cliponaxis=False
        )

        fig.update_xaxes(
            title="Revenue (USD)",
            tickprefix="$",
            title_font_color=WHITE,
            tickfont_color=WHITE,
            showgrid=True,
            gridcolor="rgba(148,163,184,0.15)"
        )

        fig.update_yaxes(
            title="Product",
            title_font_color=WHITE,
            tickfont_color=WHITE
        )

        st.plotly_chart(
    make_chart_layout(fig, 420),
    use_container_width=True,
    config=PLOTLY_CONFIG
)

        st.divider()

        # Product Revenue Contribution Donut Chart
        section_title(
            "Product Revenue Contribution",
            "Percentage contribution of each product to total revenue."
        )

        fig = px.pie(
            product_data,
            names="Product",
            values="Revenue",
            hole=0.55
        )

        fig.update_traces(
            texttemplate="%{label}<br>%{percent:.2%}",
            textposition="inside",
            textfont=dict(color=WHITE, size=12),
            marker=dict(
                line=dict(color=NAVY, width=2)
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Revenue: $%{value:,.0f}<br>"
                "Contribution: %{percent:.2%}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=WHITE),
            height=420,
            margin=dict(l=20, r=20, t=25, b=20),
            legend=dict(
                font=dict(color=WHITE, size=12),
                title_text="Products",
                title_font=dict(color=WHITE)
            )
        )

        st.plotly_chart(
    fig,
    use_container_width=True,
    config=PLOTLY_CONFIG
)

        st.divider()

        # Product Performance Table
        section_title(
            "Product Performance Details",
            "Ranked performance of all six products."
        )

        display_data = product_data.copy()

        display_data["Revenue"] = display_data["Revenue"].map(
            lambda x: f"${x:,.0f}"
        )

        display_data["Revenue Contribution (%)"] = (
            display_data["Revenue Contribution (%)"].map(
                lambda x: f"{x:.2f}%"
            )
        )

        st.dataframe(
            display_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Product Business Insights
        section_title(
            "Product Business Insights",
            "Key observations from verified product performance."
        )

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:

            insight_card(
                "🏆",
                "Highest Revenue Product",
                f"{top_product['Product']} generated "
                f"${top_product['Revenue']:,.0f}, contributing "
                f"{top_product['Revenue Contribution (%)']:.2f}% "
                "of total revenue."
            )

        with insight_col2:

            insight_card(
                "📊",
                "Lowest Revenue Product",
                f"{lowest_product['Product']} generated "
                f"${lowest_product['Revenue']:,.0f}, contributing "
                f"{lowest_product['Revenue Contribution (%)']:.2f}% "
                "of total revenue."
            )

        insight_card(
            "💡",
            "Balanced Product Portfolio",
            "All six products contribute between 16.18% and 17.44% "
            "of total revenue. No single product dominates the portfolio."
        )


    # -------------------- FRANCHISES -----------------------

    with tabs[2]:

        section_title(
            "Franchise Intelligence",
            "Network-wide franchise performance | RUSA Bakehouse"
        )

        # --------------------------------------------------
        # 1. FRANCHISE KPI METRICS
        # --------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Franchises", "48")
        col2.metric("Network Revenue", "$66,471")
        col3.metric("Average Revenue / Franchise", "$1,384.81")
        col4.metric("Top Franchise Revenue", "$6,642")

        st.divider()

        # --------------------------------------------------
        # 2. TOP FRANCHISE SPOTLIGHT
        # --------------------------------------------------

        st.subheader("Top Franchise Spotlight")

        spotlight_col1, spotlight_col2 = st.columns([1, 2])

        with spotlight_col1:
            st.metric("Leading Franchise", "Baked Bliss Rome")
            st.metric("Revenue Generated", "$6,642")
            st.metric("Transactions", "63")

        with spotlight_col2:
            st.markdown(
                textwrap.dedent("""
                    <div style="
                        background: linear-gradient(135deg, #0E203B, #172D4D);
                        padding: 25px;
                        border-radius: 14px;
                        border: 1px solid #263D5B;
                        border-left: 5px solid #EF233C;
                        min-height: 190px;
                    ">
                        <h3 style="color: #F8FAFC; margin-top: 0;">
                            Franchise Performance Insight
                        </h3>
                        <p style="
                            color: #CBD5E1;
                            font-size: 16px;
                            line-height: 1.7;
                        ">
                            Baked Bliss Rome is the leading identified
                            franchise, generating $6,642 in revenue
                            across 63 transactions.
                        </p>
                        <p style="
                            color: #94A3B8;
                            font-size: 14px;
                            margin-bottom: 0;
                        ">
                            Average transaction value:
                            <strong style="color:#F8FAFC;">$105.43</strong>
                        </p>
                    </div>
                """),
                unsafe_allow_html=True
            )

        st.divider()

        # --------------------------------------------------
        # 3. FRANCHISE BUSINESS INSIGHTS
        # --------------------------------------------------

        st.subheader("Franchise Business Insights")

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:
            st.markdown(
                textwrap.dedent("""
                    <div style="
                        background: #0E203B;
                        border: 1px solid #263D5B;
                        border-left: 4px solid #EF233C;
                        border: 1px solid #263D5B;
                        border-radius: 12px;
                        padding: 20px;
                        min-height: 150px;
                    ">
                        <h4 style="color:#EF233C; margin-top:0;">
                            Revenue Leader
                        </h4>
                        <p style="color:#CBD5E1;">
                            Baked Bliss Rome leads the identified
                            franchise records with $6,642 in revenue.
                        </p>
                    </div>
                """),
                unsafe_allow_html=True
            )

        with insight_col2:
            st.markdown(
                textwrap.dedent("""
                    <div style="
                        background: #0E203B;
                        border: 1px solid #263D5B;
                        border: 1px solid #263D5B;
                        border-left: 4px solid #EF233C;
                        border-radius: 12px;
                        padding: 20px;
                        min-height: 150px;
                    ">
                        <h4 style="color:#3B82F6; margin-top:0;">
                            Network Coverage
                        </h4>
                        <p style="color:#CBD5E1;">
                            The validated franchise performance dataset
                            contains 48 franchise-level records for
                            network-wide analysis.
                        </p>
                    </div>
                """),
                unsafe_allow_html=True
            )

        st.divider()

        # --------------------------------------------------
        # 4. FRANCHISE DATASET STATUS
        # --------------------------------------------------

        st.subheader("Franchise Performance Analysis")

        st.markdown(
            textwrap.dedent("""
                <div style="
                    background: #0E203B;
                    border: 1px solid #263D5B;
                    border-left: 4px solid #EF233C;
                    border-radius: 12px;
                    padding: 22px;
                    line-height: 1.7;
                ">
                    <h4 style="color: #F8FAFC; margin-top: 0;">
                        Franchise Dataset Status
                    </h4>
                    <p style="color:#CBD5E1;">
                        The validated
                        <strong>gold_franchise_performance</strong>
                        dataset contains 48 franchise-level records.
                    </p>
                    <p style="color:#CBD5E1;">
                        Complete franchise rankings, country comparisons,
                        performance charts, and detailed records will
                        be displayed after connecting the dataset.
                    </p>
                </div>
            """),
            unsafe_allow_html=True
        )

        st.caption(
            "Source: workspace.demo1_data_ai.gold_franchise_performance"
        )

    # -------------------- CUSTOMERS ------------------------

    with tabs[3]:

        section_title(
            "Customer Intelligence",
            "Customer spending, purchasing activity and customer performance."
        )

        # Verified customer-level statistics
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Customer Records", "300")
        col2.metric("Average Customer Spending", "$221.57")
        col3.metric("Highest Customer Spending", "$672")
        col4.metric("Top 10 Customer Spending", "$4,812")

        st.divider()

        # Top Customer Spotlight
        st.subheader("Top Customer Spotlight")

        customer_col1, customer_col2 = st.columns([1, 2])

        with customer_col1:
            st.metric("Customer ID", "2000112")
            st.metric("Total Spending", "$672")
            st.metric("Transactions", "20")
            st.metric("Units Purchased", "224")

        with customer_col2:
            st.markdown(
                textwrap.dedent("""
                    <div style="
                        background: linear-gradient(135deg, #0E203B, #172D4D);
                        padding: 25px;
                        border-radius: 14px;
                        border: 1px solid #263D5B;
                        border-left: 5px solid #EF233C;
                        min-height: 190px;
                    ">
                        <h3 style="color:#F8FAFC;margin-top:0;">
                            Customer Spending Insight
                        </h3>
                        <p style="
                            color:#CBD5E1;
                            font-size:16px;
                            line-height:1.7;
                        ">
                            Customer 2000112 is the highest-spending
                            identified customer, with $672 in spending
                            across 20 transactions and 224 purchased units.
                        </p>
                        <p style="color:#94A3B8;">
                            Average spending per transaction:
                            <strong style="color:#F8FAFC;">$33.60</strong>
                        </p>
                    </div>
                """),
                unsafe_allow_html=True
            )

        st.divider()

        # Customer Business Insights
        st.subheader("Customer Business Insights")

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:
            insight_card(
                "🏆",
                "Highest-Spending Customer",
                "Customer 2000112 generated $672 in total spending."
            )

        with insight_col2:
            insight_card(
                "📊",
                "Top 10 Customer Contribution",
                "The top 10 customers generated $4,812, "
                "representing approximately 7.24% of total revenue."
            )

        st.divider()

        st.subheader("Customer Dataset Information")

        st.markdown(
            textwrap.dedent("""
                <div style="
                    background:#0E203B;
                    border:1px solid #263D5B;
                    border-left:4px solid #EF233C;
                    border-radius:12px;
                    padding:22px;
                    line-height:1.7;
                ">
                    <h4 style="color:#F8FAFC;margin-top:0;">
                        Customer Performance Dataset
                    </h4>
                    <p style="color:#CBD5E1;">
                        The validated gold_customer_performance dataset
                        contains 300 individual customer records.
                    </p>
                    <p style="color:#CBD5E1;">
                        Available columns include customer_id,
                        total_transactions, total_quantity_purchased,
                        total_spending and average_transaction_value.
                    </p>
                    <p style="color:#94A3B8;">
                        Detailed customer rankings and spending
                        distribution charts require the actual
                        customer-level records to be loaded.
                    </p>
                </div>
            """),
            unsafe_allow_html=True
        )

        st.caption(
            "Source: workspace.demo1_data_ai.gold_customer_performance"
        )


    # -------------------- SUPPLIERS ------------------------

    with tabs[4]:

        section_title(
            "Supplier Intelligence",
            "Supplier network coverage, approval status and ingredient assignments."
        )

        # --------------------------------------------------
        # 1. SUPPLIER KPI METRICS
        # --------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Approved Suppliers", "27")
        col2.metric("Supplier Assignments", "27")
        col3.metric("Documented Ingredients", "27")
        col4.metric("Continents Represented", "6")

        st.divider()

        # --------------------------------------------------
        # 2. SUPPLIER NETWORK SPOTLIGHT
        # --------------------------------------------------

        st.subheader("Supplier Network Overview")

        spotlight_col1, spotlight_col2 = st.columns([1, 2])

        with spotlight_col1:

            st.metric("Supplier Network", "27 Suppliers")
            st.metric("Approval Status", "27 Approved")
            st.metric("Geographic Coverage", "6 Continents")

        with spotlight_col2:

            st.markdown(
                textwrap.dedent("""
                    <div style="
                        background:linear-gradient(135deg,#0E203B,#172D4D);
                        padding:25px;
                        border-radius:14px;
                        border:1px solid #263D5B;
                        border-left:5px solid #EF233C;
                        min-height:190px;
                    ">
                        <h3 style="color:#F8FAFC;margin-top:0;">
                            Supplier Network Insight
                        </h3>
                        <p style="
                            color:#CBD5E1;
                            font-size:16px;
                            line-height:1.7;
                        ">
                            The RUSA Bakehouse supplier dataset documents
                            27 approved suppliers across six continents,
                            providing a geographically distributed
                            supplier network.
                        </p>
                        <p style="color:#94A3B8;">
                            Supplier assignments and ingredient records
                            are documented for all 27 suppliers.
                        </p>
                    </div>
                """),
                unsafe_allow_html=True
            )

        st.divider()

        # --------------------------------------------------
        # 3. SUPPLIER BUSINESS INSIGHTS
        # --------------------------------------------------

        st.subheader("Supplier Business Insights")

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:

            insight_card(
                "✅",
                "Supplier Approval",
                "All 27 documented suppliers have approved status."
            )

        with insight_col2:

            insight_card(
                "🌍",
                "Global Network Coverage",
                "The documented supplier network spans six continents."
            )

        insight_card(
            "📦",
            "Ingredient Documentation",
            "27 ingredient records and 27 supplier assignments "
            "are documented in the dataset."
        )

        st.divider()

        # --------------------------------------------------
        # 4. SUPPLIER DATASET STATUS
        # --------------------------------------------------

        st.subheader("Supplier Dataset Information")

        st.markdown(
            textwrap.dedent("""
                <div style="
                    background:#0E203B;
                    border:1px solid #263D5B;
                    border-left:4px solid #EF233C;
                    border-radius:12px;
                    padding:22px;
                    line-height:1.7;
                ">
                    <h4 style="color:#F8FAFC;margin-top:0;">
                        Supplier Performance Dataset
                    </h4>
                    <p style="color:#CBD5E1;">
                        The validated supplier performance dataset
                        contains 27 supplier-level records.
                    </p>
                    <p style="color:#CBD5E1;">
                        Supplier approval, ingredient assignments
                        and geographic coverage are included in
                        the current business analysis.
                    </p>
                    <p style="color:#94A3B8;">
                        Detailed supplier rankings and geographic
                        comparison charts can be added after loading
                        the actual supplier-level records.
                    </p>
                </div>
            """),
            unsafe_allow_html=True
        )

        st.caption(
            "Source: workspace.demo1_data_ai.gold_supplier_performance"
        )

    # -------------------- SENTIMENT ------------------------

    with tabs[5]:

        section_title(
            "Sentiment Intelligence",
            "Customer feedback analysis and franchise sentiment monitoring."
        )

        # --------------------------------------------------
        # 1. SENTIMENT METRICS
        # --------------------------------------------------

        total_reviews = sentiment["Reviews"].sum()

        negative_reviews = int(
            sentiment.loc[
                sentiment["Sentiment"] == "Negative", "Reviews"
            ].iloc[0]
        )

        positive_reviews = int(
            sentiment.loc[
                sentiment["Sentiment"] == "Positive", "Reviews"
            ].iloc[0]
        )

        neutral_reviews = int(
            sentiment.loc[
                sentiment["Sentiment"] == "Neutral", "Reviews"
            ].iloc[0]
        )

        negative_pct = negative_reviews / total_reviews * 100
        positive_pct = positive_reviews / total_reviews * 100
        neutral_pct = neutral_reviews / total_reviews * 100

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Reviews",
            f"{total_reviews:,}"
        )

        
        c2.metric(
    "Negative Reviews",
    f"{negative_reviews:,}",
    f"-{negative_pct:.2f}%",
    delta_color="normal"
)

        c3.metric(
            "Positive Reviews",
            f"{positive_reviews:,}",
            f"{positive_pct:.2f}%",
            delta_color="normal"
        )

        c4.metric(
            "Neutral Reviews",
            f"{neutral_reviews:,}",
            f"{neutral_pct:.2f}%",
            delta_color="off"
        )

        st.divider()

        # --------------------------------------------------
        # 2. SENTIMENT DISTRIBUTION
        # --------------------------------------------------

        st.subheader("Customer Sentiment Distribution")

        chart_col1, chart_col2 = st.columns([1.3, 1])

        with chart_col1:

            fig = go.Figure(data=[go.Pie(
                labels=sentiment["Sentiment"],
                values=sentiment["Reviews"],
                hole=0.62,
                marker=dict(
                    colors=[RED, GREEN, BLUE],
                    line=dict(color=NAVY, width=3)
                ),
                textinfo="label+percent",
                textfont=dict(color=WHITE, size=13),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Reviews: %{value}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                )
            )])

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color=WHITE,
                height=380,
                margin=dict(l=20, r=20, t=25, b=20),
                annotations=[dict(
                    text=f"{total_reviews}<br>Reviews",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=20, color=WHITE)
                )],
                legend=dict(
                    font=dict(color=WHITE, size=12)
                )
            )

            st.plotly_chart(
    fig,
    use_container_width=True,
    config=PLOTLY_CONFIG
)

        with chart_col2:

            st.markdown("### Sentiment Summary")

            st.markdown(
                textwrap.dedent(f"""
                    <div style="
                        background:#0E203B;
                        border:1px solid #263D5B;
                        border-left:5px solid #EF233C;
                        border-radius:12px;
                        padding:18px;
                        margin-bottom:12px;
                    ">
                        <h4 style="color:#EF233C;margin-top:0;">
                            Negative Feedback
                        </h4>
                        <h2 style="color:#F8FAFC;">{negative_pct:.2f}%</h2>
                        <p style="color:#CBD5E1;">
                            {negative_reviews} reviews were classified as negative.
                        </p>
                    </div>

                    <div style="
                        background:#0E203B;
                        border:1px solid #263D5B;
                        border-left:5px solid #22C55E;
                        border-radius:12px;
                        padding:18px;
                        margin-bottom:12px;
                    ">
                        <h4 style="color:#22C55E;margin-top:0;">
                            Positive Feedback
                        </h4>
                        <h2 style="color:#F8FAFC;">{positive_pct:.2f}%</h2>
                        <p style="color:#CBD5E1;">
                            {positive_reviews} reviews were classified as positive.
                        </p>
                    </div>

                    <div style="
                        background:#0E203B;
                        border:1px solid #263D5B;
                        border-left:5px solid #3B82F6;
                        border-radius:12px;
                        padding:18px;
                    ">
                        <h4 style="color:#3B82F6;margin-top:0;">
                            Neutral Feedback
                        </h4>
                        <h2 style="color:#F8FAFC;">{neutral_pct:.2f}%</h2>
                        <p style="color:#CBD5E1;">
                            {neutral_reviews} reviews were classified as neutral.
                        </p>
                    </div>
                """),
                unsafe_allow_html=True
            )

        st.divider()

        # --------------------------------------------------
        # 3. SENTIMENT BREAKDOWN TABLE
        # --------------------------------------------------

        st.subheader("Sentiment Performance Details")

        sentiment_display = sentiment.copy()

        sentiment_display["Percentage"] = (
            sentiment_display["Reviews"] / total_reviews * 100
        ).map(lambda x: f"{x:.2f}%")

        st.dataframe(
            sentiment_display,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # --------------------------------------------------
        # 4. FRANCHISE SENTIMENT INSIGHTS
        # --------------------------------------------------

        st.subheader("Franchise Sentiment Insights")

        insight_col1, insight_col2 = st.columns(2)

        with insight_col1:

            insight_card(
                "⚠️",
                "High Negative Sentiment",
                "Crumbly Nook, Osaka Ovens and Sendai Savories "
                "each recorded a 100% negative sentiment rate "
                "in the analyzed review data."
            )

        with insight_col2:

            insight_card(
                "💡",
                "Management Opportunity",
                "Investigate recurring customer complaints at "
                "high-negative-sentiment franchises to identify "
                "areas for service improvement."
            )

        st.divider()

        # --------------------------------------------------
        # 5. DATASET INFORMATION
        # --------------------------------------------------

        st.subheader("Sentiment Dataset Information")

        st.markdown(
            textwrap.dedent("""
                <div style="
                    background:#0E203B;
                    border:1px solid #263D5B;
                    border-left:4px solid #EF233C;
                    border-radius:12px;
                    padding:22px;
                    line-height:1.7;
                ">
                    <h4 style="color:#F8FAFC;margin-top:0;">
                        Customer Review Analysis
                    </h4>
                    <p style="color:#CBD5E1;">
                        The analyzed dataset contains 204 customer reviews
                        from May 20–31, 2024.
                    </p>
                    <p style="color:#CBD5E1;">
                        Reviews are categorized into negative, positive
                        and neutral sentiment groups.
                    </p>
                    <p style="color:#94A3B8;">
                        Sentiment classification uses basic Python
                        word-list classification.
                    </p>
                </div>
            """),
            unsafe_allow_html=True
        )

        st.caption(
            "Source: workspace.demo1_data_ai.gold_franchise_sentiment "
            "and silver_customer_reviews_scored"
        )

# ==========================================================
# 5. ROOT CAUSE ANALYSIS
# ==========================================================

elif selected_page == "Root Cause Analysis":

    
    section_title(
        "Root Cause Analysis",
        "Investigate business performance changes using measurable evidence."
    )

    st.markdown("### Investigation Controls")

    col1, col2 = st.columns(2)

    with col1:
        selected_kpi = st.selectbox(
            "Select Business KPI",
            [
                "Revenue",
                "Transactions",
                "Units Sold",
                "Average Transaction Value"
            ],
            key="rca_selected_kpi"
        )

    with col2:
        analysis_type = st.selectbox(
            "Investigation Type",
            [
                "Daily Performance",
                "Highest vs Lowest Day"
            ],
            key="rca_analysis_type"
        )

    st.markdown("---")
    st.markdown("### Performance Investigation")

    metric_total = daily_sales[selected_kpi].sum()
    metric_average = daily_sales[selected_kpi].mean()
    highest_index = daily_sales[selected_kpi].idxmax()
    lowest_index = daily_sales[selected_kpi].idxmin()

    highest_day = daily_sales.loc[highest_index]
    lowest_day = daily_sales.loc[lowest_index]

    c1, c2, c3 = st.columns(3)

    with c1:
        info_card(
            "Total " + selected_kpi,
            f"{metric_total:,.2f}",
            "Combined value across 17 sales days",
            "📊"
        )

    with c2:
        info_card(
            "Highest Performance",
            f"{highest_day[selected_kpi]:,.2f}",
            highest_day["Date"].strftime("%b %d, %Y"),
            "📈"
        )

    with c3:
        info_card(
            "Lowest Performance",
            f"{lowest_day[selected_kpi]:,.2f}",
            lowest_day["Date"].strftime("%b %d, %Y"),
            "📉"
        )

    st.markdown("---")
    st.markdown(
    '<h3 style="color:#F8FAFC; font-size:25px; font-weight:700;">Performance Trend</h3>',
    unsafe_allow_html=True
)

    
    fig = px.line(
        daily_sales,
        x="Date",
        y=selected_kpi,
        markers=True,
        title=f"{selected_kpi} Trend Across the Sales Period",
        template="plotly_dark",
        labels={
            "Date": "Sales Date",
            selected_kpi: selected_kpi
        }
    )

    fig.update_traces(
        line=dict(color=RED, width=3),
        marker=dict(size=9, color=RED),
        hovertemplate=(
            "<b>Sales Date:</b> %{x|%b %d, %Y}<br>"
            f"<b>{selected_kpi}:</b> %{{y:,.2f}}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=13, color=WHITE),
        title=dict(font=dict(size=20, color=WHITE)),
        xaxis_title="Sales Date",
        yaxis_title=selected_kpi,
        margin=dict(l=60, r=25, t=65, b=55),
        hoverlabel=dict(
            bgcolor=NAVY,
            bordercolor=RED,
            font=dict(color=WHITE, size=13)
        )
    )

    fig.update_xaxes(
        title_font=dict(size=15, color="#F8FAFC"),
        tickfont=dict(size=13, color="#F8FAFC"),
        showgrid=False
    )

    fig.update_yaxes(
        title_font=dict(size=15, color="#F8FAFC"),
        tickfont=dict(size=13, color="#F8FAFC"),
        tickformat=",.0f",
        gridcolor="rgba(248,250,252,0.18)"
    )

    st.plotly_chart(
    fig,
    use_container_width=True,
    config=PLOTLY_CONFIG
)

    st.markdown("---")
    st.markdown("### Root Cause Evidence")

    if analysis_type == "Highest vs Lowest Day":

        difference = (
            highest_day[selected_kpi] -
            lowest_day[selected_kpi]
        )

        percentage_change = (
            difference / highest_day[selected_kpi] * 100
            if highest_day[selected_kpi] != 0 else 0
        )

        st.write(
            f"Highest day: {highest_day['Date'].strftime('%b %d, %Y')}"
        )

        st.write(
            f"Lowest day: {lowest_day['Date'].strftime('%b %d, %Y')}"
        )

        st.metric(
            "Performance Difference",
            f"{difference:,.2f}",
            f"{percentage_change:.2f}% of highest-day value"
        )

       
        st.markdown("""
    <div style="
        background: #10213A;
        border-left: 4px solid #E63946;
        border: 1px solid #263F60;
        border-left: 4px solid #E63946;
        border-radius: 10px;
        padding: 18px 22px;
        color: #E6EDF7;
        font-size: 15px;
        line-height: 1.6;
    ">
        <strong style="color: #FF6B73;">
            Investigation Note
        </strong>
        <br>
        This comparison identifies a performance gap.
        It does not establish the underlying business cause.
    </div>
""", unsafe_allow_html=True)


    else:
        st.dataframe(
            daily_sales[
                ["Date", "Revenue", "Transactions",
                 "Units Sold", "Average Transaction Value"]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Source: RUSA Bakehouse demo daily sales dataset | "
        "May 01–17, 2024."
    )

# ==========================================================
# 6. FORECASTING
# ==========================================================


elif selected_page == "Forecasting":

    section_title(
        "Business Forecasting",
        "Explore future business scenarios using historical RUSA Bakehouse performance."
    )

    st.markdown(
        """
        <div class="rusa-forecast-notice">
            These are scenario-based projections using 17 days of historical data.
            They are planning estimates, not validated predictive forecasts.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Forecast Configuration")

    c1, c2, c3 = st.columns(3)

    with c1:
        selected_kpi = st.selectbox(
            "Select Business KPI",
            [
                "Revenue",
                "Transactions",
                "Units Sold",
                "Average Transaction Value"
            ],
            key="forecast_kpi"
        )

    with c2:
        forecast_days = st.selectbox(
            "Forecast Period",
            [7, 14, 30],
            index=0,
            format_func=lambda x: f"{x} Days",
            key="forecast_days"
        )

    with c3:
        growth_rate = st.slider(
            "Expected Growth (%)",
            min_value=-20,
            max_value=30,
            value=5,
            step=1,
            key="forecast_growth"
        )

    # Historical baseline
    historical_average = daily_sales[selected_kpi].mean()
    historical_total = daily_sales[selected_kpi].sum()

    # Scenario assumptions
    conservative_growth = growth_rate - 5
    optimistic_growth = growth_rate + 5

    baseline_daily = historical_average * (1 + growth_rate / 100)
    conservative_daily = historical_average * (1 + conservative_growth / 100)
    optimistic_daily = historical_average * (1 + optimistic_growth / 100)

    baseline_total = baseline_daily * forecast_days
    conservative_total = conservative_daily * forecast_days
    optimistic_total = optimistic_daily * forecast_days

    st.markdown("---")
    st.markdown("### Projection Overview")

    c1, c2, c3 = st.columns(3)

    with c1:
        info_card(
            "Historical Daily Average",
            f"{historical_average:,.2f}",
            "Average per day across 17 historical days",
            "📊"
        )

    with c2:
        info_card(
            "Baseline Projection",
            f"{baseline_total:,.2f}",
            f"{forecast_days}-day projection at {growth_rate}% growth",
            "📈"
        )

    with c3:
        info_card(
            "Projected Growth",
            f"{growth_rate:+d}%",
            "User-defined growth assumption",
            "🎯"
        )

    st.markdown("---")
    st.markdown("### Scenario Comparison")

    scenario_df = pd.DataFrame({
        "Scenario": [
            "Conservative",
            "Baseline",
            "Optimistic"
        ],
        "Daily Projection": [
            conservative_daily,
            baseline_daily,
            optimistic_daily
        ],
        "Total Projection": [
            conservative_total,
            baseline_total,
            optimistic_total
        ]
    })

    st.dataframe(
        scenario_df.style.format({
            "Daily Projection": "{:,.2f}",
            "Total Projection": "{:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

   
    fig_scenario = px.bar(
        scenario_df,
        x="Scenario",
        y="Total Projection",
        color="Scenario",
        text="Total Projection",
        title=f"{selected_kpi} — Total Projection by Scenario",
        template="plotly_dark",
        color_discrete_sequence=[RED, "#64748B", "#A3A3A3"]
    )

    fig_scenario.update_traces(
        texttemplate="%{text:,.2f}",
        textposition="outside",
        textfont=dict(size=14, color=WHITE)
    )

    fig_scenario.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial, sans-serif",
            size=14,
            color=WHITE
        ),
        title=dict(
            font=dict(size=22, color=WHITE),
            x=0.02,
            xanchor="left"
        ),
        xaxis_title="Forecast Scenario",
        yaxis_title="Total Projection",
        showlegend=False,
        height=430,
        margin=dict(l=65, r=30, t=80, b=65),
        hoverlabel=dict(
            bgcolor=NAVY,
            bordercolor=RED,
            font=dict(size=14, color=WHITE)
        )
    )

    fig_scenario.update_xaxes(
        title_font=dict(size=16, color=WHITE),
        tickfont=dict(size=14, color=WHITE),
        showgrid=False
    )

    fig_scenario.update_yaxes(
        title_font=dict(size=16, color=WHITE),
        tickfont=dict(size=13, color=WHITE),
        gridcolor="rgba(248,250,252,0.18)"
    )

    st.plotly_chart(
    fig_scenario,
    use_container_width=True,
    config=PLOTLY_CONFIG
)
    st.markdown("---")
    st.markdown(
    '<h3 style="color:#F8FAFC; font-size:25px; font-weight:700;">Historical Performance</h3>',
    unsafe_allow_html=True
)

    historical_fig = px.line(
        daily_sales,
        x="Date",
        y=selected_kpi,
        markers=True,
        title=f"Historical {selected_kpi} — May 2024",
        template="plotly_dark"
    )

    historical_fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=55, b=10)
    )

    historical_fig.update_xaxes(
        title_text="Sales Date",
        title_font=dict(size=15, color="#F8FAFC"),
        tickfont=dict(size=13, color="#F8FAFC"),
        showgrid=False
    )

    historical_fig.update_yaxes(
        title_text=selected_kpi,
        title_font=dict(size=15, color="#F8FAFC"),
        tickfont=dict(size=13, color="#F8FAFC"),
        tickformat=",.0f",
        gridcolor="rgba(248,250,252,0.18)"
    )

    historical_fig.update_layout(
        font=dict(size=13, color="#F8FAFC"),
        title=dict(font=dict(size=20, color="#F8FAFC")),
        hoverlabel=dict(
            bgcolor=NAVY,
            bordercolor=RED,
            font=dict(size=13, color="#F8FAFC")
        )
    )

    st.plotly_chart(
    historical_fig,
    use_container_width=True,
    config=PLOTLY_CONFIG
)

    st.markdown("---")
    st.markdown("### Forecast Assumptions")

    insight_card(
        "🧮",
        "Calculation Method",
        "Historical daily average multiplied by the selected growth assumption and forecast period."
    )

    insight_card(
        "⚠️",
        "Data Limitation",
        "Only 17 historical sales days are available. Seasonal patterns, holidays and long-term trends are not modelled."
    )

    st.caption(
        "All values are illustrative scenario estimates based on the selected assumptions. "
        "Actual business performance may differ."
    )


# ==========================================================
# 7. AI INSIGHTS
# ==========================================================

elif selected_page == "AI Insights":

    section_title(
        "AI Business Insights",
        "Verified observations from the current RUSA Bakehouse demo data."
    )

    insight_card(
        "📈",
        "Top Product",
        "Golden Gate Ginger generated $11,595 in revenue."
    )

    insight_card(
        "📊",
        "Balanced Product Portfolio",
        "The six products have relatively balanced revenue contributions."
    )

    insight_card(
        "⚠️",
        "Negative Customer Feedback",
        "122 of 204 reviews were classified as negative (59.80%)."
    )

    insight_card(
        "💡",
        "Investigation Opportunity",
        "Review franchises with high negative sentiment to understand "
        "the feedback patterns."
    )

    st.caption(
        "These are data observations. Automated AI insight generation "
        "will be connected in a later integration stage."
    )


# ==========================================================
# 8. REPORTS STUDIO
# ==========================================================

elif selected_page == "Reports Studio":

    section_title(
        "Reports Studio",
        "Prepare and export business performance summaries."
    )

    report_type = st.selectbox(
        "Choose a report",
        [
            "Product Revenue Report",
            "Customer Sentiment Report",
            "Daily Sales Report"
        ]
    )

    if report_type == "Product Revenue Report":
        report_df = products.copy()

    elif report_type == "Customer Sentiment Report":
        report_df = sentiment.copy()

    else:
        report_df = daily_sales.copy()

    st.markdown("### Report Preview")

    st.dataframe(
        report_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = report_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Report (CSV)",
        data=csv_data,
        file_name="rusa_intelligence_report.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.caption(
        "CSV export is available. Automated AI report writing and PDF "
        "generation are planned for a later stage."
    )


# ==========================================================
# 9. SMART ALERTS
# ==========================================================

elif selected_page == "Smart Alerts":

    section_title(
        "Smart Alerts",
        "Business conditions that may require management attention."
    )

    insight_card(
        "⚠️",
        "Negative Sentiment",
        "Negative reviews account for 59.80% of the reviewed feedback."
    )

    insight_card(
        "📉",
        "Daily Revenue Observation",
        "May 17 recorded $1,932 in revenue, the lowest daily revenue "
        "in the supplied 17-day dataset."
    )

    insight_card(
        "💡",
        "Investigation Reminder",
        "Review franchise feedback patterns before making operational decisions."
    )

    st.caption(
        "These are static observations from the demo data. "
        "Automated monitoring, thresholds and notifications are not active yet."
    )


# ==========================================================
# 10. INTEGRATIONS & DATA
# ==========================================================

elif selected_page == "Integrations & Data":

    section_title(
        "Integrations & Data",
        "Manage the enterprise data and AI service connections."
    )

    st.markdown("### Data Platform")

    c1, c2 = st.columns(2)

    with c1:
        info_card(
            "Databricks",
            "Configured",
            "RUSA Bakehouse data pipeline and Genie workspace are prepared.",
            "🔷"
        )

        with c2:
         info_card(
            "Databricks Genie",
            "Connected",
            "Live API integration verified. RUSA AI Copilot successfully received responses from Databricks Genie.",
            "🧠"
        )

    st.markdown("### Data Coverage")

    data_inventory = pd.DataFrame({
        "Data Domain": [
            "Sales Transactions",
            "Customers",
            "Franchises",
            "Suppliers",
            "Customer Reviews",
            "Product Performance",
            "Franchise Performance",
            "Customer Performance",
            "Supplier Performance",
            "Franchise Sentiment"
        ],
        "Records": [
            3333, 300, 48, 27, 204, 6, 48, 300, 27, 48
        ],
        "Layer": [
            "Source", "Source", "Source", "Source", "Silver",
            "Gold", "Gold", "Gold", "Gold", "Gold"
        ]
    })

    st.dataframe(
        data_inventory,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Integration Readiness")

    st.write("**Databricks data pipeline:** Prepared")
    st.write("**Genie agent configuration:** Prepared")
    st.write("**Frontend Genie API:** Pending")
    st.write("**Authentication and secrets:** Pending")
    st.write("**Specialized agent orchestration:** Pending")


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown(f"""
    <div style="text-align:center;padding:15px;">
        <p style="color:{MUTED};font-size:12px;">
            © RUSA Analytics | RUSA Intelligence Demo 1
        </p>
        <p style="color:{MUTED};font-size:11px;">
            Enterprise Data Intelligence & Decision Support Platform
        </p>
    </div>
""", unsafe_allow_html=True)