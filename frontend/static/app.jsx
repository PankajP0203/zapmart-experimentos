const { useState, useEffect, useRef, useCallback } = React;

// ── Constants ───────────────────────────────────────────────────────────────
const STAGES = ['signal','hypothesis','design','integrity','results','decision','content'];
const STAGE_LABEL = { signal:'SIGNAL', hypothesis:'HYPOTHESIS', design:'DESIGN',
  integrity:'INTEGRITY', results:'RESULTS', decision:'DECISION', content:'CONTENT' };

const AGENT_BORDER = {
  'zapmart-signal':'border-red-500','zapmart-hypothesis':'border-yellow-400',
  'zapmart-design':'border-blue-500','zapmart-integrity':'border-orange-500',
  'zapmart-results':'border-purple-500','zapmart-decision':'border-green-500',
  'zapmart-content':'border-pink-500',
};
const AGENT_ICON = {
  'zapmart-signal':'🔴','zapmart-hypothesis':'🟡','zapmart-design':'🔵',
  'zapmart-integrity':'⚠️','zapmart-results':'📊','zapmart-decision':'✅',
  'zapmart-content':'🎯',
};
const SIGNAL_LABEL = {
  conversion_drop:'Conversion Drop', cart_abandonment_spike:'Cart Abandonment',
  reorder_gap:'Reorder Gap', category_demand_spike:'Demand Spike',
};
const MSG_TO_STAGE = {
  anomaly_signal:'signal', hypothesis_brief:'hypothesis', experiment_spec:'design',
  integrity_status:'integrity', results_readout:'results', go_decision:'decision',
  content_package:'content', learning_signal:'content',
};

// ── Utils ────────────────────────────────────────────────────────────────────
function timeAgo(ts) {
  if (!ts) return '';
  const diff = (Date.now() - new Date(ts + (ts.endsWith('Z')?'':'Z'))) / 1000;
  if (isNaN(diff) || diff < 0) return 'just now';
  if (diff < 60) return `${Math.floor(diff)}s ago`;
  if (diff < 3600) return `${Math.floor(diff/60)}m ago`;
  return `${Math.floor(diff/3600)}h ago`;
}
function fmtInr(n) { return n ? '₹' + Number(n).toLocaleString('en-IN') : ''; }

function statusBadge(status) {
  const s = status || '';
  if (!s || s==='pending') return { cls:'text-gray-500', label:'○ Pending' };
  if (s==='HYPOTHESIS') return { cls:'text-yellow-400', label:'💡 Hypothesizing' };
  if (s==='DESIGNED') return { cls:'text-blue-400', label:'📐 Designed' };
  if (s==='INTEGRITY') return { cls:'text-cyan-400', label:'🔍 Checking' };
  if (s==='PAUSED') return { cls:'text-orange-400', label:'⏸ Paused' };
  if (s==='running') return { cls:'text-blue-400', label:'● Running' };
  if (s==='RESULTS_WIN') return { cls:'text-green-400', label:'🏆 Win' };
  if (s==='RESULTS_NO_WIN') return { cls:'text-gray-400', label:'✗ No Win' };
  if (s==='RESULTS_INCONCLUSIVE') return { cls:'text-yellow-400', label:'? Inconclusive' };
  if (s==='RESULTS_INVALID') return { cls:'text-red-400', label:'⚠ Invalid' };
  if (s==='DECISION_GO') return { cls:'text-green-400', label:'→ Go' };
  if (s==='DECISION_NO-GO') return { cls:'text-gray-400', label:'✗ No Go' };
  if (s==='DECISION_HUMAN_REVIEW') return { cls:'text-yellow-400', label:'👤 Review' };
  if (s==='DECISION_ARCHIVE') return { cls:'text-gray-500', label:'📁 Archive' };
  if (s==='COMPLETE') return { cls:'text-green-300', label:'✓ Complete' };
  if (s==='APPROVED') return { cls:'text-green-400', label:'✓ Approved' };
  if (s==='STOPPED') return { cls:'text-red-400', label:'⏹ Stopped' };
  return { cls:'text-gray-400', label:s };
}

function getStage(exp) {
  return exp.current_stage || 'signal';
}

// ── SignalCard ───────────────────────────────────────────────────────────────
function SignalCard({ sig }) {
  const p = typeof sig.payload === 'string' ? (() => { try { return JSON.parse(sig.payload); } catch { return {}; } })() : (sig.payload || {});
  const sev = p.severity || 'MEDIUM';
  const sevCls = sev==='HIGH' ? 'bg-red-900 text-red-300' : sev==='LOW' ? 'bg-blue-900 text-blue-300' : 'bg-yellow-900 text-yellow-300';
  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-3 mb-2 flex-shrink-0">
      <div className="flex items-center justify-between mb-1">
        <span className={`text-xs px-2 py-0.5 rounded font-medium ${sevCls}`}>{sev}</span>
        <span className="text-xs text-gray-500">{timeAgo(sig.created_at)}</span>
      </div>
      <div className="text-sm font-medium text-white mb-0.5">
        {SIGNAL_LABEL[p.signal_type] || p.signal_type}
        {p.deviation_pct != null && <span className={`ml-1 ${p.deviation_pct < 0 ? 'text-red-400' : 'text-green-400'}`}>({p.deviation_pct > 0 ? '+' : ''}{p.deviation_pct}%)</span>}
      </div>
      <div className="text-xs text-gray-400 mb-0.5">{p.category}{p.dark_store && p.dark_store !== 'all' ? ` · ${p.dark_store}` : ''}</div>
      {p.confidence != null && <div className="text-xs text-gray-500">Conf: {p.confidence}</div>}
      {p.revenue_impact_estimate_inr && <div className="text-xs text-gray-500">{fmtInr(p.revenue_impact_estimate_inr)} est.</div>}
    </div>
  );
}

// ── ExperimentCard ───────────────────────────────────────────────────────────
function ExperimentCard({ exp, onViewContent }) {
  const [loading, setLoading] = useState(null);
  const badge = statusBadge(exp.status);
  const isPaused = exp.status === 'PAUSED';
  const isReview = exp.status === 'DECISION_HUMAN_REVIEW';
  const isContent = exp.current_stage === 'content' || exp.status === 'COMPLETE' || exp.status === 'APPROVED';

  async function doAction(action) {
    setLoading(action);
    try {
      await fetch(`/api/experiments/${exp.experiment_id}/human-action`, {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({action}),
      });
    } finally { setLoading(null); }
  }

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-2 w-full mb-2">
      <div className="text-xs text-gray-500 mb-0.5 truncate">{exp.experiment_id}</div>
      <div className={`text-xs font-semibold mb-1 ${badge.cls}`}>{badge.label}</div>
      <div className="text-xs text-gray-200 font-medium mb-1 line-clamp-1 leading-snug">{exp.name}</div>
      <div className="text-xs text-gray-600">{timeAgo(exp.updated_at)}</div>

      {isPaused && (
        <div className="mt-2 flex gap-1">
          <button onClick={() => doAction('resume')} disabled={!!loading}
            className="flex-1 text-xs bg-green-700 hover:bg-green-600 disabled:opacity-50 text-white rounded px-1.5 py-1">
            {loading==='resume' ? 'Resuming…' : '▶ Resume'}
          </button>
          <button onClick={() => doAction('stop')} disabled={!!loading}
            className="text-xs bg-red-900 hover:bg-red-800 text-white rounded px-2 py-1">⏹</button>
        </div>
      )}
      {isReview && (
        <div className="mt-2 flex gap-1">
          <button onClick={() => doAction('approve')} disabled={!!loading}
            className="flex-1 text-xs bg-green-700 hover:bg-green-600 disabled:opacity-50 text-white rounded px-1.5 py-1">
            {loading==='approve' ? 'Approving…' : '✓ Approve'}
          </button>
          <button onClick={() => doAction('override')} disabled={!!loading}
            className="text-xs bg-gray-700 hover:bg-gray-600 text-white rounded px-2 py-1">✗</button>
        </div>
      )}
      {isContent && (
        <button onClick={() => onViewContent(exp.experiment_id)}
          className="mt-2 w-full text-xs bg-indigo-700 hover:bg-indigo-600 text-white rounded py-1">
          📋 View Content
        </button>
      )}
    </div>
  );
}

// ── ContentModal ─────────────────────────────────────────────────────────────
function ContentModal({ experimentId, onClose }) {
  const [data, setData] = useState(null);
  const [tab, setTab] = useState('personalized');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`/api/content/${experimentId}`)
      .then(r => r.json()).then(d => { setData(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, [experimentId]);

  const p = data?.payload || {};
  const content = p.content || {};
  const rollout = p.rollout_plan || [];

  return (
    <div className="fixed inset-0 bg-black/75 flex items-center justify-center z-50 p-4" onClick={e => e.target===e.currentTarget && onClose()}>
      <div className="bg-gray-900 border border-gray-700 rounded-xl w-full max-w-xl max-h-[88vh] overflow-y-auto shadow-2xl">
        <div className="flex items-start justify-between p-4 border-b border-gray-800 sticky top-0 bg-gray-900 z-10">
          <div>
            <div className="font-semibold text-white text-sm">📋 Generated Promotional Content</div>
            <div className="text-xs text-gray-400 mt-0.5">{experimentId} · decision: {p.decision}</div>
          </div>
          <button onClick={onClose} className="text-gray-500 hover:text-white text-lg ml-4 flex-shrink-0">✕</button>
        </div>

        {loading && <div className="p-8 text-center text-gray-500 text-sm">Loading content…</div>}

        {!loading && !data && <div className="p-8 text-center text-gray-500 text-sm">Content not yet available.</div>}

        {!loading && data && (
          <div className="p-4 space-y-5">
            {content.push_notification && (
              <div>
                <div className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Push Notification</div>
                <div className="flex gap-1.5 mb-2">
                  {['personalized','benefit-led','urgency-led'].map(t => (
                    <button key={t} onClick={() => setTab(t)}
                      className={`text-xs px-2.5 py-1 rounded-full transition-colors ${tab===t ? 'bg-indigo-600 text-white' : 'bg-gray-800 text-gray-400 hover:bg-gray-700'}`}>
                      {t.replace(/-/g,' ').replace(/\b\w/g,c=>c.toUpperCase())}
                    </button>
                  ))}
                </div>
                <div className="bg-gray-800 rounded-lg p-3 border border-gray-700">
                  <div className="text-sm text-white leading-relaxed">
                    {tab==='personalized' ? content.push_notification : <span className="text-gray-600 italic">Variant not generated — only personalized copy produced in this run.</span>}
                  </div>
                  {tab==='personalized' && <div className="text-xs text-gray-600 mt-1.5">{content.push_notification.length} chars</div>}
                </div>
              </div>
            )}

            {(content.homepage_banner || content.cart_banner) && (
              <div>
                <div className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">
                  {content.homepage_banner ? 'Homepage Banner' : 'Cart Banner'}
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <div className="text-base font-semibold text-white leading-relaxed mb-3">
                    {content.homepage_banner || content.cart_banner}
                  </div>
                  <span className="inline-block bg-indigo-600 text-white text-xs px-4 py-2 rounded-lg pointer-events-none select-none">Shop Now →</span>
                </div>
              </div>
            )}

            {rollout.length > 0 && (
              <div>
                <div className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Rollout Plan</div>
                <div className="flex gap-2">
                  {rollout.map((r,i) => (
                    <div key={i} className="flex-1 bg-gray-800 rounded-lg p-3 text-center border border-gray-700">
                      <div className="text-xs text-gray-500 mb-1">Stage {r.stage}</div>
                      <div className="text-2xl font-bold text-white">{r.pct}%</div>
                      <div className="text-xs text-gray-500 mt-1">Day +{r.day}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {(p.channels||[]).length > 0 && (
              <div>
                <div className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Targeting</div>
                <div className="flex flex-wrap gap-2">
                  {(p.channels||[]).map(ch => (
                    <span key={ch} className="bg-indigo-950 text-indigo-300 border border-indigo-800 text-xs px-2.5 py-1 rounded-full">{ch.replace(/_/g,' ')}</span>
                  ))}
                  <span className="bg-green-950 text-green-300 border border-green-800 text-xs px-2.5 py-1 rounded-full">A/B test ✓</span>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

// ── TraceEntry ────────────────────────────────────────────────────────────────
function TraceEntry({ msg, isNew }) {
  const [open, setOpen] = useState(false);
  const agent = msg.agent || '';
  const borderCls = AGENT_BORDER[agent] || 'border-gray-600';
  const icon = AGENT_ICON[agent] || '🤖';
  const mt = (msg.message_type||'').replace(/_/g,' ');

  return (
    <div className={`border-l-4 ${borderCls} bg-gray-800 rounded-r-lg p-2 mb-2 ${isNew?'flash':''}`}>
      <div className="flex items-center justify-between mb-1">
        <span className="text-xs font-semibold text-gray-200">{icon} {agent.replace('zapmart-','')}</span>
        <span className="text-xs text-gray-600">{timeAgo(msg.timestamp)}</span>
      </div>
      <span className="inline-block text-xs bg-gray-700 text-gray-300 px-1.5 py-0.5 rounded mb-1">{mt}</span>
      {msg.reasoning_trace && (
        <div className="text-xs text-gray-400 italic leading-relaxed mb-1 line-clamp-2">{msg.reasoning_trace}</div>
      )}
      <button onClick={()=>setOpen(o=>!o)} className="text-xs text-gray-600 hover:text-gray-400 transition-colors">
        {open ? '▲ hide' : '▼ payload'}
      </button>
      {open && (
        <pre className="mt-1 bg-gray-900 text-xs text-gray-400 rounded p-2 max-h-40 overflow-y-auto whitespace-pre-wrap break-all">
          {JSON.stringify(msg.payload, null, 2)}
        </pre>
      )}
    </div>
  );
}

// ── App ───────────────────────────────────────────────────────────────────────
function App() {
  const [signals, setSignals] = useState([]);
  const [experiments, setExperiments] = useState({});
  const [trace, setTrace] = useState([]);
  const [sseOk, setSseOk] = useState(false);
  const [trigState, setTrigState] = useState({});
  const [modal, setModal] = useState({ open:false, id:null });
  const [feed, setFeed] = useState([]);
  const [feedOpen, setFeedOpen] = useState(true);
  const [newIds, setNewIds] = useState(new Set());
  const [resetting, setResetting] = useState(false);
  const traceEndRef = useRef(null);
  const esRef = useRef(null);

  // SSE connection with auto-reconnect
  useEffect(() => {
    let destroyed = false;
    function connect() {
      if (destroyed) return;
      const es = new EventSource('/api/band/messages');
      esRef.current = es;
      es.onopen = () => setSseOk(true);
      es.onerror = () => { setSseOk(false); es.close(); if (!destroyed) setTimeout(connect, 3000); };
      es.onmessage = (e) => {
        try {
          const msg = JSON.parse(e.data);
          if (!msg.agent) return; // skip heartbeats
          const uid = (msg.timestamp||'') + (msg.agent||'') + (msg.experiment_id||'');
          setTrace(prev => [...prev, { ...msg, _uid: uid }].slice(-100));
          setNewIds(prev => {
            const n = new Set(prev); n.add(uid);
            setTimeout(() => setNewIds(p => { const q = new Set(p); q.delete(uid); return q; }), 1500);
            return n;
          });
        } catch {}
      };
    }
    connect();
    return () => { destroyed = true; esRef.current?.close(); };
  }, []);

  // Auto-scroll trace to bottom
  useEffect(() => { traceEndRef.current?.scrollIntoView({ behavior:'smooth' }); }, [trace.length]);

  // Poll signals + pipeline
  useEffect(() => {
    async function poll() {
      try {
        const [sr, er] = await Promise.all([fetch('/api/signals'), fetch('/api/pipeline-status')]);
        if (sr.ok) setSignals((await sr.json()).slice(0, 10));
        if (er.ok) {
          const list = await er.json();
          setExperiments(Object.fromEntries(list.map(e => [e.experiment_id, e])));
        }
      } catch {}
    }
    poll();
    const id = setInterval(poll, 2000);
    return () => clearInterval(id);
  }, []);

  // Poll learning feed
  useEffect(() => {
    async function poll() {
      try { const r = await fetch('/api/learning-feed'); if (r.ok) setFeed(await r.json()); } catch {}
    }
    poll();
    const id = setInterval(poll, 5000);
    return () => clearInterval(id);
  }, []);

  async function resetDemo() {
    setResetting(true);
    try { await fetch('/api/reset', { method:'POST' }); } catch {}
    window.location.reload();
  }

  async function triggerScenario(id) {
    setTrigState(p => ({...p, [id]:'loading'}));
    try {
      const r = await fetch(`/api/scenario/${id}/trigger`, { method:'POST' });
      setTrigState(p => ({...p, [id]: r.ok ? 'triggered' : 'idle'}));
      if (r.ok) setTimeout(() => setTrigState(p => ({...p, [id]:'idle'})), 2000);
    } catch { setTrigState(p => ({...p, [id]:'idle'})); }
  }

  const expList = Object.values(experiments);
  const SCENARIOS = [
    { id:1, label:'Dairy Drop' },
    { id:2, label:'Cart Abandonment' },
    { id:3, label:'Reorder Gap' },
  ];

  return (
    <div className="h-screen flex flex-col bg-gray-950 overflow-hidden">

      {/* ── Header ── */}
      <header className="h-14 bg-gray-900 border-b border-gray-800 flex items-center px-4 gap-3 flex-shrink-0">
        <div className="font-bold text-white text-sm whitespace-nowrap">⚡ ZapMart ExperimentOS</div>
        <div className="flex gap-2 flex-1 justify-center">
          {SCENARIOS.map(sc => {
            const ts = trigState[sc.id];
            return (
              <button key={sc.id} onClick={() => triggerScenario(sc.id)}
                disabled={ts==='loading' || ts==='triggered'}
                className={`text-xs px-3 py-1.5 rounded font-medium transition-all disabled:opacity-60
                  ${ts==='triggered' ? 'bg-green-700 text-white' : ts==='loading' ? 'bg-gray-600 text-gray-300' : 'bg-gray-700 hover:bg-gray-600 text-white'}`}>
                {ts==='triggered' ? `S${sc.id} Triggered ✓` : ts==='loading' ? 'Triggering…' : `Scenario ${sc.id}: ${sc.label}`}
              </button>
            );
          })}
        </div>
        <div className="flex items-center gap-3 flex-shrink-0">
          <div className="flex items-center gap-1.5">
            <div className={`w-2 h-2 rounded-full flex-shrink-0 ${sseOk ? 'bg-green-400 pulse-dot' : 'bg-red-500'}`} />
            <span className={`text-xs font-medium ${sseOk ? 'text-green-400' : 'text-red-400'}`}>
              {sseOk ? 'LIVE' : 'DISCONNECTED'}
            </span>
          </div>
          <button onClick={resetDemo} disabled={resetting}
            className="text-xs px-2 py-1 rounded bg-gray-700 hover:bg-gray-600 text-white disabled:opacity-50 transition-colors">
            {resetting ? 'Resetting…' : '↺ Reset'}
          </button>
        </div>
      </header>

      {/* ── 3-panel body ── */}
      <div className="flex flex-1 overflow-hidden">

        {/* Panel 1 — Signal Feed */}
        <div className="w-1/5 min-w-0 border-r border-gray-800 flex flex-col overflow-hidden">
          <div className="px-3 py-2 border-b border-gray-800 flex items-center gap-2 flex-shrink-0">
            <span className="text-xs font-semibold text-gray-300 uppercase tracking-wide">Signal Feed</span>
            <span className="bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full">{signals.length}</span>
          </div>
          <div className="flex-1 overflow-y-auto p-3">
            {signals.length===0
              ? <div className="text-xs text-gray-600 text-center mt-10 leading-relaxed">No signals yet.<br/>Click a scenario button<br/>to begin.</div>
              : signals.map(sig => <SignalCard key={sig.id || sig.created_at} sig={sig} />)
            }
          </div>
        </div>

        {/* Panel 2 — Pipeline Board */}
        <div className="flex-1 min-w-0 flex flex-col overflow-hidden border-r border-gray-800">
          <div className="px-3 py-2 border-b border-gray-800 flex-shrink-0">
            <span className="text-xs font-semibold text-gray-300 uppercase tracking-wide">Pipeline Board</span>
          </div>

          {/* Kanban — 7 equal columns, no horizontal scroll */}
          <div className="flex-1 overflow-y-auto p-2">
            <div className="flex gap-2 h-full">
              {STAGES.map(stage => {
                const cards = expList.filter(e => getStage(e) === stage);
                return (
                  <div key={stage} className="flex flex-col flex-1 min-w-0">
                    <div className="flex items-center gap-1.5 mb-2 px-0.5">
                      <span className="text-xs text-gray-500 uppercase font-semibold tracking-wider">{STAGE_LABEL[stage]}</span>
                      {cards.length > 0 && (
                        <span className="bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full leading-none">{cards.length}</span>
                      )}
                    </div>
                    <div className="space-y-2 flex-1">
                      {cards.map(exp => (
                        <ExperimentCard key={exp.experiment_id} exp={exp}
                          onViewContent={id => setModal({open:true, id})} />
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Learning Feed */}
          <div className="border-t border-gray-800 flex-shrink-0">
            <button onClick={() => setFeedOpen(o=>!o)}
              className="w-full px-3 py-2 flex items-center gap-2 hover:bg-gray-900 transition-colors">
              <span className="text-xs font-semibold text-gray-300 uppercase tracking-wide">📚 Learning Feed</span>
              <span className="bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full">{feed.length}</span>
              <span className="ml-auto text-gray-600 text-xs">{feedOpen ? '▼' : '▲'}</span>
            </button>
            {feedOpen && (
              <div className="max-h-28 overflow-y-auto">
                {feed.length===0
                  ? <div className="text-xs text-gray-600 px-3 py-2">No learnings yet.</div>
                  : feed.map((lf,i) => {
                    const isWin = lf.result==='WIN';
                    return (
                      <div key={i} className="flex items-center gap-2 text-xs px-3 py-1.5 border-b border-gray-800 last:border-0">
                        <span className="text-gray-300 truncate" style={{maxWidth:120}}>{(lf.intervention||'').replace(/_/g,' ')}</span>
                        <span className={`flex-shrink-0 px-1.5 py-0.5 rounded text-xs ${isWin ? 'bg-green-900 text-green-300' : 'bg-gray-800 text-gray-500'}`}>{lf.result}</span>
                        {lf.lift_pct != null && <span className={`flex-shrink-0 ${isWin ? 'text-green-400' : 'text-gray-500'}`}>+{lf.lift_pct}%</span>}
                        <span className="text-gray-600 truncate text-xs">{lf.experiment_id}</span>
                      </div>
                    );
                  })
                }
              </div>
            )}
          </div>
        </div>

        {/* Panel 3 — Agent Trace */}
        <div className="w-1/5 min-w-0 flex flex-col overflow-hidden">
          <div className="px-3 py-2 border-b border-gray-800 flex items-center gap-2 flex-shrink-0">
            <span className="text-xs font-semibold text-gray-300 uppercase tracking-wide">Agent Trace</span>
            <span className="bg-gray-700 text-gray-400 text-xs px-1.5 py-0.5 rounded-full">{trace.length}</span>
          </div>
          <div className="flex-1 overflow-y-auto p-3">
            {trace.length===0
              ? <div className="text-xs text-gray-600 text-center mt-10 leading-relaxed">Waiting for<br/>agent messages…</div>
              : trace.map((msg,i) => (
                  <TraceEntry key={msg._uid || i} msg={msg} isNew={newIds.has(msg._uid||'')} />
                ))
            }
            <div ref={traceEndRef} />
          </div>
        </div>

      </div>{/* end 3-panel */}

      {/* Content Modal */}
      {modal.open && <ContentModal experimentId={modal.id} onClose={() => setModal({open:false,id:null})} />}

    </div>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
