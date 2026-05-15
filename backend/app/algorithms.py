import random
import math
import numpy as np

def generate_point(minv = 5, maxv = 30):
    x = random.randint(minv, maxv)
    y = random.randint(minv, maxv)
    
    return {"x": x, "y": y}

def generate_satellites(n = 5):
    satellites = []
    for i in range(n):
        point = generate_point()
        satellite = {"id": "St-" + str(i+1), "x": point["x"], "y": point["y"]}
        
        satellites.append(satellite)
    return satellites

def calculyator_distances(satellites, spaceship):
    distances = []
    for satellite in satellites:
        dx = spaceship["x"] - satellite["x"]
        dy = spaceship["y"] - satellite["y"]
        
        distance = math.sqrt(dx**2 + dy**2)
        distances.append(distance)
        
    return distances

   
def generate_path(start_point, steps = 6):
    path = [start_point] 
    current_x = start_point["x"]
    current_y = start_point["y"]
    
    for i in range(steps - 1):
        move_x = random.randint(-5, 5)
        move_y = random.randint(-5, 5)
        
        current_x = current_x + move_x
        current_y = current_y + move_y
        
        current_x = max(5, min(30, current_x))
        current_y = max(5, min(30, current_y))
        
        point = {"x" : current_x, "y": current_y}
        path.append(point)
        
    return path


def least_sq_position(satellites, distances):
    satellite_uno = satellites[0]
    
    x0 = satellite_uno["x"]
    y0 = satellite_uno["y"]
    d0 = distances[0]
    
    A = []
    b = []
    
    for i in range(1, len(satellites)):
        satellite = satellites[i]
        
        xi = satellite["x"]
        yi = satellite["y"]
        di = distances[i]
        
        A.append([2* (x0 - xi), 2*(y0 - yi)])
        b.append([di ** 2 - d0 ** 2 - xi** 2 +x0 ** 2 -yi ** 2 + y0 ** 2])
    
    A = np.array(A)
    b = np.array(b).flatten()
    
    result = np.linalg.lstsq(A, b, rcond = None)[0]
    
    return {"x": float(result[0]), "y": float(result[1])}


def error_function(point, satellites, distances):
    total_error = 0
    
    for i in range(len(satellites)):
        satellite = satellites[i]
        
        dx = point["x"] - satellite["x"]
        dy = point["y"] - satellite["y"]
        
        predicted_distance = math.sqrt(dx ** 2 + dy ** 2)
        
        difference = predicted_distance - distances[i]
        
        total_error += difference ** 2
        
    return total_error


def gradient(point, satellites, distances):
    grad_x = 0
    grad_y = 0
    
    for i in range(len(satellites)):
        satellite = satellites[i]
        
        dx = point["x"] - satellite["x"]
        dy = point["y"] - satellite["y"]
        
        predicted_distance = math.sqrt(dx ** 2 + dy ** 2)
        
        if predicted_distance == 0:
            continue
        
        difference = predicted_distance - distances[i]
        
        grad_x += 2 * difference * dx / predicted_distance
        grad_y += 2 * difference * dy / predicted_distance
        
    return {"x": grad_x, "y": grad_y}


def gradient_descent_position(satellites, distances, alpha=0.03, max_iterations=100):
    guess = generate_point()

    path = []

    for i in range(max_iterations):
        current_error = error_function(guess, satellites, distances)

        path.append({
            "x": float(guess["x"]),
            "y": float(guess["y"]),
            "error": float(current_error)
        })

        grad = gradient(guess, satellites, distances)

        guess["x"] = guess["x"] - alpha * grad["x"]
        guess["y"] = guess["y"] - alpha * grad["y"]

        guess["x"] = max(5, min(30, guess["x"]))
        guess["y"] = max(5, min(30, guess["y"]))

    final_error = error_function(guess, satellites, distances)

    return {
        "alpha": alpha,
        "position": {
            "x": float(guess["x"]),
            "y": float(guess["y"])
        },
        "error": float(final_error),
        "path": path
    }


def find_best_gradient_descent(satellites, distances):
    alpha_values = [0.001, 0.005, 0.01, 0.03, 0.05, 0.08, 0.1]

    best_result = None

    for alpha in alpha_values:
        result = gradient_descent_position(
            satellites,
            distances,
            alpha=alpha,
            max_iterations=100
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

    alpha = [0] * (n + 1)

    for i in range(1, n):
        alpha[i] = (
            (3 / h[i]) * (a[i + 1] - a[i])
            - (3 / h[i - 1]) * (a[i] - a[i - 1])
        )

    l = [0] * (n + 1)
    mu = [0] * (n + 1)
    z = [0] * (n + 1)

    c = [0] * (n + 1)
    b = [0] * n
    d = [0] * n

    l[0] = 1
    mu[0] = 0
    z[0] = 0

    for i in range(1, n):
        l[i] = 2 * (t_values[i + 1] - t_values[i - 1]) - h[i - 1] * mu[i - 1]
        mu[i] = h[i] / l[i]
        z[i] = (alpha[i] - h[i - 1] * z[i - 1]) / l[i]

    l[n] = 1
    z[n] = 0
    c[n] = 0

    for j in range(n - 1, -1, -1):
        c[j] = z[j] - mu[j] * c[j + 1]
        b[j] = (
            (a[j + 1] - a[j]) / h[j]
            - h[j] * (c[j + 1] + 2 * c[j]) / 3
        )
        d[j] = (c[j + 1] - c[j]) / (3 * h[j])

    return {
        "a": a,
        "b": b,
        "c": c,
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


def natural_cubic_spline_path(points, samples=100):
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
    satellites = generate_satellites()
    spaceship = generate_point()
    distances = calculyator_distances(satellites, spaceship)
    path = generate_path(spaceship, steps=6)

    ls_position = least_sq_position(satellites, distances)
    gd_result = find_best_gradient_descent(satellites, distances)
    spline_path = natural_cubic_spline_path(path)

    print("Satellites:")
    print(satellites)

    print("Spaceship:")
    print(spaceship)

    print("Distances:")
    print(distances)

    print("Least Squares:")
    print(ls_position)

    print("Gradient Descent:")
    print(gd_result)

    print("Spline path first 5 points:")
    print(spline_path[:5])