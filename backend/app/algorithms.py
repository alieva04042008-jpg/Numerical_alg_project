import random
import math
import numpy as np


MAP_MIN = 5
MAP_MAX = 30


def generate_point(minv=MAP_MIN, maxv=MAP_MAX):
    x = random.randint(minv, maxv)
    y = random.randint(minv, maxv)

    return {
        "x": x,
        "y": y
    }


def generate_satellites(n=6):
    satellites = []

    for i in range(n):
        point = generate_point()

        satellite = {
            "id": "St-" + str(i + 1),
            "x": point["x"],
            "y": point["y"]
        }

        satellites.append(satellite)

    return satellites


def generate_path(start_point, steps=6):
    path = [start_point.copy()]

    current_x = start_point["x"]
    current_y = start_point["y"]

    for i in range(steps - 1):
        move_x = random.randint(-5, 5)
        move_y = random.randint(-5, 5)

        current_x = current_x + move_x
        current_y = current_y + move_y

        current_x = max(MAP_MIN, min(MAP_MAX, current_x))
        current_y = max(MAP_MIN, min(MAP_MAX, current_y))

        point = {
            "x": current_x,
            "y": current_y
        }

        path.append(point)

    return path


def calculate_distances(satellites, spaceship, noise_level=0.0):
    distances = []

    for satellite in satellites:
        dx = spaceship["x"] - satellite["x"]
        dy = spaceship["y"] - satellite["y"]

        true_distance = math.sqrt(dx ** 2 + dy ** 2)

        noise = random.uniform(-noise_level, noise_level)
        measured_distance = true_distance + noise

        if measured_distance < 0:
            measured_distance = 0

        distances.append(measured_distance)

    return distances


def least_sq_position(satellites, distances):
    satellite_0 = satellites[0]

    x0 = satellite_0["x"]
    y0 = satellite_0["y"]
    d0 = distances[0]

    A = []
    b = []

    for i in range(1, len(satellites)):
        satellite = satellites[i]

        xi = satellite["x"]
        yi = satellite["y"]
        di = distances[i]

        A.append([
            2 * (x0 - xi),
            2 * (y0 - yi)
        ])

        b.append(
            di ** 2
            - d0 ** 2
            - xi ** 2
            + x0 ** 2
            - yi ** 2
            + y0 ** 2
        )

    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float).flatten()

    result = np.linalg.lstsq(A, b, rcond=None)[0]

    x = float(result[0])
    y = float(result[1])

    x = max(MAP_MIN, min(MAP_MAX, x))
    y = max(MAP_MIN, min(MAP_MAX, y))

    return {
        "x": x,
        "y": y
    }


def error_function(guess, satellites, distances):
    total_error = 0

    for i in range(len(satellites)):
        satellite = satellites[i]

        dx = guess["x"] - satellite["x"]
        dy = guess["y"] - satellite["y"]

        predicted_distance = math.sqrt(dx ** 2 + dy ** 2)

        difference = predicted_distance - distances[i]

        total_error += difference ** 2

    return total_error


def gradient(guess, satellites, distances):
    grad_x = 0
    grad_y = 0

    for i in range(len(satellites)):
        satellite = satellites[i]

        dx = guess["x"] - satellite["x"]
        dy = guess["y"] - satellite["y"]

        predicted_distance = math.sqrt(dx ** 2 + dy ** 2)

        if predicted_distance < 0.000001:
            continue

        difference = predicted_distance - distances[i]

        grad_x += 2 * difference * dx / predicted_distance
        grad_y += 2 * difference * dy / predicted_distance

    return {
        "x": grad_x,
        "y": grad_y
    }


def gradient_descent_position(
    satellites,
    distances,
    alpha=0.005,
    max_iterations=700,
    start_guess=None
):
    if start_guess is None:
        guess = generate_point()
    else:
        guess = {
            "x": float(start_guess["x"]),
            "y": float(start_guess["y"])
        }

    path = []

    previous_error = None

    for i in range(max_iterations):
        current_error = error_function(guess, satellites, distances)

        path.append({
            "x": float(guess["x"]),
            "y": float(guess["y"]),
            "error": float(current_error)
        })

        grad = gradient(guess, satellites, distances)

        new_guess = {
            "x": guess["x"] - alpha * grad["x"],
            "y": guess["y"] - alpha * grad["y"]
        }

        new_guess["x"] = max(MAP_MIN, min(MAP_MAX, new_guess["x"]))
        new_guess["y"] = max(MAP_MIN, min(MAP_MAX, new_guess["y"]))

        new_error = error_function(new_guess, satellites, distances)

        if previous_error is not None:
            if abs(previous_error - new_error) < 0.0000001:
                guess = new_guess
                break

        guess = new_guess
        previous_error = new_error

    final_error = error_function(guess, satellites, distances)

    path.append({
        "x": float(guess["x"]),
        "y": float(guess["y"]),
        "error": float(final_error)
    })

    return {
        "position": {
            "x": float(guess["x"]),
            "y": float(guess["y"])
        },
        "error": float(final_error),
        "alpha": alpha,
        "iterations": len(path),
        "path": path
    }


def find_best_gradient_descent(satellites, distances):
    alpha_values = [
        0.0005,
        0.001,
        0.002,
        0.003,
        0.005,
        0.008,
        0.01
    ]

    start_guesses = [
        {"x": MAP_MIN, "y": MAP_MIN},
        {"x": MAP_MIN, "y": MAP_MAX},
        {"x": MAP_MAX, "y": MAP_MIN},
        {"x": MAP_MAX, "y": MAP_MAX},
        {"x": (MAP_MIN + MAP_MAX) / 2, "y": (MAP_MIN + MAP_MAX) / 2},
        generate_point(),
        generate_point()
    ]

    best_result = None

    for start_guess in start_guesses:
        for alpha in alpha_values:
            result = gradient_descent_position(
                satellites,
                distances,
                alpha=alpha,
                max_iterations=700,
                start_guess=start_guess
            )

            if best_result is None or result["error"] < best_result["error"]:
                best_result = result

    return best_result


def natural_cubic_spline_coefficients(t_values, values):
    n = len(values) - 1

    a = values[:]

    h = []

    for i in range(n):
        h.append(t_values[i + 1] - t_values[i])

    A = np.zeros((n + 1, n + 1))
    rhs = np.zeros(n + 1)

    A[0][0] = 1
    A[n][n] = 1

    for i in range(1, n):
        A[i][i - 1] = h[i - 1]
        A[i][i] = 2 * (h[i - 1] + h[i])
        A[i][i + 1] = h[i]

        rhs[i] = 3 * (
            (a[i + 1] - a[i]) / h[i]
            - (a[i] - a[i - 1]) / h[i - 1]
        )

    c = np.linalg.solve(A, rhs)

    b = [0] * n
    d = [0] * n

    for j in range(n):
        b[j] = (
            (a[j + 1] - a[j]) / h[j]
            - h[j] * (2 * c[j] + c[j + 1]) / 3
        )

        d[j] = (c[j + 1] - c[j]) / (3 * h[j])

    return {
        "a": a,
        "b": b,
        "c": c.tolist(),
        "d": d,
        "t": t_values
    }


def evaluate_spline(coefficients, t):
    t_values = coefficients["t"]
    n = len(t_values) - 1

    interval = n - 1

    for i in range(n):
        if t_values[i] <= t <= t_values[i + 1]:
            interval = i
            break

    dx = t - t_values[interval]

    value = (
        coefficients["a"][interval]
        + coefficients["b"][interval] * dx
        + coefficients["c"][interval] * dx ** 2
        + coefficients["d"][interval] * dx ** 3
    )

    return value


def natural_cubic_spline_path(points, samples=150):
    t_values = []

    for i in range(len(points)):
        t_values.append(i)

    x_values = []
    y_values = []

    for point in points:
        x_values.append(point["x"])
        y_values.append(point["y"])

    spline_x = natural_cubic_spline_coefficients(t_values, x_values)
    spline_y = natural_cubic_spline_coefficients(t_values, y_values)

    result = []

    start_t = 0
    end_t = len(points) - 1

    for i in range(samples):
        t = start_t + (end_t - start_t) * i / (samples - 1)

        x = evaluate_spline(spline_x, t)
        y = evaluate_spline(spline_y, t)

        result.append({
            "x": float(x),
            "y": float(y)
        })

    return result


def point_distance(point1, point2):
    dx = point1["x"] - point2["x"]
    dy = point1["y"] - point2["y"]

    return math.sqrt(dx ** 2 + dy ** 2)


if __name__ == "__main__":
    random.seed(7)

    satellites = generate_satellites()
    spaceship = generate_point()
    distances = calculate_distances(satellites, spaceship, noise_level=0.2)
    path = generate_path(spaceship, steps=6)

    ls = least_sq_position(satellites, distances)
    gd = find_best_gradient_descent(satellites, distances)
    spline = natural_cubic_spline_path(path)

    print("Satellites:")
    print(satellites)

    print("Spaceship:")
    print(spaceship)

    print("Distances:")
    print(distances)

    print("Least Squares:")
    print(ls)

    print("Gradient Descent:")
    print(gd)

    print("Spline first 5:")
    print(spline[:5])