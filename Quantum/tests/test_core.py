import pytest
import numpy as np
from qitap.core import TransmonAnalyzer

def test_transmon_levels_consistency():
    Ej, Ec = 15.0, 0.3
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec)
    energies = analyzer.compute_levels(num_levels=3)
    
    # Ground state should be 0 (due to our shift)
    assert energies[0] == pytest.approx(0.0)
    
    # f01 should be positive
    f01 = energies[1]
    assert f01 > 0
    
    # alpha should be negative for a transmon
    f12 = energies[2] - energies[1]
    alpha = f12 - f01
    assert alpha < 0

def test_ej_ec_ratio():
    Ej, Ec = 20.0, 0.5
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec)
    params = analyzer.get_parameters()
    assert params["Ej/Ec"] == Ej/Ec

def test_ng_sensitivity():
    # Transmon should be insensitive to ng (charge noise) in the Ej >> Ec regime.
    # Sensitivity scales exponentially as ~ exp(-sqrt(8*Ej/Ec)).
    Ej, Ec = 20.0, 0.2 # Ej/Ec = 100
    analyzer1 = TransmonAnalyzer(Ej=Ej, Ec=Ec, ng=0.0)
    analyzer2 = TransmonAnalyzer(Ej=Ej, Ec=Ec, ng=0.5)
    
    e1 = analyzer1.compute_levels(num_levels=2)
    e2 = analyzer2.compute_levels(num_levels=2)
    
    # Energy difference (charge noise sensitivity) should be very small (< 100 kHz)
    assert np.abs(e1[1] - e2[1]) < 1e-4

def test_parameters_calculation():
    Ej, Ec = 15.0, 0.3
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec)
    params = analyzer.get_parameters()
    
    assert "self_kerr" in params
    assert params["self_kerr"] == pytest.approx(params["alpha"] / 2.0)
    assert "f12" in params

def test_chi_calculation():
    # Test Chip-A like parameters
    Ej, Ec, f_r, g = 15.0, 0.25, 6.1, 0.05
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec, f_r=f_r, g=g)
    params = analyzer.get_parameters()
    
    assert "chi" in params
    delta = params["f01"] - f_r
    expected_chi = (g**2) / delta
    assert params["chi"] == pytest.approx(expected_chi)

def test_oar_compliance_chip_a():
    from qitap.validation import OARValidator
    # Chip-A: Should PASS everything
    analyzer = TransmonAnalyzer(Ej=15.0, Ec=0.25, f_r=6.1, g=0.05)
    report = OARValidator().validate(analyzer.get_parameters())
    assert report["overall_passed"] == True

def test_oar_compliance_chip_b():
    from qitap.validation import OARValidator
    # Chip-B: Should FAIL anharmonicity (as noted in report)
    analyzer = TransmonAnalyzer(Ej=20.0, Ec=0.23, f_r=7.1, g=0.06)
    report = OARValidator().validate(analyzer.get_parameters())
    assert report["alpha_valid"] == False
    assert report["overall_passed"] == False

def test_hamiltonian_is_qobj():
    """Verify that build_hamiltonian returns a QuTiP Qobj."""
    import qutip
    analyzer = TransmonAnalyzer(Ej=15.0, Ec=0.3)
    H = analyzer.build_hamiltonian()
    assert isinstance(H, qutip.Qobj)
    assert H.isherm  # Hamiltonian must be Hermitian

def test_eigenstates_are_qobj():
    """Verify that eigenstates are QuTiP ket objects."""
    import qutip
    analyzer = TransmonAnalyzer(Ej=15.0, Ec=0.3)
    analyzer.compute_levels(num_levels=5)
    states = analyzer.get_eigenstates()
    assert len(states) > 0
    assert isinstance(states[0], qutip.Qobj)
    assert states[0].isket


def test_cpw_and_resonator_models():
    from qitap.core import CPWAnalyzer, ResonatorAnalyzer

    cpw = CPWAnalyzer(w=10.0, s=6.0).calculate_params()
    assert cpw["eps_eff"] > 1.0
    assert cpw["z0"] > 0.0
    assert cpw["v_p"] > 0.0
    length_mm = ResonatorAnalyzer(6.0, cpw).calculate_length()
    assert length_mm > 0.0
