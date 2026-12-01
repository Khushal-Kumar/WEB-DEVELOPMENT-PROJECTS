import streamlit as st
import google.generativeai as genai
import streamlit.components.v1 as components

st.set_page_config(
    page_title="AI Code Reviewer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 1. SESSION STATES FOR APP CONTROL
if "is_loading" not in st.session_state:
    st.session_state.is_loading = False

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

def start_loading():
    st.session_state.is_loading = True

custom_css = """
<style>
    /* 1. DEPLOY BUTTON & TOP MENU HIDE */
    .stDeployButton, #MainMenu, footer, header {
        visibility: hidden !important;
        display: none !important;
    }

    /* 2. MAIN APP BACKGROUND & TYPOGRAPHY */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Force Text Colors to stay readable */
    p, span, label, h1, h2, h3, h4, h5, h6, li {
        color: #f8fafc !important;
    }
    
    /* Custom Header Styling */
    .main-header {
        background: linear-gradient(90deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        letter-spacing: -1px;
        margin-bottom: 0px;
    }
    
    .sub-header {
        color: #94a3b8 !important;
        font-size: 1.1rem;
        margin-bottom: 25px;
    }

    /* 3. TEXT AREA STYLING */
    div[data-baseweb="textarea"] > div {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    textarea {
        color: #f8fafc !important;
        background-color: #1e293b !important;
        font-family: 'Fira Code', 'Courier New', monospace !important;
    }
    
    div[data-baseweb="textarea"] > div:focus-within {
        border-color: #818cf8 !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
    }

    /* 4. BUTTON DESIGN */
    .stButton > button {
        background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        border: none !important;
        padding: 0.6rem 1rem !important;
        box-shadow: 0 10px 15px -3px rgba(79, 70, 229, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 14px 20px -3px rgba(79, 70, 229, 0.5) !important;
    }

    /* 5. SIDEBAR STYLING */
    section[data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid #1e293b;
    }
    
    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }

    /* 6. STREAMLIT CONTAINER STYLING FOR REPORT CARD */
    div[data-testid="stVerticalBlock"] > div.report-card-container {
        background: rgba(30, 41, 59, 0.85);
        backdrop-filter: blur(10px);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        margin-top: 15px;
    }
    
    /* Markdown Headings inside Report */
    .stMarkdown h2 {
        font-size: 1.6rem !important;
        font-weight: 800 !important;
        color: #38bdf8 !important;
        margin-top: 24px !important;
        margin-bottom: 12px !important;
        border-bottom: 1px solid #334155;
        padding-bottom: 6px;
    }

    .stMarkdown p, .stMarkdown ul, .stMarkdown ol {
        font-size: 1.05rem !important;
        line-height: 1.7 !important;
    }
    
    code {
        color: #38bdf8 !important;
        background-color: #0f172a !important;
        padding: 2px 6px;
        border-radius: 4px;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:
    st.markdown("### ⚙️ Engine Control")
    api_key = st.text_input("Gemini API Key:", type="password", help="Enter key to unlock AI agent")
    st.markdown("---")
    
    st.markdown("### 🚀 Features")
    st.markdown("""
    - ⚡ **Real-time Bug Detection**
    - 🛠️ **Automated Refactoring**
    - 🛡️ **Security Vulnerability Checks**
    - 📈 **Performance Insights**
    """)
    st.markdown("---")
    st.markdown("<span style='color: #64748b !important; font-size: 0.8rem;'>-Khushal Kumar</span>", unsafe_allow_html=True)

# HEADERS
st.markdown('<p class="main-header">⚡ AI Code Reviewer</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Production-grade AI code reviewer & autonomous bug fixer.</p>', unsafe_allow_html=True)

# 📥 INPUT SECTION
st.markdown("#### 📥 Source Code Input")
user_code = st.text_area(
    label="Code Input",
    height=280,
    placeholder="// Paste your Python, JavaScript, or C++ code here...\n\ndef divide_numbers(a, b):\n    return a / b  # Potential ZeroDivisionError!",
    label_visibility="collapsed"
)

# Dynamic Button Logic
button_text = "⏳ Analyzing Code, Please Wait..." if st.session_state.is_loading else "🚀 Analyze & Fix Code"
st.button(
    button_text, 
    use_container_width=True, 
    on_click=start_loading, 
    disabled=st.session_state.is_loading
)

st.markdown("---")

# 📤 OUTPUT SECTION (Anchor Div)
st.markdown('<div id="report-anchor"></div>', unsafe_allow_html=True)
st.markdown("#### 📤 Agent Intelligence Report")

# API LOGIC EXECUTION
if st.session_state.is_loading:
    if not api_key:
        st.error("🔑 API Key Missing: Please enter your Gemini API Key in the left sidebar.")
        st.session_state.is_loading = False
    elif not user_code.strip():
        st.warning("⚠️ Empty Code: Please input some code snippets to begin analysis.")
        st.session_state.is_loading = False
    else:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-2.5-flash")

            system_prompt = f"""
            You are a Lead Software Architect conducting a strict code review.
            Analyze the provided code carefully before generating feedback.

            IMPORTANT FORMATTING RULES:
            - ALWAYS place headings on their own separate lines (`## Heading Title`).
            - ALL explanations, paragraphs, or bullet points MUST start on a NEW LINE below the heading.

            STRUCTURE & LOGIC RULES:
            1. IF THE CODE IS ALREADY CORRECT / BUG-FREE:
               - Under Section 1, state clearly on a NEW line below the heading:
                 "✅ **No Bugs or Vulnerabilities Found!** The provided code is logically sound and follows good practices."
                 Then explain why it is correct.
               - Under Section 2, don't show this section
               - Under Section 3, don't show this section

            2. IF THE CODE HAS BUGS OR VULNERABILITIES:
               - Under Section 1, list and detail all errors clearly.
               - Under Section 2, provide fully corrected, production-ready code.
               - Under Section 3, give 2 actionable performance/security tips.

            You MUST use these exact Markdown headers:

            ## 1. 🔍 Vulnerabilities & Bugs

            ## 2. 🛠️ Optimized & Fixed Code

            ## 3. ⚡ Architecture & Optimization Advice

            Source Code to Analyze:
            ```
            {user_code}
            ```
            """

            with st.spinner("🧠 AI Agent analyzing code logic and syntax..."):
                response = model.generate_content(system_prompt)
                st.session_state.analysis_result = response.text

        except Exception as e:
            st.error(f"❌ Execution Error: {str(e)}")
            st.session_state.analysis_result = None

        # Reset button state and trigger rerun
        st.session_state.is_loading = False
        st.rerun()

# CLEAN OUTPUT RENDER WITHOUT EMPTY HTML BOX
if st.session_state.analysis_result:
    report_container = st.container()
    with report_container:
        st.markdown(st.session_state.analysis_result)

    # Reliable Auto-Scroll JavaScript Injector
    components.html(
        """
        <script>
            setTimeout(function() {
                var anchor = window.parent.document.getElementById('report-anchor');
                if (anchor) {
                    anchor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            }, 300);
        </script>
        """,
        height=0,
    )
elif not st.session_state.is_loading:
    st.info("👆 Paste your code above and click **'Analyze & Fix Code'** to get the intelligence report below.")