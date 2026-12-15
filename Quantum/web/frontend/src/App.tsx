import { useState } from 'react';
import './App.css';
import Documentation from './Documentation';

type MainTab = 'docs' | 'dashboard' | 'simulation';

const Icons = {
  Docs: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
  ),
  Analysis: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>
  ),
  Sim: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><rect x="4" y="4" width="16" height="16" rx="2" ry="2"></rect><rect x="9" y="9" width="6" height="6"></rect><line x1="9" y1="1" x2="9" y2="4"></line><line x1="15" y1="1" x2="15" y2="4"></line><line x1="9" y1="20" x2="9" y2="23"></line><line x1="15" y1="20" x2="15" y2="23"></line><line x1="20" y1="9" x2="23" y2="9"></line><line x1="20" y1="15" x2="23" y2="15"></line><line x1="1" y1="9" x2="4" y2="9"></line><line x1="1" y1="15" x2="4" y2="15"></line></svg>
  ),
  Lab: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M16.3 11l.7 5.8a2 2 0 0 1-1.8 2.2H8.8a2 2 0 0 1-1.8-2.2l.7-5.8"></path><path d="M9 3v10"></path><path d="M15 3v10"></path><path d="M8 3h8"></path></svg>
  )
};

export default function App() {
  const [currentTab, setCurrentTab] = useState<MainTab>('docs');

  // Design States
  const [params, setParams] = useState({ Ej: 15.0, Ec: 0.25, f_r: 6.1, g: 0.05, ng: 0.0, n_max: 15 });
  const [valParams, setValParams] = useState({ val_f01_min: 4.0, val_f01_max: 8.0, val_alpha_min: -0.2, val_ej_ec_min: 50.0, val_ej_ec_max: 100.0 });
  const [simParams, setSimParams] = useState({ shots: 1024 });
  const [labParams, setLabParams] = useState({ power: -20, avg: 100, noise: 0.04 });

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [labResults, setLabResults] = useState<any>(null);
  const [vtkImage, setVtkImage] = useState<string | null>(null);
  const [levelsImage, setLevelsImage] = useState<string | null>(null);
  const [alphaImage, setAlphaImage] = useState<string | null>(null);
  const [chiImage, setChiImage] = useState<string | null>(null);

  const runFullAnalysis = async () => {
    setLoading(true);
    setVtkImage(null);
    setLevelsImage(null);
    setAlphaImage(null);
    setChiImage(null);
    setResults(null);
    try {
      const payload = { ...params, ...valParams };
      const opts = { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) };

      // Execute requests sequentially to prevent overloading Matplotlib and the network
      const resAnalyze = await fetch('/api/analyze', opts).then(r => r.json());
      setResults(resAnalyze);

      const res3d = await fetch('/api/visualize/3d', opts).then(r => r.json());
      if (res3d && res3d.image) setVtkImage(res3d.image);

      const resLevels = await fetch('/api/visualize/levels', opts).then(r => r.json());
      if (resLevels && resLevels.image) setLevelsImage(resLevels.image);

      const resAlpha = await fetch('/api/visualize/anharmonicity', opts).then(r => r.json());
      if (resAlpha && resAlpha.image) setAlphaImage(resAlpha.image);

      const resChi = await fetch('/api/visualize/chi', opts).then(r => r.json());
      if (resChi && resChi.image) setChiImage(resChi.image);

    } catch(err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const runAction = async (endpoint: string, type: string) => {
    setLoading(true);
    try {
      let payload: any = { ...params, ...valParams };
      if (type === 'simulate') {
        payload = { ...params, shots: simParams.shots };
      } else if (type.startsWith('lab_')) {
        payload = {
            ...params,
            power_dbm: labParams.power,
            averaging: labParams.avg,
            noise_floor: labParams.noise,
            mode: type.replace('lab_', '')
        };
      }

      const res = await fetch(`/api/${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      console.log("API Response:", data);

      if (type === 'viz3d') setVtkImage(data.image);
      else if (type === 'levels') setLevelsImage(data.image);
      else if (type === 'alpha') setAlphaImage(data.image);
      else if (type === 'chi') setChiImage(data.image);
      else if (type.startsWith('lab_')) setLabResults(data);
      else setResults(data);
    } catch (err) { console.error(err); } finally { setLoading(false); }
  };

  const renderContent = () => {
    if (currentTab === 'docs') return <Documentation />;

    if (currentTab === 'dashboard') {
      return (
        <div className="grid">
          <div className="panel">
            <h2>Transmon Design</h2>
            <div className="form-group"><label>Ej (GHz)</label><input type="number" value={params.Ej} onChange={e=>setParams({...params, Ej: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>Ec (GHz)</label><input type="number" value={params.Ec} onChange={e=>setParams({...params, Ec: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>f_r (GHz)</label><input type="number" value={params.f_r} onChange={e=>setParams({...params, f_r: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>g (GHz)</label><input type="number" value={params.g} onChange={e=>setParams({...params, g: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>Offset Charge (n_g)</label><input type="number" step="0.1" value={params.ng} onChange={e=>setParams({...params, ng: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>Max Cooper Pair (n_max)</label><input type="number" min="5" max="30" step="1" value={params.n_max} onChange={e=>setParams({...params, n_max: parseInt(e.target.value)})} /></div>

            <h3 style={{marginTop: '20px'}}>Validation Criteria</h3>
            <div className="form-group"><label>Frequency (min-max)</label><div style={{display:'flex', gap:'5px'}}><input type="number" value={valParams.val_f01_min} onChange={e=>setValParams({...valParams, val_f01_min: parseFloat(e.target.value)})} /><input type="number" value={valParams.val_f01_max} onChange={e=>setValParams({...valParams, val_f01_max: parseFloat(e.target.value)})} /></div></div>
            <div className="form-group"><label>Min Anharmonicity</label><input type="number" value={valParams.val_alpha_min} onChange={e=>setValParams({...valParams, val_alpha_min: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>Ej/Ec Ratio (min-max)</label><div style={{display:'flex', gap:'5px'}}><input type="number" value={valParams.val_ej_ec_min} onChange={e=>setValParams({...valParams, val_ej_ec_min: parseFloat(e.target.value)})} /><input type="number" value={valParams.val_ej_ec_max} onChange={e=>setValParams({...valParams, val_ej_ec_max: parseFloat(e.target.value)})} /></div></div>

            <button className="action-btn" onClick={runFullAnalysis} disabled={loading}>
                {loading ? 'LOADING...' : 'ANALYZE'}
            </button>
          </div>
          <div className="panel">
            <h2>Physical Analysis</h2>
            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '2rem'}}>
              {vtkImage && (
                <div style={{ width: '100%', height: '400px', borderRadius: '12px', overflow: 'hidden', border: '1px solid var(--border-color)', background: '#020617' }}>
                  <img src={`data:image/png;base64,${vtkImage}`} style={{ width: '100%', height: '100%', objectFit: 'contain' }} alt="3D Potential" />
                </div>
              )}
              {levelsImage && (
                <div style={{ width: '100%', height: '400px', borderRadius: '12px', overflow: 'hidden', border: '1px solid var(--border-color)', background: '#020617' }}>
                  <img src={`data:image/png;base64,${levelsImage}`} style={{ width: '100%', height: '100%', objectFit: 'contain' }} alt="Energy Levels" />
                </div>
              )}
              {alphaImage && (
                 <div style={{ gridColumn: 'span 2', width: '100%', borderRadius: '12px', overflow: 'hidden', border: '1px solid var(--border-color)', background: '#020617' }}>
                   <img src={`data:image/png;base64,${alphaImage}`} style={{ width: '100%', height: 'auto', display: 'block' }} alt="Anharmonicity Scan" />
                 </div>
              )}
              {chiImage && (
                 <div style={{ gridColumn: 'span 2', width: '100%', borderRadius: '12px', overflow: 'hidden', border: '1px solid var(--border-color)', background: '#020617' }}>
                   <img src={`data:image/png;base64,${chiImage}`} style={{ width: '100%', height: 'auto', display: 'block' }} alt="Chi Scan" />
                 </div>
              )}
            </div>
            {results && <div className="results-grid">
                <div className="result-card"><h3>Qubit Frequency</h3><p>{results.params && results.params.f01 !== undefined ? `${results.params.f01.toFixed(4)} GHz` : 'N/A'}</p></div>
                <div className="result-card"><h3>Ej/Ec Ratio</h3><p>{results.params && results.params.ej_ec !== undefined ? results.params.ej_ec.toFixed(1) : 'N/A'}</p></div>
                {results.params && results.params.chi !== undefined && (
                  <div className="result-card"><h3>Dispersive Shift (χ)</h3><p>{results.params.chi.toFixed(4)} GHz</p></div>
                )}

                {/* Validation Report */}
                {results.validation_report && (
                  <div className="result-card" style={{
                      gridColumn: 'span 3',
                      padding: '20px',
                      background: results.validation_report.overall_passed ? 'rgba(34, 197, 94, 0.05)' : 'rgba(239, 68, 68, 0.05)',
                      border: `1px solid ${results.validation_report.overall_passed ? 'rgba(34, 197, 94, 0.3)' : 'rgba(239, 68, 68, 0.3)'}`,
                      borderRadius: '12px'
                  }}>
                    <h3 style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '10px',
                        color: results.validation_report.overall_passed ? '#4ade80' : '#f87171',
                        borderBottom: `1px solid ${results.validation_report.overall_passed ? 'rgba(34, 197, 94, 0.2)' : 'rgba(239, 68, 68, 0.2)'}`,
                        paddingBottom: '15px',
                        marginBottom: '15px'
                    }}>
                        {results.validation_report.overall_passed ? (
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
                        ) : (
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>
                        )}
                        Design Verification: {results.validation_report.overall_passed ? 'PASSED' : 'FAILED'}
                    </h3>

                    <div style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
                        gap: '15px',
                        textAlign: 'left'
                    }}>
                        <div style={{display: 'flex', alignItems: 'center', gap: '8px', padding: '10px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px'}}>
                            <span style={{color: results.validation_report.f01_valid ? '#4ade80' : '#f87171'}}>
                                {results.validation_report.f01_valid ? '✓' : '✗'}
                            </span>
                            <div>
                                <div style={{fontSize: '0.8rem', color: '#94a3b8'}}>Frequency (f01)</div>
                                <div style={{fontWeight: 'bold', color: '#f8fafc'}}>{results.params.f01.toFixed(4)} GHz</div>
                            </div>
                        </div>

                        <div style={{display: 'flex', alignItems: 'center', gap: '8px', padding: '10px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px'}}>
                            <span style={{color: results.validation_report.alpha_valid ? '#4ade80' : '#f87171'}}>
                                {results.validation_report.alpha_valid ? '✓' : '✗'}
                            </span>
                            <div>
                                <div style={{fontSize: '0.8rem', color: '#94a3b8'}}>Anharmonicity</div>
                                <div style={{fontWeight: 'bold', color: '#f8fafc'}}>{(results.params.alpha*1000).toFixed(1)} MHz</div>
                            </div>
                        </div>

                        <div style={{display: 'flex', alignItems: 'center', gap: '8px', padding: '10px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px'}}>
                            <span style={{color: results.validation_report.ej_ec_valid ? '#4ade80' : '#f87171'}}>
                                {results.validation_report.ej_ec_valid ? '✓' : '✗'}
                            </span>
                            <div>
                                <div style={{fontSize: '0.8rem', color: '#94a3b8'}}>Ej/Ec Ratio</div>
                                <div style={{fontWeight: 'bold', color: '#f8fafc'}}>{results.params.ej_ec.toFixed(1)}</div>
                            </div>
                        </div>
                    </div>
                  </div>
                )}
                {/* ... (rest of buttons) ... */}

                <div className="result-card" style={{gridColumn: 'span 3', display: 'flex', gap: '10px', alignItems: 'center'}}>
                  <button className="action-btn" style={{flex: 1}} onClick={async () => {
                     // PDF Download
                     const res = await fetch('/api/export/report', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(params)
                     });
                     const blob = await res.blob();
                     const url = window.URL.createObjectURL(blob);
                     const a = document.createElement('a');
                     a.href = url;
                     a.download = 'analysis_report.pdf';
                     document.body.appendChild(a);
                     a.click();
                     a.remove();
                  }}>DOWNLOAD PDF</button>
                  <button className="action-btn" style={{flex: 1}} onClick={async () => {
                     // JSON Download
                     const res = await fetch('/api/export', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(params)
                     });
                     const blob = await res.blob();
                     const url = window.URL.createObjectURL(blob);
                     const a = document.createElement('a');
                     a.href = url;
                     a.download = 'analysis_result.json';
                     document.body.appendChild(a);
                     a.click();
                     a.remove();
                  }}>DOWNLOAD JSON</button>
                </div>
            </div>}
          </div>
        </div>
      );
    }

    if (currentTab === 'simulation') {
      return (
        <div className="grid">
          <div className="panel">
            <h2>Qiskit Simulation</h2>
            <div className="form-group"><label>Shots: {simParams.shots}</label><input type="range" min="1" max="8192" step="1" value={simParams.shots} onChange={e=>setSimParams({shots: parseInt(e.target.value)})} /></div>
            <button className="action-btn" onClick={() => runAction('simulate', 'simulate')} disabled={loading}>RUN SIMULATION</button>
            {results && results.counts && (
              <div className="results-grid" style={{marginTop:'2rem'}}>
                  {Object.entries(results.counts).map(([s, c]: [string, any]) => (
                      <div className="result-card" key={s}><h3>|{s}⟩ Status</h3><p>{((c/simParams.shots)*100).toFixed(1)}%</p></div>
                  ))}
              </div>
            )}
          </div>

          <div className="panel">
            <h2>Laboratory Measurement (Spectroscopy)</h2>
            <div className="form-group"><label>Microwave Power (dBm):  {labParams.power}</label><input type="range" min="-60" max="0" step="1" value={labParams.power} onChange={e=>setLabParams({...labParams, power: parseFloat(e.target.value)})} /></div>
            <div className="form-group"><label>Aging:  {labParams.avg}</label><input type="range" min="1" max="1000" step="1" value={labParams.avg} onChange={e=>setLabParams({...labParams, avg: parseInt(e.target.value)})} /></div>
            <div style={{display:'flex', gap: '10px'}}>
              <button className="action-btn" onClick={() => runAction('spectroscopy', 'lab_resonator')} disabled={loading}>RESONATOR SCANNING</button>
              <button className="action-btn" onClick={() => runAction('spectroscopy', 'lab_qubit')} disabled={loading} style={{backgroundColor:'var(--primary-color)'}}>CUBE SCAN</button>
            </div>

            <div style={{height: '250px', background: '#020617', borderRadius: '12px', border: '1px solid var(--border-color)', position: 'relative', overflow: 'hidden', marginTop: '1.5rem'}}>
               {labResults && (
                 <svg width="100%" height="100%" viewBox="0 0 1000 100" preserveAspectRatio="none">
                    <path d={`M ${labResults.signals.map((s:number, i:number) => `${(i/labResults.signals.length)*1000},${100 - s*80}`).join(' L ')}`}
                          fill="none" stroke={labResults.type === 'resonator' ? 'cyan' : '#AD49E1'} strokeWidth="2" />
                 </svg>
               )}
               {loading && <div style={{position: 'absolute', top: 0, left: 0, height: '100%', width: '100%', background: 'linear-gradient(to right, transparent, rgba(173,73,225,0.2), transparent)', animation: 'scan 1.5s infinite'}}></div>}
            </div>
            {labResults && <div style={{marginTop:'1rem', fontSize:'0.9rem', color:'var(--primary-color)'}}>
                <strong>Detected Frequency: </strong> {labResults.peak_freq?.toFixed(4)} GHz
                <span style={{marginLeft: '15px'}}><strong>Line Width: </strong> {labResults.width_mhz?.toFixed(2)} MHz</span>
            </div>}
          </div>
        </div>
      );
    }
  };

  return (
    <div className="app-wrapper">
      <nav className="top-nav"><div className="nav-container"><div className="nav-logo">QiTAP</div><div className="nav-links">
        <button className={`nav-link ${currentTab === 'docs' ? 'active' : ''}`} onClick={() => setCurrentTab('docs')}><Icons.Docs /> Documentation</button>
        <button className={`nav-link ${currentTab === 'dashboard' ? 'active' : ''}`} onClick={() => setCurrentTab('dashboard')}><Icons.Analysis /> Analysis Panel</button>
        <button
            className={`nav-link ${currentTab === 'simulation' ? 'active' : ''} ${!results ? 'disabled' : ''}`}
            onClick={() => results && setCurrentTab('simulation')}
            style={{ opacity: !results ? 0.5 : 1, cursor: !results ? 'not-allowed' : 'pointer' }}
        >
            <Icons.Sim /> Simulation
        </button>
      </div></div></nav>
      <div className="dashboard-container">
        <header><h1>QiTAP</h1><p>Quantum Applied Design and Analysis Portal</p></header>
        {renderContent()}
      </div>
    </div>
  );
}
