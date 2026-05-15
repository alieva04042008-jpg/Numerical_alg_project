import uuid

from fastapi import APIRouter, HTTPException

from app.algorithms import (
    generate_satellites,
    generate_point,
    calculate_distances,
    generate_path,
    least_sq_position,
    find_best_gradient_descent,
    natural_cubic_spline_path,
    point_distance
)

from app.game_state import games
from app.schemas import nuevogameresponse


router = APIRouter()


@router.post("/game/new", response_model=nuevogameresponse)
def create_new_game():
    game_id = str(uuid.uuid4())

    satellites = generate_satellites()
    spaceship = generate_point()

    distances = calculate_distances(
        satellites,
        spaceship,
        noise_level=0.2
    )

    path = generate_path(spaceship, steps=6)

    games[game_id] = {
        "satellites": satellites,
        "spaceship": spaceship,
        "distances": distances,
        "path": path
    }

    return {
        "game_id": game_id,
        "satellites": satellites,
        "distances": distances
    }


@router.post("/game/{game_id}/least-squares")
def run_least_squares(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]

    satellites = game["satellites"]
    distances = game["distances"]

    ls_position = least_sq_position(satellites, distances)

    game["least_squares"] = ls_position

    return {
        "method": "least_squares",
        "position": ls_position
    }


@router.post("/game/{game_id}/gradient-descent")
def run_gradient_descent(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]

    satellites = game["satellites"]
    distances = game["distances"]

    gd_result = find_best_gradient_descent(satellites, distances)

    game["gradient_descent"] = gd_result

    return {
        "method": "gradient_descent",
        "alpha": gd_result["alpha"],
        "position": gd_result["position"],
        "error": gd_result["error"],
        "iterations": gd_result["iterations"],
        "path": gd_result["path"]
    }


@router.get("/game/{game_id}/compare")
def compare_algorithms(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]

    if "least_squares" not in game:
        raise HTTPException(status_code=400, detail="Run Least Squares first")

    if "gradient_descent" not in game:
        raise HTTPException(status_code=400, detail="Run Gradient Descent first")

    ls_position = game["least_squares"]
    gd_position = game["gradient_descent"]["position"]

    difference = point_distance(ls_position, gd_position)

    return {
        "least_squares": ls_position,
        "gradient_descent": gd_position,
        "difference_between_algorithms": difference
    }


@router.get("/game/{game_id}/reveal")
def reveal_true_spaceship(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    game = games[game_id]

    spaceship = game["spaceship"]

    result = {
        "spaceship": spaceship
    }

    if "least_squares" in game:
        result["least_squares_error"] = point_distance(
            game["least_squares"],
            spaceship
        )

    if "gradient_descent" in game:
        result["gradient_descent_error"] = point_distance(
            game["gradient_descent"]["position"],
            spaceship
        )

    return result


@router.get("/game/{game_id}/path")
def get_real_path(game_id: str, steps: int = 6):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    if steps not in [4, 6]:
        raise HTTPException(status_code=400, detail="Steps must be 4 or 6")

    game = games[game_id]

    path = game["path"][:steps]

    return {
        "steps": steps,
        "path": path
    }


@router.get("/game/{game_id}/spline")
def get_spline_path(game_id: str, steps: int = 6):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")

    if steps not in [4, 6]:
        raise HTTPException(status_code=400, detail="Steps must be 4 or 6")

    game = games[game_id]

    path = game["path"][:steps].copy()

    if "least_squares" in game:
        path[0] = game["least_squares"]

    spline_path = natural_cubic_spline_path(path, samples=150)

    return {
        "steps": steps,
        "control_points": path,
        "spline_path": spline_path
    }