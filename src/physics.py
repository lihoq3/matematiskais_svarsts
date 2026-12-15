import numpy as np
from scipy.integrate import solve_ivp


def small_angle_period(length: float, gravity: float) -> float:
    """Mazo svārstību analītiskais periods T0 = 2*pi*sqrt(L/g)"""
    return 2.0 * np.pi * np.sqrt(length / gravity)


def _pendulum_ode(
    t: float,
    state: list,
    gravity: float,
    length: float,
    damping: float,
    pivot_amp: float,
    pivot_period: float,
) -> list:
    """
    Nelineārā svārsta ar berzi un vertikālu uzkārējuma svārstību kustības vienādojums:
    y_p(t) = A_p * cos(Omega * t) -> y_p''(t) = -A_p * Omega^2 * cos(Omega * t)
    theta'' + gamma * theta' + ((g + y_p''(t)) / L) * sin(theta) = 0
    """
    theta, omega = state
    if pivot_amp > 0.0 and pivot_period > 0.0:
        omega_p = 2.0 * np.pi / pivot_period
        a_pivot = -pivot_amp * (omega_p ** 2) * np.cos(omega_p * t)
    else:
        a_pivot = 0.0

    g_eff = gravity + a_pivot
    dtheta_dt = omega
    domega_dt = -damping * omega - (g_eff / length) * np.sin(theta)
    return [dtheta_dt, domega_dt]


def simulate_pendulum(
    length: float,
    gravity: float,
    theta0_deg: float,
    v0_ms: float = 0.0,
    mass_kg: float = 0.1,
    damping: float = 0.0,
    pivot_amp: float = 0.0,
    pivot_period: float = 2.0,
    duration: float = 10.0,
    num_points: int = 800,
) -> dict:
    """svārsta skaitliskā modelēšana un enerģijas, spēku un periodu aprēķināšana"""
    theta0_rad = np.radians(theta0_deg)
    omega0_rad = v0_ms / length
    t_eval = np.linspace(0, duration, num_points)

    sol = solve_ivp(
        fun=_pendulum_ode,
        t_span=(0, duration),
        y0=[theta0_rad, omega0_rad],
        t_eval=t_eval,
        args=(gravity, length, damping, pivot_amp, pivot_period),
        rtol=1e-9,
        atol=1e-9,
    )

    theta = sol.y[0]
    omega = sol.y[1]

    # Piekares punkta koordinātas (ja ir ieslēgta piekares svārstība)
    if pivot_amp > 0.0 and pivot_period > 0.0:
        omega_p = 2.0 * np.pi / pivot_period
        y_pivot = pivot_amp * np.cos(omega_p * t_eval)
        vy_pivot = -pivot_amp * omega_p * np.sin(omega_p * t_eval)
    else:
        y_pivot = np.zeros_like(t_eval)
        vy_pivot = np.zeros_like(t_eval)

    # Lineārā aproksimācija (bez berzes un piekares svārstībām)
    w0 = np.sqrt(gravity / length)
    theta_linear = theta0_rad * np.cos(w0 * t_eval) + (omega0_rad / w0) * np.sin(w0 * t_eval)

    # Enerģijas (J)
    v_rel = length * omega
    kinetic_energy = 0.5 * mass_kg * (v_rel ** 2)
    potential_energy = mass_kg * gravity * length * (1.0 - np.cos(theta))
    total_energy = kinetic_energy + potential_energy

    # Diega stiepes spēks T = m * (g * cos(theta) + L * omega^2)
    tension = mass_kg * (gravity * np.cos(theta) + length * (omega ** 2))

    # Skaitliskais periods pēc nulles šķērsošanas
    zero_crossings = np.where(np.diff(np.sign(theta)))[0]
    if len(zero_crossings) >= 3:
        t_cross = t_eval[zero_crossings]
        measured_period = 2.0 * np.mean(np.diff(t_cross))
    else:
        measured_period = np.nan

    t_analytical = small_angle_period(length, gravity)
    rel_error_pct = (
        abs(measured_period - t_analytical) / measured_period * 100.0
        if not np.isnan(measured_period)
        else np.nan
    )

    return {
        "t": t_eval,
        "theta_rad": theta,
        "theta_deg": np.degrees(theta),
        "theta_linear_deg": np.degrees(theta_linear),
        "omega": omega,
        "y_pivot": y_pivot,
        "vy_pivot": vy_pivot,
        "kinetic_energy": kinetic_energy,
        "potential_energy": potential_energy,
        "total_energy": total_energy,
        "tension": tension,
        "t_analytical": t_analytical,
        "t_numerical": measured_period,
        "period_error_pct": rel_error_pct,
    }