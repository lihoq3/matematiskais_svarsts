import json
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from physics import simulate_pendulum

st.set_page_config(
    page_title="Matemātiskā svārsta simulācija un analīze",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'><circle cx='8' cy='3' r='1.5' fill='%2364748b'/><line x1='8' y1='3' x2='11' y2='11' stroke='%2364748b' stroke-width='1.5'/><circle cx='11' cy='12' r='2.5' fill='%232563eb'/></svg>",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.1rem;
        padding-bottom: 1rem;
        max-width: 1500px;
    }
    h1 {
        font-size: 1.85rem !important;
        margin-bottom: 0.2rem !important;
    }

    /* Скрываем Deploy, индикаторы загрузки/выполнения и верхнюю полосу */
    .stAppDeployButton,
    [data-testid="stStatusWidget"],
    [data-testid="stHeaderActionElements"],
    [data-testid="stToolbar"] > div:first-child,
    .stDecoration {
        display: none !important;
    }

    /* Карточка результатов с нормальным контрастом в светлой и тёмной темах */
    .metric-box {
        background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        border: 1px solid rgba(128, 128, 128, 0.28);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 12px;
        font-size: 0.92rem;
        color: var(--text-color, inherit);
    }
    .metric-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        margin: 6px 0;
        color: var(--text-color, inherit);
    }
    .metric-row span:first-child {
        color: var(--text-color, inherit);
        opacity: 0.88;
    }
    .metric-val {
        font-weight: 700;
        color: var(--text-color, inherit);
        white-space: nowrap;
    }
    </style>

    <script>
      const cleanTopAndMenu = () => {
        const doc = window.parent ? window.parent.document : document;

        const selectors = [
          '.stAppDeployButton',
          '[data-testid="stStatusWidget"]',
          '[data-testid="stHeaderActionElements"]',
          '[data-testid="stToolbar"] > div:first-child',
          '.stDecoration'
        ];
        selectors.forEach(sel => {
          doc.querySelectorAll(sel).forEach(el => {
            el.style.setProperty('display', 'none', 'important');
          });
        });

        const menu = doc.querySelector('[data-testid="stMainMenuList"]');
        if (menu) {
          menu.querySelectorAll('a[href*="streamlit.io"]').forEach(el => {
            const item = el.closest('li, div') || el;
            item.style.setProperty('display', 'none', 'important');
          });

          const targets = ['made with streamlit', 'record screen', 'auto rerun'];
          menu.querySelectorAll('li, div, span, p, a, button, label').forEach(el => {
            const txt = (el.textContent || '').trim().toLowerCase();
            if (targets.some(t => txt.startsWith(t))) {
              const row = el.closest('[role="option"], [role="menuitem"], li') || el;
              if (row !== menu && row.children.length <= 4) {
                row.style.setProperty('display', 'none', 'important');
              }
            }
          });
        }
      };

      const parentDoc = window.parent ? window.parent.document : document;
      const observer = new MutationObserver(cleanTopAndMenu);
      observer.observe(parentDoc.body, { childList: true, subtree: true });
      cleanTopAndMenu();
    </script>
    """,
    unsafe_allow_html=True,
)

st.title("Matemātiskā svārsta simulācija un analīze")

DATA_PATH = os.path.join("data", "sample_inputs.csv")
df_samples = pd.read_csv(DATA_PATH)

top1, top2, top3 = st.columns([1.2, 2.2, 1.8])
with top1:
    speed_mult = st.radio(
        "Ātrums (Slow-mo)",
        [0.5, 1.0, 2.0],
        index=1,
        horizontal=True,
        format_func=lambda x: f"{x}x",
    )
with top2:
    v_cols = st.columns(5)
    show_v = v_cols[0].checkbox("V vektors", value=True)
    show_fg = v_cols[1].checkbox("Fg spēks", value=True)
    show_t = v_cols[2].checkbox("T spriegojums", value=True)
    show_trail = v_cols[3].checkbox("Trajektorija", value=True)
    show_grid = v_cols[4].checkbox("Režģis", value=True)
with top3:
    grav_preset = st.radio(
        "Brīvās krišanas paātrinājums g",
        ["Zeme (9.81)", "Mēness (1.62)", "Marss (3.71)", "Pielāgots"],
        index=0,
        horizontal=True,
    )

st.divider()

col_left, col_center, col_right = st.columns([1.15, 2.0, 1.35], gap="medium")

with col_left:
    st.subheader("Parametri & Iestatījumi")
    selected_scenario = st.selectbox(
        "Izvēlēties scenāriju (sample_inputs.csv)",
        df_samples["scenario_name"].tolist(),
    )
    row = df_samples[df_samples["scenario_name"] == selected_scenario].iloc[0]

    length = st.slider("Garums L (m)", 0.2, 3.0, float(row["length_m"]), 0.05)
    theta0 = st.slider("Sākuma leņķis θ₀ (°)", -170.0, 170.0, float(row["theta0_deg"]), 1.0)
    v0 = st.slider("Sākuma ātrums v₀ (m/s)", -5.0, 5.0, float(row["v0_ms"]), 0.1)
    mass = st.slider("Masa m (kg)", 0.05, 5.0, float(row["mass_kg"]), 0.05)

    if grav_preset == "Zeme (9.81)":
        gravity = 9.81
    elif grav_preset == "Mēness (1.62)":
        gravity = 1.62
    elif grav_preset == "Marss (3.71)":
        gravity = 3.71
    else:
        gravity = st.number_input("g (m/s²)", 0.5, 30.0, float(row["gravity_ms2"]), 0.01)

    st.markdown("**Papildu iestatījumi**")
    use_damping = st.checkbox("Gaisa pretestība / Slāpēšana", value=float(row["damping_1s"]) > 0)
    damping = (
        st.slider(
            "Berzes koeficients γ (1/s)",
            0.0,
            2.0,
            float(row["damping_1s"]) if float(row["damping_1s"]) > 0 else 0.1,
            0.02,
        )
        if use_damping
        else 0.0
    )

    use_pivot = st.checkbox("Piekāruma punkta svārstības", value=float(row["pivot_amp_m"]) > 0)
    if use_pivot:
        pivot_period = st.slider("Periods Tp (s)", 0.3, 5.0, float(row["pivot_period_s"]), 0.1)
        pivot_amp = st.slider(
            "Amplitūda Ap (m)",
            0.01,
            0.4,
            float(row["pivot_amp_m"]) if float(row["pivot_amp_m"]) > 0 else 0.1,
            0.01,
        )
    else:
        pivot_period, pivot_amp = 2.0, 0.0

    duration = st.slider("Simulācijas ilgums (s)", 5.0, 30.0, float(row["duration_s"]), 1.0)

res = simulate_pendulum(
    length=length,
    gravity=gravity,
    theta0_deg=theta0,
    v0_ms=v0,
    mass_kg=mass,
    damping=damping,
    pivot_amp=pivot_amp,
    pivot_period=pivot_period,
    duration=duration,
    num_points=700,
)

with col_center:
    sim_payload = json.dumps(
        {
            "t": np.round(res["t"], 4).tolist(),
            "theta": np.round(res["theta_rad"], 5).tolist(),
            "omega": np.round(res["omega"], 5).tolist(),
            "y_pivot": np.round(res["y_pivot"], 5).tolist(),
            "tension": np.round(res["tension"], 4).tolist(),
            "length": length,
            "gravity": gravity,
            "mass": mass,
            "speed": speed_mult,
            "showV": show_v,
            "showFg": show_fg,
            "showT": show_t,
            "showTrail": show_trail,
            "showGrid": show_grid,
        }
    )

    canvas_html = f"""
    <div style="border: 1px solid rgba(128,128,128,0.28); border-radius: 10px; background: #ffffff; padding: 12px; font-family: system-ui, sans-serif;">
      <canvas id="pendulumCanvas" width="640" height="470" style="width: 100%; height: auto; display: block; border-radius: 6px;"></canvas>
      <div style="display: flex; align-items: center; justify-content: space-between; margin-top: 10px; gap: 12px; flex-wrap: nowrap; overflow-x: auto;">
        <div style="display: flex; gap: 6px; flex-shrink: 0;">
          <button id="btnPlay" style="background:#2563eb; color:white; border:none; padding:6px 14px; border-radius:6px; cursor:pointer; font-weight:600; white-space:nowrap;">▶ Play</button>
          <button id="btnPause" style="background:#e5e7eb; color:#111827; border:none; padding:6px 14px; border-radius:6px; cursor:pointer; font-weight:600; white-space:nowrap;">⏸ Pause</button>
          <button id="btnReset" style="background:#e5e7eb; color:#111827; border:none; padding:6px 14px; border-radius:6px; cursor:pointer; font-weight:600; white-space:nowrap;">↺ Reset</button>
        </div>
        <div id="readout" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-variant-numeric: tabular-nums; font-size: 13px; color: #1f2937; font-weight: 600; white-space: nowrap; flex-shrink: 0; text-align: right;">
          t =  0.00 s | θ = +0.0° | ω = +0.00 rad/s
        </div>
      </div>
    </div>

    <script>
      const data = {sim_payload};
      const canvas = document.getElementById("pendulumCanvas");
      const ctx = canvas.getContext("2d");
      const readout = document.getElementById("readout");

      let playing = true;
      let simTime = 0;
      let lastTs = null;
      const trail = [];

      document.getElementById("btnPlay").onclick = () => {{ playing = true; lastTs = null; }};
      document.getElementById("btnPause").onclick = () => {{ playing = false; }};
      document.getElementById("btnReset").onclick = () => {{ simTime = 0; trail.length = 0; lastTs = null; drawFrame(0); }};

      function drawArrow(fromX, fromY, dx, dy, color, label) {{
        const len = Math.hypot(dx, dy);
        if (len < 3) return;
        const toX = fromX + dx;
        const toY = fromY + dy;
        const angle = Math.atan2(dy, dx);
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(fromX, fromY);
        ctx.lineTo(toX, toY);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(toX, toY);
        ctx.lineTo(toX - 9 * Math.cos(angle - Math.PI / 6), toY - 9 * Math.sin(angle - Math.PI / 6));
        ctx.lineTo(toX - 9 * Math.cos(angle + Math.PI / 6), toY - 9 * Math.sin(angle + Math.PI / 6));
        ctx.closePath();
        ctx.fill();

        ctx.font = "bold 13px sans-serif";
        ctx.fillText(label, toX + 6, toY - 4);
      }}

      function getIndexAtTime(t) {{
        const maxT = data.t[data.t.length - 1];
        const wrappedT = t % maxT;
        if (wrappedT < 0.03) trail.length = 0;
        return Math.min(data.t.length - 1, Math.floor((wrappedT / maxT) * (data.t.length - 1)));
      }}

      function drawFrame(idx) {{
        const W = canvas.width;
        const H = canvas.height;
        ctx.clearRect(0, 0, W, H);

        if (data.showGrid) {{
          ctx.strokeStyle = "#f1f5f9";
          ctx.lineWidth = 1;
          for (let x = 0; x <= W; x += 25) {{ ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }}
          for (let y = 0; y <= H; y += 25) {{ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }}
        }}

        const scale = Math.min(260 / Math.max(data.length, 0.5), 220);
        const pivotX = W / 2;
        const pivotY = 120 - data.y_pivot[idx] * scale;

        const theta = data.theta[idx];
        const omega = data.omega[idx];
        const bobX = pivotX + data.length * scale * Math.sin(theta);
        const bobY = pivotY + data.length * scale * Math.cos(theta);

        ctx.setLineDash([5, 5]);
        ctx.strokeStyle = "#94a3b8";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(pivotX, pivotY);
        ctx.lineTo(pivotX, pivotY + data.length * scale * 0.65);
        ctx.stroke();
        ctx.setLineDash([]);

        if (Math.abs(theta) > 0.03) {{
          ctx.strokeStyle = "#3b82f6";
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          const startA = Math.PI / 2;
          const endA = Math.PI / 2 - theta;
          ctx.arc(pivotX, pivotY, 45, Math.min(startA, endA), Math.max(startA, endA));
          ctx.stroke();
          ctx.fillStyle = "#475569";
          ctx.font = "12px sans-serif";
          ctx.fillText(`θ = ${{(theta * 180 / Math.PI).toFixed(1)}}°`, pivotX + 12, pivotY + 62);
        }}

        if (data.showTrail) {{
          trail.push({{ x: bobX, y: bobY }});
          if (trail.length > 90) trail.shift();
          ctx.strokeStyle = "rgba(100, 116, 139, 0.35)";
          ctx.lineWidth = 2;
          ctx.beginPath();
          trail.forEach((p, i) => i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y));
          ctx.stroke();
        }}

        ctx.fillStyle = "#334155";
        ctx.fillRect(pivotX - 18, pivotY - 8, 36, 6);
        ctx.beginPath();
        ctx.arc(pivotX, pivotY, 5, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = "#1e293b";
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.moveTo(pivotX, pivotY);
        ctx.lineTo(bobX, bobY);
        ctx.stroke();

        const radius = Math.min(26, Math.max(13, 12 + data.mass * 3));
        ctx.fillStyle = "#334155";
        ctx.beginPath();
        ctx.arc(bobX, bobY, radius, 0, Math.PI * 2);
        ctx.fill();

        if (data.showFg) {{
          const fgLen = Math.min(75, Math.max(25, data.mass * data.gravity * 18));
          drawArrow(bobX, bobY, 0, fgLen, "#7c3aed", "Fg");
        }}
        if (data.showT) {{
          const tLen = Math.min(85, Math.max(25, data.tension[idx] * 18));
          drawArrow(bobX, bobY, -tLen * Math.sin(theta), -tLen * Math.cos(theta), "#ea580c", "T");
        }}
        if (data.showV) {{
          const v = data.length * omega;
          const vLen = Math.max(-85, Math.min(85, v * 28));
          drawArrow(bobX, bobY, vLen * Math.cos(theta), -vLen * Math.sin(theta), "#16a34a", "V");
        }}

        const degVal = theta * 180 / Math.PI;
        const degSign = degVal >= 0 ? "+" : "-";
        const degAbs = Math.abs(degVal).toFixed(1).padStart(5, " ");

        const wSign = omega >= 0 ? "+" : "-";
        const wAbs = Math.abs(omega).toFixed(2).padStart(4, " ");

        const tStr = data.t[idx].toFixed(2).padStart(5, " ");

        readout.textContent = `t = ${{tStr}} s | θ = ${{degSign}}${{degAbs}}° | ω = ${{wSign}}${{wAbs}} rad/s`;
      }}

      function loop(ts) {{
        if (!lastTs) lastTs = ts;
        const dt = (ts - lastTs) / 1000;
        lastTs = ts;
        if (playing) {{
          simTime += dt * data.speed;
          drawFrame(getIndexAtTime(simTime));
        }}
        requestAnimationFrame(loop);
      }}

      drawFrame(0);
      requestAnimationFrame(loop);
    </script>
    """
    components.html(canvas_html, height=545)

with col_right:
    st.subheader("Rezultāti & Analīze")
    t_num_str = f"{res['t_numerical']:.3f} s" if pd.notna(res["t_numerical"]) else "Slāpēts"
    err_str = f"{res['period_error_pct']:.2f} %" if pd.notna(res["period_error_pct"]) else "—"

    st.markdown(
        f"""
        <div class="metric-box">
          <div class="metric-row"><span>Teorētiskais periods T₀ (lineārs):</span><span class="metric-val">{res['t_analytical']:.3f} s</span></div>
          <div class="metric-row"><span>Skaitliskais periods T (SciPy):</span><span class="metric-val">{t_num_str}</span></div>
          <div class="metric-row"><span>Aproksimācijas kļūda:</span><span class="metric-val">{err_str}</span></div>
          <div class="metric-row"><span>Sākuma kopējā enerģija E:</span><span class="metric-val">{res['total_energy'][0]:.4f} J</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    fig1, ax1 = plt.subplots(figsize=(5, 2.1))
    ax1.plot(res["t"], res["theta_deg"], label="sin θ (precīzs)", color="#1d4ed8", linewidth=1.6)
    if damping == 0 and pivot_amp == 0:
        ax1.plot(res["t"], res["theta_linear_deg"], "--", label="θ (lineārs)", color="#ea580c", linewidth=1.2)
    ax1.set_title("Leņķis θ(t) vs Laiks (s)", fontsize=9.5, fontweight="bold")
    ax1.set_xlabel("Laiks t, s", fontsize=8)
    ax1.set_ylabel("θ, °", fontsize=8)
    ax1.tick_params(labelsize=7.5)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(fontsize=7.5, loc="upper right")
    plt.tight_layout()
    st.pyplot(fig1)

    g_col1, g_col2 = st.columns(2)
    with g_col1:
        fig2, ax2 = plt.subplots(figsize=(3.2, 2.3))
        ax2.plot(res["t"], res["kinetic_energy"], label="Ek", color="#16a34a", linewidth=1.2)
        ax2.plot(res["t"], res["potential_energy"], label="Up", color="#ea580c", linewidth=1.2)
        ax2.plot(res["t"], res["total_energy"], label="E kop.", color="#1e293b", linewidth=1.4)
        ax2.set_title("Enerģija E(t), J", fontsize=8.5, fontweight="bold")
        ax2.set_xlabel("t, s", fontsize=7.5)
        ax2.tick_params(labelsize=7)
        ax2.grid(True, linestyle=":", alpha=0.6)
        ax2.legend(fontsize=6.5)
        plt.tight_layout()
        st.pyplot(fig2)

    with g_col2:
        fig3, ax3 = plt.subplots(figsize=(3.2, 2.3))
        ax3.plot(res["theta_rad"], res["omega"], color="#2563eb", linewidth=1.3)
        ax3.set_title("Fāzu portrets ω(θ)", fontsize=8.5, fontweight="bold")
        ax3.set_xlabel("θ, rad", fontsize=7.5)
        ax3.set_ylabel("ω, rad/s", fontsize=7.5)
        ax3.tick_params(labelsize=7)
        ax3.grid(True, linestyle=":", alpha=0.6)
        plt.tight_layout()
        st.pyplot(fig3)

    if st.button("Saglabāt rezultātus (.png, .csv) mapē results/", width="stretch"):
        os.makedirs("results", exist_ok=True)
        fig1.savefig(os.path.join("results", "angle_vs_time.png"), dpi=300)
        fig2.savefig(os.path.join("results", "energy_vs_time.png"), dpi=300)
        fig3.savefig(os.path.join("results", "phase_portrait.png"), dpi=300)

        out_df = pd.DataFrame(
            {
                "time_s": res["t"],
                "theta_deg": res["theta_deg"],
                "theta_linear_deg": res["theta_linear_deg"],
                "omega_rad_s": res["omega"],
                "kinetic_energy_J": res["kinetic_energy"],
                "potential_energy_J": res["potential_energy"],
                "total_energy_J": res["total_energy"],
                "tension_N": res["tension"],
            }
        )
        out_df.to_csv(os.path.join("results", "simulation_output.csv"), index=False)
        st.success("Faili saglabāti mapē results/!")