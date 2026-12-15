import numpy as np
from qitap.core import TransmonAnalyzer
import io
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def get_3d_potential_base64(Ej, Ec, ng=0.0, n_max=15, num_levels=5):
    from mpl_toolkits.mplot3d import Axes3D
    phi = np.linspace(-1.2 * np.pi, 1.2 * np.pi, 100)
    ng_vals = np.linspace(-0.5, 0.5, 30)
    PHI, NG = np.meshgrid(phi, ng_vals)
    Z = -Ej * np.cos(PHI)
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec, ng=ng, n_max=n_max)
    energies = analyzer.compute_levels(num_levels=num_levels)
    fig = plt.figure(figsize=(10, 7), facecolor='#2E073F')
    ax = fig.add_subplot(111, projection='3d')
    ax.set_facecolor('#2E073F')
    ax.plot_surface(PHI, NG, Z, cmap='magma', alpha=0.6, antialiased=True)
    colors = plt.cm.plasma(np.linspace(0.4, 0.9, num_levels))
    for i, E in enumerate(energies):
        ax.plot_surface(PHI, NG, np.full_like(PHI, E), color=colors[i], alpha=0.3)
    ax.set_xlabel('Phase', color='#EBD3F8')
    ax.set_ylabel('ng', color='#EBD3F8')
    ax.set_zlabel('Energy', color='#EBD3F8')
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_str

def get_energy_levels_base64(Ej, Ec, ng=0.0, n_max=15, num_levels=6):
    analyzer = TransmonAnalyzer(Ej=Ej, Ec=Ec, ng=ng, n_max=n_max)
    energies = analyzer.compute_levels(num_levels=num_levels)
    
    fig, ax = plt.subplots(figsize=(5, 7), facecolor='#020617')
    ax.set_facecolor('#020617')
    
    for i, E in enumerate(energies):
        ax.hlines(E, 0, 1, colors=plt.cm.plasma(i/num_levels), linewidth=3)
        ax.text(1.05, E, f'E{i} = {E:.2f} GHz', verticalalignment='center', color='#EBD3F8', fontweight='bold')
    
    ax.set_title("Energy Spectrum", fontsize=14, fontweight='bold', color='#EBD3F8')
    ax.set_ylabel("Energy (GHz)", fontsize=12, color='#EBD3F8')
    ax.set_xticks([])
    ax.set_xlim(0, 1.4)
    ax.spines['bottom'].set_color('#EBD3F8')
    ax.spines['top'].set_color('#EBD3F8') 
    ax.spines['right'].set_color('#EBD3F8')
    ax.spines['left'].set_color('#EBD3F8')
    ax.tick_params(axis='y', colors='#EBD3F8')
    
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_str

def get_anharmonicity_scan_base64(Ej, Ec, ng=0.0, n_max=15):
    Ec_range = np.linspace(Ec * 0.5, Ec * 1.5, 20)
    alphas = []
    thresholds = []
    
    for ec_val in Ec_range:
        ana = TransmonAnalyzer(Ej=Ej, Ec=ec_val, ng=ng, n_max=n_max)
        p = ana.get_parameters()
        alphas.append(abs(p['alpha']) * 1000)
        thresholds.append(0.05 * p['f01'] * 1000)
        
    fig, ax = plt.subplots(figsize=(8, 5), facecolor='#020617')
    ax.set_facecolor('#020617')
    
    ax.plot(Ec_range, alphas, 'o-', color='#AD49E1', label='Anharmonicity |α|', linewidth=2)
    ax.plot(Ec_range, thresholds, '--', color='#EF4444', label='Threshold (5% f01)', linewidth=2)
    ax.fill_between(Ec_range, thresholds, alphas, where=(np.array(alphas) > np.array(thresholds)), 
                     color='#22C55E', alpha=0.1, label='Valid Region')
    
    ax.set_xlabel("Charging Energy Ec (GHz)", color='#EBD3F8')
    ax.set_ylabel("Anharmonicity (MHz)", color='#EBD3F8')
    ax.set_title("Anharmonicity vs Ec", fontsize=14, fontweight='bold', color='#EBD3F8')
    legend = ax.legend()
    plt.setp(legend.get_texts(), color='#EBD3F8')
    ax.tick_params(colors='#EBD3F8')
    for spine in ax.spines.values(): spine.set_color('#EBD3F8')
    
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_str

def get_chi_scan_base64(Ej, Ec, f_r, ng=0.0, n_max=15):
    g_range = np.linspace(0.01, 0.1, 20)
    chis = []
    
    for g_val in g_range:
        ana = TransmonAnalyzer(Ej=Ej, Ec=Ec, f_r=f_r, g=g_val, ng=ng, n_max=n_max)
        p = ana.get_parameters()
        chis.append(abs(p.get('chi', 0)) * 1000)
        
    fig, ax = plt.subplots(figsize=(8, 5), facecolor='#020617')
    ax.set_facecolor('#020617')
    
    ax.plot(g_range * 1000, chis, 's-', color='#AD49E1', label='Calculated |χ|', linewidth=2)
    ax.axhline(1.0, color='#EF4444', linestyle='--', label='Threshold (1 MHz)')
    ax.fill_between(g_range * 1000, 1.0, chis, where=(np.array(chis) > 1.0), 
                     color='#AD49E1', alpha=0.1, label='Valid Region')
    
    ax.set_xlabel("Coupling Strength g (MHz)", color='#EBD3F8')
    ax.set_ylabel("Dispersive Shift |χ| (MHz)", color='#EBD3F8')
    ax.set_title("Dispersive Shift vs Coupling", fontsize=14, fontweight='bold', color='#EBD3F8')
    legend = ax.legend()
    plt.setp(legend.get_texts(), color='#EBD3F8')
    ax.tick_params(colors='#EBD3F8')
    for spine in ax.spines.values(): spine.set_color('#EBD3F8')
    
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_str
