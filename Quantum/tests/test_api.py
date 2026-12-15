from fastapi.testclient import TestClient
from web.backend.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_returns_numeric_parameters_and_report():
    response = client.post(
        "/api/analyze",
        json={"Ej": 15.0, "Ec": 0.25, "f_r": 6.1, "g": 0.05},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["params"]["f01"] > 0
    assert data["params"]["alpha"] < 0
    assert data["params"]["ej_ec"] == data["params"]["Ej/Ec"]
    assert isinstance(data["validation_report"]["overall_passed"], bool)


def test_simulate_measurement_and_statevector_modes():
    base = {"Ej": 15.0, "Ec": 0.25, "shots": 64}
    measurement = client.post("/api/simulate", json={**base, "mode": "measurement"})
    assert measurement.status_code == 200
    data = measurement.json()
    assert data["mode"] == "measurement"
    assert sum(data["counts"].values()) == 64
    assert data["hamiltonian_model"]["f01"] > 0

    statevector = client.post(
        "/api/simulate", json={"Ej": 15.0, "Ec": 0.25, "mode": "statevector"}
    )
    assert statevector.status_code == 200
    state = statevector.json()
    assert state["mode"] == "statevector"
    assert abs(sum(state["probabilities"].values()) - 1.0) < 1e-9
    assert set(state["probabilities"]) == {"0", "1"}


def test_report_export_is_pdf_and_design_export_is_json():
    payload = {"Ej": 15.0, "Ec": 0.25}
    pdf = client.post("/api/export/report", json=payload)
    assert pdf.status_code == 200
    assert pdf.headers["content-type"].startswith("application/pdf")
    assert pdf.content.startswith(b"%PDF")

    exported = client.post("/api/export", json=payload)
    assert exported.status_code == 200
    assert exported.json()["parameters"]["Ej"] == 15.0
    assert exported.json()["metadata"]["timestamp"].endswith("+00:00")


def test_spectroscopy_is_seeded_and_validated():
    payload = {
        "Ej": 15.0,
        "Ec": 0.25,
        "f_r": 6.1,
        "mode": "resonator",
        "seed": 7,
        "averaging": 100,
    }
    first = client.post("/api/spectroscopy", json=payload)
    second = client.post("/api/spectroscopy", json=payload)
    assert first.status_code == 200
    assert first.json()["signals"] == second.json()["signals"]
    bad = client.post("/api/spectroscopy", json={**payload, "mode": "invalid"})
    assert bad.status_code == 422


def test_visualization_endpoints_return_png():
    payload = {"Ej": 15.0, "Ec": 0.25, "f_r": 6.1, "g": 0.05}
    for endpoint in (
        "/api/visualize/levels",
        "/api/visualize/3d",
        "/api/visualize/anharmonicity",
        "/api/visualize/chi",
    ):
        response = client.post(endpoint, json=payload)
        assert response.status_code == 200, endpoint
        image = response.json()["image"]
        assert image.startswith("iVBORw0KGgo"), endpoint
