from qitap.core import TransmonAnalyzer
from qitap.qiskit_sim import QiskitTransmonSimulator

def main():
    # 1. Analyze Transmon to get physical parameters
    Ej, Ec = 18.0, 0.25
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec)
    params = analyzer.get_parameters()
    
    print(f"--- Physical Analysis ---")
    print(f"f01: {params['f01']:.4f} GHz")
    print(f"Alpha: {params['alpha']:.4f} GHz")
    
    # 2. Initialize Qiskit Simulator with these parameters
    print(f"\n--- Qiskit Simulation ---")
    sim = QiskitTransmonSimulator(f01=params['f01'], alpha=params['alpha'])
    
    # Show Hamiltonian model
    model = sim.get_hamiltonian_model()
    print(f"Model: {model['description']}")
    
    # Run a simple circuit simulation (demonstration)
    try:
        counts = sim.run_simulation()
        print(f"Circuit Simulation Counts: {counts}")
    except Exception as e:
        print(f"Simulation skipped (likely missing qiskit-aer): {e}")

if __name__ == "__main__":
    main()
