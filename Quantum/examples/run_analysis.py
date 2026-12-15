import matplotlib.pyplot as plt
import numpy as np
from qitap.core import TransmonAnalyzer
from qitap.validation import OARValidator

def main():
    # Example parameters from Verified Chip-A:
    Ej = 13.5
    Ec = 0.24
    f_r = 6.1
    g = 0.052
    
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec, f_r=f_r, g=g)
    energies = analyzer.compute_levels(num_levels=10)
    params = analyzer.get_parameters()
    
    # Validate against OAR rules
    validator = OARValidator()
    report = validator.validate(params)
    validator.print_report(report)
    
    # Plot Energy Levels
    plt.figure(figsize=(6, 8))
    for i, E in enumerate(energies):
        plt.hlines(E, 0, 1, colors='b', linestyles='solid')
        plt.text(1.05, E, f'E{i}', verticalalignment='center')
    
    plt.title(f"Transmon Energy Levels (Ej/Ec = {Ej/Ec:.1f})")
    plt.ylabel("Energy (GHz)")
    plt.xticks([])
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.savefig("examples/energy_levels.png")
    print("\nPlot saved to examples/energy_levels.png")

if __name__ == "__main__":
    main()
