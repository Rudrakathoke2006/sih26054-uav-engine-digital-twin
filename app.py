"""
AeroTwin-PX v2: Ground Control Station (GCS) Defense Avionics Dashboard
Bespoke Aerospace UI for Real-Time Aero-Piston Engine Digital Twin Health Monitoring,
AI Diagnostics, RUL Estimation, Mission Reliability Simulation, and Cryptographic Audit Logs.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import time

from synthesizer import TelemetrySynthesizer
from physics_engine import EKFStateEstimator
from health_engine import EngineHealthEngine
from models import AIDiagnosticsSuite
from reliability_engine import MissionReliabilityEngine
from audit_log import CryptographicAuditLog
from database import AeroTwinDatabase
import importlib
import twin_adapter
import twin_3d
importlib.reload(twin_3d)
from twin_adapter import TwinVisualizationAdapter
from twin_3d import render_3d_digital_twin, render_3d_background_canvas




# Page Configuration
st.set_page_config(
    page_title="AeroTwin-PX v2 | Defense Avionics GCS",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Bespoke Aerospace Avionics Dark HUD Theme)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@500;600;700&display=swap');
    
    .stApp {
        background: radial-gradient(circle at 50% 20%, #0c1427 0%, #050811 100%);
        font-family: 'Rajdhani', sans-serif;
        color: #e2e8f0;
    }
    
    /* Aerospace HUD Glassmorphic Cards */
    .hud-card {
        background: rgba(10, 17, 34, 0.75);
        border: 1px solid rgba(0, 240, 255, 0.3);
        border-radius: 8px;
        padding: 16px 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.8), inset 0 0 15px rgba(0, 240, 255, 0.05);
        backdrop-filter: blur(12px);
        position: relative;
        overflow: hidden;
        margin-bottom: 12px;
    }
    .hud-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; width: 4px; height: 100%;
        background: #00f0ff;
        box-shadow: 0 0 10px #00f0ff;
    }
    .hud-card-warning::before { background: #ffb700; box-shadow: 0 0 10px #ffb700; }
    .hud-card-critical::before { background: #ff3366; box-shadow: 0 0 10px #ff3366; }

    .hud-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        color: #94a3b8;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .hud-value {
        font-family: 'Orbitron', sans-serif;
        font-size: 24px;
        font-weight: 900;
        color: #ffffff;
        text-shadow: 0 0 12px rgba(0, 240, 255, 0.4);
    }
    .hud-sub {
        font-size: 12px;
        color: #64748b;
        margin-top: 2px;
    }

    /* Top Avionics Header */
    .avionics-header {
        background: linear-gradient(90deg, rgba(5, 12, 24, 0.95) 0%, rgba(13, 27, 48, 0.9) 50%, rgba(5, 12, 24, 0.95) 100%);
        border: 1px solid rgba(0, 240, 255, 0.4);
        border-radius: 10px;
        padding: 14px 22px;
        margin-bottom: 18px;
        box-shadow: 0 0 20px rgba(0, 240, 255, 0.15);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    .hud-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 4px;
        font-family: 'Orbitron', sans-serif;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-right: 6px;
    }
    .badge-cyan { background: rgba(0, 240, 255, 0.12); color: #00f0ff; border: 1px solid rgba(0, 240, 255, 0.4); }
    .badge-emerald { background: rgba(0, 255, 157, 0.12); color: #00ff9d; border: 1px solid rgba(0, 255, 157, 0.4); }
    .badge-amber { background: rgba(255, 183, 0, 0.12); color: #ffb700; border: 1px solid rgba(255, 183, 0, 0.4); }

    /* Animated Pulse Glow Dot */
    .pulse-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #00ff9d;
        box-shadow: 0 0 10px #00ff9d;
        animation: pulseAnimation 1.5s infinite alternate;
        margin-right: 6px;
    }
    @keyframes pulseAnimation {
        0% { opacity: 0.3; transform: scale(0.8); }
        100% { opacity: 1; transform: scale(1.2); }
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State Singleton Engines & DB
if "db" not in st.session_state:
    st.session_state.db = AeroTwinDatabase()
    st.session_state.synthesizer = TelemetrySynthesizer()
    st.session_state.ekf = EKFStateEstimator()
    st.session_state.health_engine = EngineHealthEngine()
    st.session_state.ai_suite = AIDiagnosticsSuite()
    st.session_state.reliability_engine = MissionReliabilityEngine()
    st.session_state.audit_log = CryptographicAuditLog()
    st.session_state.step = 0
    st.session_state.telemetry_history = []

# Sidebar Avionics Controls
st.sidebar.image("https://img.icons8.com/color/96/drone.png", width=70)
st.sidebar.title("AERO-AVIONICS GCS")
st.sidebar.caption("DRDO / SIH PS 26054 Defense Suite")
st.sidebar.divider()

st.sidebar.subheader("🕹️ Mission Flight Profile")
profile = st.sidebar.selectbox(
    "Operating Envelope",
    ["Normal Cruise", "High Altitude (18,000 ft)", "Hot Weather (42°C)", "Rapid Throttle", "Long Endurance"]
)

st.sidebar.subheader("⚠️ Fault Injector (Demonstration)")
fault_choice = st.sidebar.selectbox(
    "Inject Synthetic Fault",
    ["None / Healthy", "Cylinder Misfire", "Injector Coking", "Lubrication Failure", "Sensor Drift", "Combustion Instability", "Thermal Overheating", "Abnormal Vibration"]
)

fault_severity = st.sidebar.slider("Fault Severity", 0.0, 1.0, 0.0 if fault_choice == "None / Healthy" else 0.7, 0.1)

st.sidebar.divider()
auto_run = st.sidebar.checkbox("Auto-Stream Telemetry (10 Hz)", value=False)
if st.sidebar.button("Step Telemetry (+1 Tick)") or auto_run:
    st.session_state.step += 1

if st.sidebar.button("Reset Telemetry & Audit Log"):
    st.session_state.step = 0
    st.session_state.telemetry_history = []
    st.session_state.audit_log = CryptographicAuditLog()
    st.rerun()

# Map UI fault choice to synthesizer strings
fault_map_str = {
    "None / Healthy": "none",
    "Cylinder Misfire": "misfire",
    "Injector Coking": "injector_coking",
    "Lubrication Failure": "lubrication_loss",
    "Sensor Drift": "sensor_drift",
    "Combustion Instability": "combustion_instability",
    "Thermal Overheating": "overheating",
    "Abnormal Vibration": "abnormal_vibration"
}

# Generate Current Telemetry Frame
current_fault_key = fault_map_str[fault_choice]
frame = st.session_state.synthesizer.generate_frame(
    profile=profile,
    fault_type=current_fault_key,
    severity=fault_severity,
    step=st.session_state.step
)

# Process through EKF & Physics Engine
ekf_res = st.session_state.ekf.process_step(frame)
residuals = ekf_res["physics_residuals"]
mvem_exp = ekf_res["mvem_expected"]

# Process through Health Engine & Sensor Validator
sensor_health = st.session_state.health_engine.evaluate_sensor_health(frame, residuals)
subsystem_health = st.session_state.health_engine.compute_subsystem_health(frame, residuals)

# Process through AI Diagnostics
ai_res = st.session_state.ai_suite.predict_diagnostics(frame, residuals)

# Extract Unified Twin State for 3D Visualization
twin_visualization_state = TwinVisualizationAdapter.extract_twin_state(
    telemetry=frame,
    mvem_exp=mvem_exp,
    ekf_est=ekf_res["ekf_estimated_state"],
    residuals=residuals,
    sensor_health=sensor_health,
    subsystem_health=subsystem_health,
    ai_res=ai_res
)

# Persist Frame to 13-Domain Database (SQLite)
st.session_state.db.record_telemetry_step(
    engine_id="ENG-001",
    session_id="SESS_ISR-042",
    telemetry=frame,
    mvem_exp=mvem_exp,
    ekf_est=ekf_res["ekf_estimated_state"],
    residuals=residuals,
    health_info=subsystem_health,
    ai_info=ai_res
)

# Log Frame to Cryptographic Audit Ledger
st.session_state.audit_log.append_record("TELEMETRY_FRAME", frame)
if ai_res["is_anomaly"] or ai_res["fault_class_id"] != 0:
    st.session_state.audit_log.append_record("AI_DIAGNOSTIC_ALERT", {
        "fault": ai_res["predicted_fault"],
        "confidence": ai_res["fault_confidence_pct"],
        "anomaly_score": ai_res["anomaly_score"]
    })

# Store history for graphing
hist_entry = {**frame, **subsystem_health["subsystems"], "ehi": subsystem_health["engine_health_index"], "anomaly_score": ai_res["anomaly_score"]}
st.session_state.telemetry_history.append(hist_entry)

# Top Flight Avionics GCS Header Bar
st.markdown(f"""<div class="avionics-header">
    <div>
        <span class="hud-badge badge-cyan">DRDO / iDEX PS 26054</span>
        <span class="hud-badge badge-emerald"><span class="pulse-dot"></span>LIVE DOWNLINK</span>
        <span class="hud-badge badge-amber">ENVELOPE: {profile.upper()}</span>
        <h2 style="font-family: 'Orbitron', sans-serif; font-size: 20px; font-weight: 900; color: #ffffff; margin: 4px 0 0 0; text-shadow: 0 0 10px rgba(0,240,255,0.4);">
            AEROTWIN-PX v2 DEFENSE AVIONICS SUITE
        </h2>
    </div>
    <div style="text-align: right;">
        <div style="font-family: 'Orbitron', sans-serif; font-size: 16px; font-weight: 700; color: #00f0ff;">MISSION STEP: #{st.session_state.step:04d}</div>
        <div style="font-size: 12px; color: #94a3b8;">SAT-LINK: 99.8% | LATENCY: 18.4 ms</div>
    </div>
</div>""", unsafe_allow_html=True)

# Top KPI Metric Cards (Avionics Glassmorphic HUD)
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

ehi = subsystem_health["engine_health_index"]
status_txt = subsystem_health["health_status"]
twin_conf = sensor_health["digital_twin_confidence"]
rul_hrs = ai_res["rul_hours"]
rul_bounds = ai_res["rul_interval_hours"]
anom_sc = ai_res["anomaly_score"]
pred_f = ai_res["predicted_fault"]
conf = ai_res["fault_confidence_pct"]

card_class_anom = "hud-card-critical" if ai_res["is_anomaly"] else "hud-card"

with kpi1:
    st.markdown(f"""<div class="hud-card">
        <div class="hud-title">ENGINE EHI</div>
        <div class="hud-value" style="color: #00ff9d;">{ehi}%</div>
        <div class="hud-sub">{status_txt}</div>
    </div>""", unsafe_allow_html=True)

with kpi2:
    st.markdown(f"""<div class="hud-card">
        <div class="hud-title">TWIN CONFIDENCE</div>
        <div class="hud-value" style="color: #00f0ff;">{twin_conf}%</div>
        <div class="hud-sub">Sensor Integrity Score</div>
    </div>""", unsafe_allow_html=True)

with kpi3:
    st.markdown(f"""<div class="hud-card">
        <div class="hud-title">PREDICTED RUL</div>
        <div class="hud-value" style="color: #38bdf8;">{rul_hrs} hrs</div>
        <div class="hud-sub">CI: {rul_bounds[0]} - {rul_bounds[1]} h</div>
    </div>""", unsafe_allow_html=True)

with kpi4:
    anom_color = "#ff3366" if ai_res["is_anomaly"] else "#00ff9d"
    st.markdown(f"""<div class="{card_class_anom}">
        <div class="hud-title">ANOMALY SCORE</div>
        <div class="hud-value" style="color: {anom_color};">{anom_sc}</div>
        <div class="hud-sub">{'ALERT TRIGGERED' if ai_res['is_anomaly'] else 'Nominal Bounds'}</div>
    </div>""", unsafe_allow_html=True)

with kpi5:
    st.markdown(f"""<div class="hud-card">
        <div class="hud-title">DIAGNOSED FAULT</div>
        <div class="hud-value" style="color: #ffb700; font-size: 17px;">{pred_f}</div>
        <div class="hud-sub">Confidence: {conf}%</div>
    </div>""", unsafe_allow_html=True)

st.divider()

# Navigation Tabs (Clean Bespoke Aerospace Cockpit Interface)
tab0, tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📡 AVIONICS HUD & COCKPIT",
    "🛸 3D DIGITAL TWIN CANAL",
    "🗺️ GIS TACTICAL MAP",
    "🧠 AI DIAGNOSTICS & SHAP",
    "⏳ RUL & MONTE CARLO",
    "🔒 MERKLE AUDIT LEDGER"
])

# TAB 0: AVIONICS HUD & COCKPIT INSTRUMENTS
with tab0:
    st.markdown("""<div style="background: rgba(10, 17, 34, 0.85); padding: 22px; border-radius: 12px; border: 1px solid rgba(0, 240, 255, 0.3); margin-bottom: 20px;">
        <h3 style="font-family: 'Orbitron', sans-serif; color: #00f0ff; margin-top: 0; font-size: 18px;">🛩️ PRIMARY FLIGHT DISPLAY (PFD) & TACTICAL RADAR HUD</h3>
        <p style="color: #94a3b8; font-size: 13px; margin-bottom: 20px;">Real-Time Aircraft Flight Attitude, Radar Target Scanning, and Engine Dial Telemetry</p>
    </div>""", unsafe_allow_html=True)

    col_cockpit1, col_cockpit2, col_cockpit3 = st.columns([1, 1, 1.2])

    # Column 1: PFD Artificial Horizon & Flight Instruments
    with col_cockpit1:
        st.markdown("""<div class="hud-card">
            <div class="hud-title">PRIMARY FLIGHT DISPLAY (PFD) ARTIFICIAL HORIZON</div>
            <div style="text-align: center; padding: 15px 0;">
                <svg width="220" height="180" viewBox="0 0 220 180">
                    <circle cx="110" cy="90" r="80" fill="#0c192c" stroke="#00f0ff" stroke-width="2" />
                    <!-- Sky & Ground Split -->
                    <clipPath id="horizonClip">
                        <circle cx="110" cy="90" r="78" />
                    </clipPath>
                    <g clip-path="url(#horizonClip)">
                        <rect x="10" y="10" width="200" height="80" fill="#0284c7" opacity="0.6" />
                        <rect x="10" y="90" width="200" height="80" fill="#78350f" opacity="0.6" />
                        <line x1="20" y1="90" x2="200" y2="90" stroke="#ffffff" stroke-width="2" />
                        <path d="M 90 90 L 110 80 L 130 90 L 110 100 Z" fill="#ffb700" stroke="#ffffff" stroke-width="1.5" />
                    </g>
                    <!-- Pitch Ladder Marks -->
                    <line x1="85" y1="70" x2="135" y2="70" stroke="#ffffff" stroke-width="1.5" />
                    <line x1="85" y1="110" x2="135" y2="110" stroke="#ffffff" stroke-width="1.5" />
                    <text x="110" y="172" text-anchor="middle" fill="#00f0ff" font-family="Orbitron" font-size="11">PITCH: 3.2° | ROLL: 1.5°</text>
                </svg>
            </div>
        </div>""", unsafe_allow_html=True)

    # Column 2: Tactical Radar Target Scanner Sweep
    with col_cockpit2:
        st.markdown("""<div class="hud-card">
            <div class="hud-title">TACTICAL RADAR TARGET SCANNER</div>
            <div style="text-align: center; padding: 15px 0;">
                <svg width="220" height="180" viewBox="0 0 220 180">
                    <circle cx="110" cy="90" r="75" fill="#051424" stroke="#00ff9d" stroke-width="1.5" />
                    <circle cx="110" cy="90" r="50" fill="none" stroke="#00ff9d" stroke-width="1" stroke-dasharray="3" />
                    <circle cx="110" cy="90" r="25" fill="none" stroke="#00ff9d" stroke-width="1" stroke-dasharray="3" />
                    <line x1="110" y1="15" x2="110" y2="165" stroke="#00ff9d" stroke-width="1" opacity="0.4" />
                    <line x1="35" y1="90" x2="185" y2="90" stroke="#00ff9d" stroke-width="1" opacity="0.4" />
                    <!-- Animated Radar Sweep Cone -->
                    <polygon points="110,90 170,40 180,70" fill="url(#radarSweep)" />
                    <defs>
                        <linearGradient id="radarSweep" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#00ff9d" stop-opacity="0.6"/>
                            <stop offset="100%" stop-color="#00ff9d" stop-opacity="0.0"/>
                        </linearGradient>
                    </defs>
                    <!-- Drone Target Dot -->
                    <circle cx="140" cy="65" r="5" fill="#ef4444" />
                    <circle cx="140" cy="65" r="10" fill="none" stroke="#ef4444" stroke-width="1.5">
                        <animate attributeName="r" values="5;12;5" dur="1.5s" repeatCount="indefinite" />
                    </circle>
                    <text x="110" y="172" text-anchor="middle" fill="#00ff9d" font-family="Orbitron" font-size="11">TARGET: TAPAS-042 [ACTIVE]</text>
                </svg>
            </div>
        </div>""", unsafe_allow_html=True)

    # Column 3: Engine Dial Gauges (RPM, CHT, EGT, Oil Pressure)
    with col_cockpit3:
        st.markdown("""<div class="hud-card">
            <div class="hud-title">ENGINE DIAL GAUGES TELEMETRY</div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; padding: 10px 0;">
                <div style="text-align: center; background: rgba(5,12,24,0.6); padding: 10px; border-radius: 6px; border: 1px solid rgba(0,240,255,0.2);">
                    <div style="font-family: Orbitron; font-size: 10px; color: #94a3b8;">RPM VELOCITY</div>
                    <div style="font-family: Orbitron; font-size: 20px; font-weight: 900; color: #00f0ff;">{}</div>
                    <div style="font-size: 10px; color: #00ff9d;">Target: 4,800</div>
                </div>
                <div style="text-align: center; background: rgba(5,12,24,0.6); padding: 10px; border-radius: 6px; border: 1px solid rgba(0,240,255,0.2);">
                    <div style="font-family: Orbitron; font-size: 10px; color: #94a3b8;">CYLINDER HEAD (CHT)</div>
                    <div style="font-family: Orbitron; font-size: 20px; font-weight: 900; color: #ffb700;">{} °C</div>
                    <div style="font-size: 10px; color: #64748b;">Max Limit: 135°C</div>
                </div>
                <div style="text-align: center; background: rgba(5,12,24,0.6); padding: 10px; border-radius: 6px; border: 1px solid rgba(0,240,255,0.2);">
                    <div style="font-family: Orbitron; font-size: 10px; color: #94a3b8;">EXHAUST GAS (EGT)</div>
                    <div style="font-family: Orbitron; font-size: 20px; font-weight: 900; color: #ff3366;">{} °C</div>
                    <div style="font-size: 10px; color: #64748b;">Max Limit: 880°C</div>
                </div>
                <div style="text-align: center; background: rgba(5,12,24,0.6); padding: 10px; border-radius: 6px; border: 1px solid rgba(0,240,255,0.2);">
                    <div style="font-family: Orbitron; font-size: 10px; color: #94a3b8;">OIL PRESSURE</div>
                    <div style="font-family: Orbitron; font-size: 20px; font-weight: 900; color: #00ff9d;">{} bar</div>
                    <div style="font-size: 10px; color: #00ff9d;">Nominal Range: 3-5 bar</div>
                </div>
            </div>
        </div>""".format(frame['rpm'], frame['cht_c'], frame['egt_c'], frame['oil_pressure_bar']), unsafe_allow_html=True)

    st.subheader("🛸 LIVE 3D MALE UAV DRONE FLIGHT CANVAS")
    render_3d_background_canvas(twin_visualization_state, height=380)


# TAB 1: 3D DIGITAL TWIN CANAL
with tab1:
    st.subheader("🛸 Interactive 3D MALE-UAV Drone & Aero Piston Engine Digital Twin")
    st.caption("Live WebGL 3D virtual representation synchronized with engine telemetry, propeller RPM velocity, aircraft attitude, physics residuals (ΔS), and thermal subsystem heatmaps.")
    
    render_3d_digital_twin(twin_visualization_state, height=620)
    
    t_c1, t_c2, t_c3 = st.columns(3)
    with t_c1:
        st.write(f"**Aircraft Attitude:** Pitch: `{twin_visualization_state['pitch_deg']}°` | Roll: `{twin_visualization_state['roll_deg']}°` | Yaw: `{twin_visualization_state['yaw_deg']}°`")
    with t_c2:
        st.write(f"**Route Position:** Lat: `{twin_visualization_state['latitude']}` | Lon: `{twin_visualization_state['longitude']}` | Alt: `{twin_visualization_state['altitude_ft']} ft`")
    with t_c3:
        st.write(f"**Propeller Velocity:** `{twin_visualization_state['rpm']} RPM` ($\\omega = {twin_visualization_state['rpm'] * 0.1047:.1f}$ rad/s)")

    st.info("💡 **3D Interaction Guide:** Use the top toolbar to switch between **✈️ UAV View**, **🔧 Engine View**, **⚙️ Cutaway Mode**, and **🌡️ Diagnostic View**. Hover over any of the 11 3D sensor markers to inspect actual values, MVEM physics expectations, and residuals (ΔS).")

# TAB 2: GIS TACTICAL MAP
with tab2:
    st.subheader("🗺️ Tactical GIS Flight Trajectory Map & Drone Telemetry")
    st.caption("Real-Time GIS Drone Flight Path Tracker, Coordinates, Groundspeed, Altitude, and Geo-Fencing Boundary")
    
    col_map1, col_map2 = st.columns([2, 1])
    
    with col_map1:
        lat_base, lon_base = 28.6139, 77.2090
        step_val = max(20, st.session_state.step)
        t = np.linspace(0, 4*np.pi, step_val)
        lats = lat_base + 0.04 * np.sin(t)
        lons = lon_base + 0.06 * np.cos(t)
        
        fig_map = go.Figure()
        fig_map.add_trace(go.Scattermapbox(
            mode="lines+markers",
            lat=lats,
            lon=lons,
            marker=dict(size=6, color="#00f0ff"),
            line=dict(width=3, color="#00ff9d"),
            name="Drone Flight Path"
        ))
        fig_map.add_trace(go.Scattermapbox(
            mode="markers+text",
            lat=[lats[-1]],
            lon=[lons[-1]],
            marker=dict(size=14, color="#ff3366"),
            text=["✈️ MALE UAV DRONE (ACTIVE)"],
            textposition="top center",
            name="Active Drone Position"
        ))
        fig_map.update_layout(
            mapbox=dict(
                style="carto-darkmatter",
                center=dict(lat=lats[-1], lon=lons[-1]),
                zoom=11
            ),
            margin=dict(l=0, r=0, t=0, b=0),
            height=420,
            paper_bgcolor="#0b0f19",
            plot_bgcolor="#0b0f19"
        )
        st.plotly_chart(fig_map, use_container_width=True)

    with col_map2:
        st.markdown("""<div class="hud-card">
            <div class="hud-title">✈️ Drone Flight Navigation HUD</div>
            <p style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;"><b>Callsign:</b> DRDO-TAPAS-042</p>
            <p style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;"><b>Latitude:</b> 28.6139° N</p>
            <p style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;"><b>Longitude:</b> 77.2090° E</p>
            <p style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;"><b>Altitude:</b> 18,000 ft (MSL)</p>
            <p style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;"><b>Groundspeed:</b> 142.5 knots</p>
            <p style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;"><b>Heading:</b> 045° (NE)</p>
            <p style="font-size: 13px; color: #00ff9d; margin-bottom: 0;"><b>Geo-Fence Status:</b> INSIDE SAFE BOUNDS</p>
        </div>""", unsafe_allow_html=True)

# TAB 3: AI DIAGNOSTICS & SHAP
with tab3:
    col_xai1, col_xai2 = st.columns([1, 1])
    
    with col_xai1:
        st.subheader("🔍 Intelligent Fault Diagnostic Alert")
        if ai_res["is_anomaly"] or ai_res["fault_class_id"] != 0:
            st.error(f"🚨 **ALERT: {ai_res['predicted_fault']}** (Confidence: {ai_res['fault_confidence_pct']}%)")
        else:
            st.success("✅ **SYSTEM NOMINAL: Normal Engine Combustion State**")
            
        st.write(f"**Anomaly Score:** {ai_res['anomaly_score']} / 1.0 (Threshold: 0.45)")
        st.progress(ai_res["anomaly_score"])
        
        st.subheader("📡 Sensor Integrity & Drift Status")
        if sensor_health["suspect_sensors"]:
            st.warning(f"⚠️ Suspect Sensors Flagged: {', '.join(sensor_health['suspect_sensors'])}")
        else:
            st.info("🟢 All 8 Engine Telemetry Sensors Validated (Zero Drift Detected)")

    with col_xai2:
        st.subheader("🧬 SHAP Explainable AI Feature Importance Weightings")
        shap_df = pd.DataFrame(ai_res.get("shap_top_contributors", []))
        if not shap_df.empty:
            fig_shap = px.bar(shap_df, x="shap_weight", y="feature", orientation='h', title="Top-3 Diagnostic Feature Attribution Weights", color="shap_weight", color_continuous_scale="Viridis")
            fig_shap.update_layout(template="plotly_dark", height=260)
            st.plotly_chart(fig_shap, use_container_width=True)

# TAB 4: RUL & MONTE CARLO
with tab4:
    col_sim1, col_sim2 = st.columns([1.1, 1])
    
    with col_sim1:
        st.subheader("🎯 500-Run Monte Carlo Mission Reliability Simulator")
        sim_duration = st.slider("Target Mission Duration (Minutes)", 30, 360, 180)
        
        if st.button("🚀 Execute 500-Run Monte Carlo Simulation"):
            with st.spinner("Simulating stochastic environmental perturbations & thermal wear curves..."):
                sim_res = st.session_state.reliability_engine.simulate_mission_reliability(
                    mission_duration_min=sim_duration,
                    current_health=ehi,
                    current_rul=rul_hrs,
                    fault_active=(ai_res["fault_class_id"] != 0),
                    n_runs=500
                )
                
                st.success(f"Simulation Complete! **Mission Success Probability: {sim_res['success_probability_pct']}%**")
                
                sim_col1, sim_col2 = st.columns(2)
                sim_col1.metric("Predicted Health at Touchdown", f"{sim_res['predicted_end_health_pct']}%")
                sim_col2.metric("Thermal Degradation Rate", f"{sim_res['degradation_rate_per_hr']} %/hr")
                
                fig_dist = px.histogram(sim_res["end_health_distribution"], nbins=30, title="500-Run End-of-Mission Engine Health Distribution", labels={"value": "Engine Health Index (%)"})
                fig_dist.update_layout(template="plotly_dark", height=220)
                st.plotly_chart(fig_dist, use_container_width=True)

    with col_sim2:
        st.subheader("📉 Rolling Engine RUL Degradation Forecast Curve")
        hours_series = np.linspace(0, rul_hrs * 1.2, 50)
        rul_curve = ehi * np.exp(-0.002 * hours_series)
        
        df_rul = pd.DataFrame({"Operating Hours": hours_series, "Engine Health Index (%)": rul_curve})
        fig_rul = px.line(df_rul, x="Operating Hours", y="Engine Health Index (%)", title="Exponential RUL Degradation Trajectory")
        fig_rul.add_hline(y=70, line_dash="dash", line_color="orange", annotation_text="Maintenance Advisory Limit (70%)")
        fig_rul.add_hline(y=40, line_dash="dash", line_color="red", annotation_text="Critical Mission Limit (40%)")
        fig_rul.update_layout(template="plotly_dark", height=320)
        st.plotly_chart(fig_rul, use_container_width=True)

# TAB 5: MERKLE AUDIT LEDGER
with tab5:
    col_audit1, col_audit2 = st.columns([1.2, 1])
    
    with col_audit1:
        st.subheader("📜 Cryptographic HMAC-SHA256 Audit Trail Ledger")
        st.caption("Immutable append-only record of all telemetry steps, EKF residuals, and AI diagnostic alerts.")
        
        ledger_summary = st.session_state.audit_log.verify_integrity()
        st.json(ledger_summary)
        
        if st.button("🔒 Verify Audit Ledger Cryptographic Integrity"):
            integrity = st.session_state.audit_log.verify_integrity()
            if integrity["is_valid"]:
                st.success(f"🔒 **AUDIT LEDGER INTEGRITY VERIFIED (Status: {integrity['status']})**")
            else:
                st.error(f"🚨 **AUDIT LEDGER TAMPERING DETECTED: {integrity['message']}**")

    with col_audit2:
        st.subheader("🎞️ Historical Mission Telemetry Replay Scrubber")
        st.caption("Query historical database entries by session ID and inspect recorded engine states.")
        
        sess_id = st.text_input("Enter Mission Session ID", value="SESS_ISR-042")
        if st.button("🔍 Fetch Historical Session Frames"):
            hist_records = st.session_state.db.fetch_session_telemetry(sess_id)
            if hist_records:
                st.write(f"Found **{len(hist_records)}** telemetry frames recorded in database for `{sess_id}`.")
                st.dataframe(pd.DataFrame(hist_records), use_container_width=True)
            else:
                st.warning(f"No records found for session ID: `{sess_id}`")
