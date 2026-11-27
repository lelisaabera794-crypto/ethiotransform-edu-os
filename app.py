import streamlit as st
import numpy as np
import scipy.integrate as integrate
import sympy as sp
import plotly.graph_objects as go
import json
import re
import traceback
from groq import Groq

st.set_page_config(
    page_title="EthioTransform OS | National Education & Innovation Infrastructure",
    page_icon="🇪🇹",
    layout="centered"
)

st.title("🇪🇹 EthioTransform National Education OS")
st.caption("Autonomous Self-Healing Virtual Labs, Critical Thinking & Teacher-Student-University Infrastructure")

api_key = ""
try:
    if "GROQ_API_KEY" in st.secrets:
        api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

def get_active_model(client):
    candidates = [
        "openai/gpt-oss-120b",
        "qwen/qwen3.8-27b",
        "openai/gpt-oss-20b",
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant"
    ]
    try:
        models = [m.id for m in client.models.list().data]
        for c in candidates:
            if c in models:
                return c
        for m in models:
            if not any(bad in m.lower() for bad in ["whisper", "guard", "orpheus"]):
                return m
    except Exception:
        pass
    return "openai/gpt-oss-120b"

def run_autonomous_pipeline(client, query, domain, tier, lang, max_retries=3):
    model_id = get_active_model(client)

    lang_guide = {
        "English": "Write all outputs in clear, inspiring, rigorous academic English.",
        "Afaan Oromoo (Qubee)": (
            "Write all titles, labels, explanations, teacher guides, and questions in fluent, grammatically natural Afaan Oromoo (Qubee) "
            "using authentic Ethiopian academic terminology (Humni = Force, Saffisa = Velocity, Guutinsa = Acceleration, Anniyoo = Energy, "
            "Hanga = Mass, Ho'a = Heat, Elektiriikii = Electricity, Maagneetiizimii = Magnetism, Herrega = Mathematics, Keemistirii = Chemistry, Baayoloojii = Biology). "
            "Write like a native Oromo university professor."
        ),
        "Amharic (አማርኛ)": (
            "Write all titles, labels, explanations, teacher guides, and questions in fluent, grammatically natural Amharic (አማርኛ) "
            "using authentic Ethiopian academic terminology (ኃይል = Force, ፍጥነት = Velocity, ሽምጠጣ = Acceleration, ጉልበት = Energy, "
            "መጠነ-ቁስ = Mass, ሙቀት = Heat, ኤሌክትሪክ = Electricity, ሒሳብ = Mathematics, ኬሚስትሪ = Chemistry, ባዮሎጂ = Biology). "
            "Write like a native Ethiopian university professor."
        ),
        "Trilingual (English + Afaan Oromoo + Amharic)": (
            "Present every explanation, challenge, and engineering insight cleanly organized in three languages: "
            "1) English, 2) Fluent Native Afaan Oromoo (Qubee), and 3) Fluent Native Amharic (አማርኛ)."
        )
    }[lang]

    prompt = f"""
    You are EthioTransform OS, an autonomous scientific discovery and national education architecture built for Ethiopia.
    Discipline: {domain}
    Education Tier: {tier}
    Language Requirement: {lang_guide}
    Topic / Problem: "{query}"

    Reason from first principles without using pre-scripted templates. Synthesize a custom interactive 2D or 3D computational simulation using `numpy`, `scipy.integrate`, `sympy`, and `plotly.graph_objects` (`go`).
    - Use 2D interactive plots (`go.Scatter`, `go.Bar`) for Elementary/Middle School or inherently 1D/2D concepts.
    - Use 3D interactive plots (`go.Scatter3d`, `go.Surface`) for spatial fields, orbits, molecular structures, wavefunctions, or multi-variable systems.

    Return ONLY valid JSON with these exact keys (no markdown code fences, no text outside JSON):
    {{
      "title": "Descriptive title in target language",
      "subfield": "Detected scientific or engineering subfield",
      "viz_mode": "2D Interactive Lab or 3D Spatial Lab",
      "latex_formula": "Governing mathematical equation(s) in clean LaTeX",
      "socratic_prediction": "Question challenging students to predict what happens before moving parameter sliders (in target language)",
      "student_first_principles": "Deep first-principles explanation for students: 1) Physical intuition, 2) Core laws & derivation, 3) Common exam misconceptions to avoid (in target language)",
      "creativity_challenge": "Hands-on innovation challenge asking students how to use this principle to invent a real solution in Ethiopia (in target language)",
      "teacher_university_guide": "Complete instructional guide for Ethiopian teachers/lecturers: learning objectives, how to demonstrate without physical lab hardware, and 3 critical-thinking assessment questions (in target language)",
      "moe_national_infrastructure": "Strategic link to Ethiopian national development (GERD hydropower, solar microgrids, agriculture, telecom, healthcare, manufacturing) and curriculum reform (in target language)",
      "parameters": {{
        "p1": {{"label": "Parameter 1 name with units (in target language)", "min": 0.1, "max": 10.0, "default": 2.0}},
        "p2": {{"label": "Parameter 2 name with units (in target language)", "min": 0.1, "max": 10.0, "default": 1.0}}
      }},
      "simulation_code": "Valid Python code defining `def run_sim(params):` using `np`, `integrate`, `sp`, and `go`. Read parameters via `params['p1']`, etc., solve accurately, and return Plotly Figure `fig`. Never call `fig.show()`. Label axes clearly with units."
    }}
    """

    feedback = ""
    for attempt in range(1, max_retries + 1):
        response = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "system", "content": "Output strictly valid JSON only. Never wrap output in markdown fences."},
                {"role": "user", "content": prompt + feedback}
            ],
            temperature=0.2
        )
        raw = response.choices.message.content.strip()
        cleaned = re.sub(r"^```json|^```|```$", "", raw, flags=re.MULTILINE).strip()

        try:
            parsed = json.loads(cleaned)
            defaults = {k: float(v["default"]) for k, v in parsed["parameters"].items()}
            sandbox = {"np": np, "integrate": integrate, "sp": sp, "go": go}
            exec(parsed["simulation_code"], sandbox)
            fig_test = sandbox["run_sim"](defaults)
            if fig_test is None:
                raise ValueError("run_sim returned None")
            parsed["pass_count"] = attempt
            return parsed
        except Exception as err:
            err_trace = traceback.format_exc()
            feedback = f"\n\nSELF-HEALING FIX (Attempt {attempt} failed):\nError: {str(err)}\nTraceback:\n{err_trace}\nReturn fixed, strictly valid JSON."

    raise RuntimeError("Self-healing verification reached maximum retries. Please rephrase the physical or mathematical scenario slightly.")

col1, col2, col3 = st.columns(3)
with col1:
    domain = st.selectbox(
        "🧬 Subject:",
        ["Auto-Detect Any Subject", "Physics", "Mathematics", "Chemistry", "Biology & Health", "Computer Science & AI", "Engineering & Energy", "Economics"]
    )
with col2:
    tier = st.selectbox(
        "🎓 Education Tier:",
        ["Elementary (Grades 1-6)", "High School (Grades 7-12)", "University BSc", "Postgraduate & Research"]
    )
with col3:
    lang = st.selectbox(
        "🌍 Language:",
        ["English", "Afaan Oromoo (Qubee)", "Amharic (አማርኛ)", "Trilingual (English + Afaan Oromoo + Amharic)"]
    )

query = st.text_area(
    "🔬 Enter ANY Scientific Problem, Curriculum Concept, or Innovation Challenge:",
    value="3D spiral trajectory of a charged particle in a magnetic field"
)

if st.button("🚀 Synthesize Autonomous Lab & National Curriculum Module", use_container_width=True):
    if not api_key:
        st.error("Administrator Notice: Please configure GROQ_API_KEY in Streamlit App Secrets.")
    else:
        with st.spinner("🧠 Reasoning from first principles & verifying simulation in self-healing sandbox..."):
            try:
                client = Groq(api_key=api_key)
                result = run_autonomous_pipeline(client, query, domain, tier, lang)
                st.session_state["ethio_os_data"] = result
            except Exception as e:
                st.error(f"System Notice: {e}")

if "ethio_os_data" in st.session_state:
    data = st.session_state["ethio_os_data"]
    st.divider()
    st.subheader(f"🌐 {data['title']}")
    st.caption(f"Field: **{data['subfield']}** | Mode: **{data['viz_mode']}** | Self-Healing Check: **Verified (Pass {data.get('pass_count', 1)})**")

    st.latex(data["latex_formula"])
    st.info(f"🤔 **Predict First (Critical Thinking):** {data['socratic_prediction']}")

    st.markdown("### 🎛️ Interactive Experiment Controls")
    live_vals = {}
    for k, meta in data["parameters"].items():
        live_vals[k] = st.slider(
            label=meta["label"],
            min_value=float(meta["min"]),
            max_value=float(meta["max"]),
            value=float(meta["default"])
        )

    try:
        sandbox = {"np": np, "integrate": integrate, "sp": sp, "go": go}
        exec(data["simulation_code"], sandbox)
        fig = sandbox["run_sim"](live_vals)
        fig.update_layout(height=520, margin=dict(l=10, r=10, b=10, t=40))
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning(f"Parameter boundary reached ({e}). Adjust slider slightly.")

    tab_student, tab_creativity, tab_teacher, tab_moe = st.tabs([
        "👨‍🎓 Student First-Principles",
        "💡 Innovation & Creativity",
        "👩‍🏫 Teacher & University Guide",
        "🏛️ MoE & National Impact"
    ])

    with tab_student:
        st.write(data["student_first_principles"])
    with tab_creativity:
        st.write(data["creativity_challenge"])
    with tab_teacher:
        st.write(data["teacher_university_guide"])
    with tab_moe:
        st.write(data["moe_national_infrastructure"])

    full_doc = (
        f"# {data['title']}\n"
