import React, { useState } from "react";

const API_URL = "http://127.0.0.1:8000";
const MAP_MIN = 5;
const MAP_MAX = 30;

function mapX(x) {
  return x;
}

function mapY(y) {
  return MAP_MAX + MAP_MIN - y;
}

function formatPoint(point) {
  if (!point) return "Hidden";
  return `(${point.x.toFixed(2)}, ${point.y.toFixed(2)})`;
}

function App() {
  const [gameId, setGameId] = useState(null);
  const [satellites, setSatellites] = useState([]);
  const [distances, setDistances] = useState([]);

  const [leastSquares, setLeastSquares] = useState(null);
  const [gradientDescent, setGradientDescent] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [trueSpaceship, setTrueSpaceship] = useState(null);

  const [travelSteps, setTravelSteps] = useState(4);
  const [pathData, setPathData] = useState(null);
  const [splineData, setSplineData] = useState(null);

  const [status, setStatus] = useState("Click New Mission to start.");
  const [loading, setLoading] = useState(false);

  async function createNewGame() {
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/new`, {
        method: "POST",
      });

      const data = await response.json();

      setGameId(data.game_id);
      setSatellites(data.satellites);
      setDistances(data.distances);

      setLeastSquares(null);
      setGradientDescent(null);
      setComparison(null);
      setTrueSpaceship(null);
      setPathData(null);
      setSplineData(null);

      setStatus("New mission created. Spaceship is hidden.");
    } catch (error) {
      setStatus("Error: cannot create new mission.");
      console.error(error);
    }

    setLoading(false);
  }

  async function runLeastSquares() {
    if (!gameId) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/${gameId}/least-squares`, {
        method: "POST",
      });

      const data = await response.json();

      setLeastSquares(data.position);
      setStatus("Least Squares calculated the estimated spaceship position.");
    } catch (error) {
      setStatus("Error: Least Squares failed.");
      console.error(error);
    }

    setLoading(false);
  }

  async function runGradientDescent() {
    if (!gameId) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/${gameId}/gradient-descent`, {
        method: "POST",
      });

      const data = await response.json();

      setGradientDescent(data);
      setStatus(`Gradient Descent finished. Best alpha = ${data.alpha}`);
    } catch (error) {
      setStatus("Error: Gradient Descent failed.");
      console.error(error);
    }

    setLoading(false);
  }

  async function compareAlgorithms() {
    if (!gameId) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/${gameId}/compare`);
      const data = await response.json();

      setComparison(data);
      setStatus("Algorithms compared without revealing the true spaceship.");
    } catch (error) {
      setStatus("Error: run both algorithms first.");
      console.error(error);
    }

    setLoading(false);
  }

  async function revealSpaceship() {
    if (!gameId) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/${gameId}/reveal`);
      const data = await response.json();

      setTrueSpaceship(data);
      setStatus("True spaceship position revealed.");
    } catch (error) {
      setStatus("Error: reveal failed.");
      console.error(error);
    }

    setLoading(false);
  }

  async function getPath() {
    if (!gameId) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/${gameId}/path?steps=${travelSteps}`);
      const data = await response.json();

      setPathData(data);
      setStatus(`Spaceship travel path loaded with ${travelSteps} points.`);
    } catch (error) {
      setStatus("Error: path failed.");
      console.error(error);
    }

    setLoading(false);
  }

  async function getSpline() {
    if (!gameId) return;

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/game/${gameId}/spline?steps=${travelSteps}`);
      const data = await response.json();

      setSplineData(data);
      setStatus("Natural Cubic Spline path created.");
    } catch (error) {
      setStatus("Error: spline failed.");
      console.error(error);
    }

    setLoading(false);
  }

  return (
    <div className="page">
      <header className="header">
        <div>
          <h1>🚀 Space Navigation Lab</h1>
          <p>Find the hidden spaceship using numerical algorithms.</p>
        </div>

        <button className="main-button" onClick={createNewGame} disabled={loading}>
          New Mission
        </button>
      </header>

      <main className="layout">
        <section className="map-card">
          <h2>Space Map</h2>

          <div className="map-wrapper">
            <svg
              className="space-map"
              viewBox={`${MAP_MIN - 3} ${MAP_MIN - 3} ${MAP_MAX - MAP_MIN + 6} ${MAP_MAX - MAP_MIN + 6}`}
            >
              <rect
                x={MAP_MIN}
                y={MAP_MIN}
                width={MAP_MAX - MAP_MIN}
                height={MAP_MAX - MAP_MIN}
                fill="rgba(255,255,255,0.03)"
                stroke="rgba(255,255,255,0.35)"
                strokeWidth="0.2"
              />

              {Array.from({ length: 80 }).map((_, index) => (
                <circle
                  key={index}
                  cx={MAP_MIN + ((index * 7) % 25)}
                  cy={MAP_MIN + ((index * 11) % 25)}
                  r="0.08"
                  fill="white"
                  opacity="0.5"
                />
              ))}

              {satellites.map((satellite, index) => (
                <g key={satellite.id}>
                  <circle
                    cx={mapX(satellite.x)}
                    cy={mapY(satellite.y)}
                    r={distances[index]}
                    fill="none"
                    stroke="rgba(56,189,248,0.25)"
                    strokeWidth="0.15"
                    strokeDasharray="0.5 0.5"
                  />

                  <circle
                    cx={mapX(satellite.x)}
                    cy={mapY(satellite.y)}
                    r="0.55"
                    fill="#38bdf8"
                    stroke="white"
                    strokeWidth="0.15"
                  />

                  <text
                    x={mapX(satellite.x) + 0.7}
                    y={mapY(satellite.y) - 0.7}
                    fontSize="1.1"
                    fill="white"
                    className="svg-label"
                  >
                    {satellite.id} ({satellite.x}, {satellite.y})
                  </text>
                </g>
              ))}

              {!leastSquares && !gradientDescent && !trueSpaceship && gameId && (
                <g>
                  <circle
                    cx="17.5"
                    cy="17.5"
                    r="1.6"
                    fill="rgba(250,204,21,0.15)"
                    stroke="#fde047"
                    strokeWidth="0.2"
                  />

                  <text
                    x="16.7"
                    y="18.1"
                    fontSize="2.5"
                    fill="#fde047"
                    fontWeight="bold"
                  >
                    ?
                  </text>
                </g>
              )}

              {leastSquares && (
                <g>
                  <circle
                    cx={mapX(leastSquares.x)}
                    cy={mapY(leastSquares.y)}
                    r="0.6"
                    fill="#22c55e"
                    stroke="white"
                    strokeWidth="0.15"
                  />

                  <text
                    x={mapX(leastSquares.x) + 0.7}
                    y={mapY(leastSquares.y) - 0.7}
                    fontSize="1.1"
                    fill="white"
                    className="svg-label"
                  >
                    LS {formatPoint(leastSquares)}
                  </text>
                </g>
              )}

              {gradientDescent &&
                gradientDescent.path &&
                gradientDescent.path.map((point, index) => (
                  <circle
                    key={index}
                    cx={mapX(point.x)}
                    cy={mapY(point.y)}
                    r="0.18"
                    fill="#f472b6"
                    opacity="0.45"
                  />
                ))}

              {gradientDescent && gradientDescent.position && (
                <g>
                  <circle
                    cx={mapX(gradientDescent.position.x)}
                    cy={mapY(gradientDescent.position.y)}
                    r="0.65"
                    fill="#ec4899"
                    stroke="white"
                    strokeWidth="0.15"
                  />

                  <text
                    x={mapX(gradientDescent.position.x) + 0.7}
                    y={mapY(gradientDescent.position.y) + 1.2}
                    fontSize="1.1"
                    fill="white"
                    className="svg-label"
                  >
                    GD {formatPoint(gradientDescent.position)}
                  </text>
                </g>
              )}

              {pathData &&
                pathData.path &&
                pathData.path.map((point, index) => (
                  <g key={index}>
                    <circle
                      cx={mapX(point.x)}
                      cy={mapY(point.y)}
                      r="0.45"
                      fill="#facc15"
                      stroke="white"
                      strokeWidth="0.12"
                    />

                    <text
                      x={mapX(point.x) + 0.5}
                      y={mapY(point.y) + 0.5}
                      fontSize="0.9"
                      fill="white"
                    >
                      P{index}
                    </text>
                  </g>
                ))}

              {splineData && splineData.spline_path && (
                <polyline
                  points={splineData.spline_path
                    .map((point) => `${mapX(point.x)},${mapY(point.y)}`)
                    .join(" ")}
                  fill="none"
                  stroke="#4ade80"
                  strokeWidth="0.35"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="spline-line"
                />
              )}

              {trueSpaceship && trueSpaceship.spaceship && (
                <g>
                  <circle
                    cx={mapX(trueSpaceship.spaceship.x)}
                    cy={mapY(trueSpaceship.spaceship.y)}
                    r="0.8"
                    fill="white"
                    stroke="#fde047"
                    strokeWidth="0.25"
                  />

                  <text
                    x={mapX(trueSpaceship.spaceship.x) + 0.8}
                    y={mapY(trueSpaceship.spaceship.y) - 0.8}
                    fontSize="1.1"
                    fill="white"
                    className="svg-label"
                  >
                    TRUE {formatPoint(trueSpaceship.spaceship)}
                  </text>
                </g>
              )}
            </svg>
          </div>
        </section>

        <section className="panel">
          <div className="card">
            <h2>Mission Status</h2>
            <p>{status}</p>

            {gameId && (
              <p className="small">
                Game ID: <span>{gameId}</span>
              </p>
            )}
          </div>

          <div className="card">
            <h2>Mission 1: Least Squares</h2>

            <div className="formula">
              (x − xᵢ)² + (y − yᵢ)² = dᵢ²
            </div>

            <div className="formula green">
              AᵀA c = Aᵀb
            </div>

            <button onClick={runLeastSquares} disabled={!gameId || loading}>
              Calculate Least Squares
            </button>
          </div>

          <div className="card">
            <h2>Mission 2: Gradient Descent</h2>

            <div className="formula pink">
              pₙ₊₁ = pₙ − α∇E(pₙ)
            </div>

            <p>Backend tests several α values and chooses the best stable one.</p>

            {gradientDescent && (
              <p>
                Best α: <b>{gradientDescent.alpha}</b>
              </p>
            )}

            <button onClick={runGradientDescent} disabled={!gameId || loading}>
              Animate Gradient Descent
            </button>

            <button
              onClick={compareAlgorithms}
              disabled={!leastSquares || !gradientDescent || loading}
            >
              Compare LS vs GD
            </button>

            <button
              onClick={revealSpaceship}
              disabled={!leastSquares || !gradientDescent || loading}
            >
              Reveal True Location
            </button>
          </div>

          <div className="card">
            <h2>Mission 3: Natural Cubic Spline</h2>

            <div className="formula green">
              S''(t₀) = 0, S''(tₙ) = 0
            </div>

            <p>How many points should the spaceship travel?</p>

            <div className="steps">
              <button
                className={travelSteps === 4 ? "selected" : ""}
                onClick={() => setTravelSteps(4)}
              >
                4 points
              </button>

              <button
                className={travelSteps === 6 ? "selected" : ""}
                onClick={() => setTravelSteps(6)}
              >
                6 points
              </button>
            </div>

            <button onClick={getPath} disabled={!gameId || loading}>
              Show Travel Points
            </button>

            <button onClick={getSpline} disabled={!gameId || loading}>
              Animate Spline
            </button>
          </div>
        </section>
      </main>

      <section className="bottom">
        <div className="result-card">
          <h3>Least Squares Position</h3>
          <p>{leastSquares ? formatPoint(leastSquares) : "Not calculated"}</p>
        </div>

        <div className="result-card">
          <h3>Gradient Descent Position</h3>
          <p>
            {gradientDescent
              ? formatPoint(gradientDescent.position)
              : "Not calculated"}
          </p>
        </div>

        <div className="result-card">
          <h3>Comparison</h3>
          <p>
            {comparison
              ? `Difference: ${comparison.difference_between_algorithms.toFixed(4)}`
              : "Run both algorithms first"}
          </p>
        </div>

        <div className="result-card">
          <h3>True Spaceship Point</h3>
          <p>
            {trueSpaceship && trueSpaceship.spaceship
              ? formatPoint(trueSpaceship.spaceship)
              : "Hidden"}
          </p>
        </div>
      </section>
    </div>
  );
}

export default App;