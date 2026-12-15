export default function Documentation() {
  const IconHome = () => <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>;
  const IconSettings = () => <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>;
  const IconActivity = () => <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>;
  const IconDownload = () => <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>;
  const IconChevron = () => <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{color: 'var(--primary-color)'}}><polyline points="9 18 15 12 9 6"></polyline></svg>;

  return (
    <div className="documentation-container">
      <h2>QiTAP User Guide</h2>
      
      <div className="doc-section">
        <h3><IconHome /> 1. Navigation and General Structure</h3>
        <p>
          The QiTAP platform is managed through the fixed navigation bar at the top. The platform basically consists of three main sections:
        </p>
        <div className="doc-grid">
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Documentation</div>
            <div className="doc-card-desc">The page you are currently on explains the tools of the platform and how to use them.</div>
          </div>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Analysis Panel</div>
            <div className="doc-card-desc">The center where transmon qubit parameters (Ej, Ec) are calculated, and spectrum and 3D potential visualization is performed.</div>
          </div>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Simulation</div>
            <div className="doc-card-desc">It is the section where measurements (spectroscopy) are carried out in a virtual laboratory environment with Qiskit-based hardware simulations.</div>
          </div>
        </div>
      </div>

      <div className="doc-section">
        <h3><IconSettings /> 2. Using the Analysis Panel</h3>
        <p>
          In this panel, you can design the basic physical properties of your transmon qubit. You can test the limits of the design by changing the verification parameters.
        </p>
        <div className="doc-grid">
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Parameter Entry</div>
            <div className="doc-card-desc">Manually set values such as Ej (Josephson Energy), Ec (Charging Energy), resonator frequency, and coupling strength.</div>
          </div>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Analysis & Visualization</div>
            <div className="doc-card-desc">By pressing the "ANALYZE" button, instantly generate the 3D potential well of the transmon, its energy spectrum, anharmonicity, and chi plots.</div>
          </div>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Verification</div>
            <div className="doc-card-desc">Whether your design exceeds the f01, alpha, and Ej/Ec limits is automatically shown on the grid-based status card.</div>
          </div>
        </div>
      </div>

      <div className="doc-section">
        <h3><IconActivity /> 3. Simulation and Laboratory</h3>
        <p>
          You can test the theoretical measurement performance of your qubit model, whose analyses are completed, from this tab.
        </p>
        <div className="doc-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))' }}>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Qiskit Simulation</div>
            <div className="doc-card-desc">Calculate the quantum state vectors of the qubit by adjusting the number of shots and observe the outputs of Hadamard/Rabi tests.</div>
          </div>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> Spectroscopy (S21 Measurement)</div>
            <div className="doc-card-desc">Examine the Resonator and Cubit frequency sweeps on a live S21 graph by changing the Power (dBm) and averaging values with sliders.</div>
          </div>
        </div>
      </div>

      <div className="doc-section">
        <h3><IconDownload /> 4. Reporting and Exporting</h3>
        <p>
          Use the export tools to share the technical details of your designs or back them up on your computer.
        </p>
        <div className="doc-grid">
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> PDF Report</div>
            <div className="doc-card-desc">Download a sleek PDF document summarizing all the parameter outputs by clicking the "DOWNLOAD PDF" button in the Analysis Panel.</div>
          </div>
          <div className="doc-card">
            <div className="doc-card-title"><IconChevron /> JSON Output</div>
            <div className="doc-card-desc">Download the parametric schematic of the qubit you designed in a machine-readable JSON format to integrate with other software (Qiskit Metal, etc.).</div>
          </div>
        </div>
      </div>

      <section style={{marginTop: '3rem', paddingTop: '1.5rem', borderTop: '1px solid rgba(173, 73, 225, 0.2)', textAlign: 'center'}}>
        <p style={{fontSize: '0.9rem', color: 'var(--text-muted)'}}>
          QiTAP - Quantum Integrated Transmon Analysis Platform
        </p>
      </section>
    </div>
  );
}
