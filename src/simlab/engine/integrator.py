"""4th-order Runge-Kutta ODE integrator with vector math helpers.

Implements a classic RK4 single-step integrator operating on plain Python
lists (no numpy dependency). The state vector is a list of floats, and
all vector operations use list comprehensions.

The RK4 method has O(h^4) local truncation error, meaning the error per
step scales as the 4th power of the timestep. For a system of N ODEs,
each step requires 4 evaluations of the derivative function.

Usage:
    from simlab.engine.integrator import rk4_step

    def derivatives(t, y, params):
        return [-y[0]]  # exponential decay

    y_new = rk4_step(derivatives, t=0.0, y=[1.0], dt=0.001, params=None)
"""

from __future__ import annotations

from typing import Any, Callable


def vadd(a: list[float], b: list[float]) -> list[float]:
    """Element-wise addition of two vectors.

    Args:
        a: First vector.
        b: Second vector (must be same length as a).

    Returns:
        New list with a[i] + b[i] for each element.
    """
    return [a[i] + b[i] for i in range(len(a))]


def vscale(v: list[float], s: float) -> list[float]:
    """Scalar multiplication of a vector.

    Args:
        v: Input vector.
        s: Scalar multiplier.

    Returns:
        New list with v[i] * s for each element.
    """
    return [v[i] * s for i in range(len(v))]


def vzero(n: int) -> list[float]:
    """Create a zero vector of length n.

    Args:
        n: Number of elements.

    Returns:
        List of n zeros.
    """
    return [0.0] * n


def rk4_step(
    f: Callable[[float, list[float], Any], list[float]],
    t: float,
    y: list[float],
    dt: float,
    params: Any,
) -> list[float]:
    """Perform a single 4th-order Runge-Kutta integration step.

    Advances the state vector y from time t to time t+dt using the
    classic RK4 method. The derivative function f is evaluated 4 times
    per step to achieve O(h^4) local truncation error.

    The RK4 formula:
        k1 = f(t,         y)
        k2 = f(t + dt/2,  y + dt/2 * k1)
        k3 = f(t + dt/2,  y + dt/2 * k2)
        k4 = f(t + dt,    y + dt * k3)
        y_new = y + dt/6 * (k1 + 2*k2 + 2*k3 + k4)

    This method is:
        - 4th order accurate: error ~ O(dt^4) per step, O(dt^4) globally
        - Explicit: no iteration or matrix inversion required
        - Self-starting: no history of previous steps needed
        - Conditionally stable: requires dt small enough for the system

    Args:
        f: Derivative function f(t, y, params) -> dy/dt.
            Must return a list of the same length as y.
        t: Current time.
        y: Current state vector (list of floats).
        dt: Timestep size.
        params: Additional parameters passed through to f.
            Type is Any so it works with ReactorParams or any other object.

    Returns:
        Updated state vector at time t + dt.
    """
    k1 = f(t, y, params)
    k2 = f(t + dt / 2, vadd(y, vscale(k1, dt / 2)), params)
    k3 = f(t + dt / 2, vadd(y, vscale(k2, dt / 2)), params)
    k4 = f(t + dt, vadd(y, vscale(k3, dt)), params)

    return [
        y[i] + dt / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i])
        for i in range(len(y))
    ]


if __name__ == "__main__":
    import math

    # Test: exponential decay  dy/dt = -y,  y(0) = 1.0
    # Analytical solution: y(t) = exp(-t)

    def decay(_t: float, y: list[float], _params: Any) -> list[float]:
        """Simple exponential decay: dy/dt = -y."""
        return [-y[0]]

    # Run 1000 steps of dt=0.001 to reach t=1.0
    y = [1.0]
    t = 0.0
    dt = 0.001
    n_steps = 1000

    for _ in range(n_steps):
        y = rk4_step(decay, t, y, dt, None)
        t += dt

    exact = math.exp(-1.0)
    error = abs(y[0] - exact)

    print(f"Exponential decay test (dy/dt = -y):")
    print(f"  Steps: {n_steps}, dt: {dt}, final t: {t:.3f}")
    print(f"  RK4 result:  {y[0]:.15f}")
    print(f"  Exact (e^-1): {exact:.15f}")
    print(f"  Error:        {error:.2e}")
    print(f"  Error < 1e-12: {'PASS' if error < 1e-12 else 'FAIL'}")
