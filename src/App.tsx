import { FormEvent, useState } from 'react';

type Analysis = {
  score: number;
  level: 'safe' | 'suspicious' | 'dangerous';
  indicators: string[];
  recommendation: string;
};

function inspectLocally(text: string): Analysis {
  const value = text.toLowerCase();
  const indicators: string[] = [];
  let score = 0;
  if (value.includes('http://')) { indicators.push('Uses unencrypted HTTP'); score += 30; }
  if (value.includes('@')) { indicators.push('Contains an @ symbol that may obscure a link destination'); score += 20; }
  if (/\.(zip|exe|scr)(?:\b|\/)/i.test(text)) { indicators.push('Contains a potentially dangerous file extension'); score += 30; }
  if (/\b(urgent|verify|suspended|confirm|prize|winner)\b/i.test(text)) { indicators.push('Uses urgent or prize related wording'); score += 25; }
  if (/\.(tk|ml|ga|cf|gq)(?:\b|\/)/i.test(text)) { indicators.push('Uses a domain ending often abused for phishing'); score += 20; }
  score = Math.min(score, 100);
  const level = score >= 80 ? 'dangerous' : score >= 40 ? 'suspicious' : 'safe';
  const recommendation = level === 'dangerous'
    ? 'High risk indicators found. Do not open links or attachments; report the message.'
    : level === 'suspicious'
      ? 'Check the sender and destination through a trusted channel before acting.'
      : 'No listed warning signs were found. This scan cannot guarantee that content is safe.';
  if (indicators.length === 0) indicators.push('No listed warning signs were found');
  return { score, level, indicators, recommendation };
}

export default function App() {
  const [kind, setKind] = useState<'url' | 'email'>('url');
  const [content, setContent] = useState('');
  const [useBackend, setUseBackend] = useState(false);
  const [backendUrl, setBackendUrl] = useState('http://127.0.0.1:8000');
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function scan(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = content.trim();
    if (!text) { setError('Paste a URL or email text to scan.'); return; }
    setError('');
    setAnalysis(null);
    setLoading(true);
    try {
      if (useBackend) {
        const response = await fetch(`${backendUrl.replace(/\/$/, '')}/analyze`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text, type: kind }),
        });
        if (!response.ok) throw new Error(`Analysis service returned HTTP ${response.status}`);
        setAnalysis(await response.json() as Analysis);
      } else {
        setAnalysis(inspectLocally(text));
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not analyze this content.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <header className="hero">
        <span className="eyebrow">PHISHING RISK CHECK</span>
        <h1>Pause before you click.</h1>
        <p>Review a suspicious link or message for common phishing warning signs.</p>
      </header>
      <section className="panel">
        <form onSubmit={scan}>
          <label htmlFor="content">Content to inspect</label>
          <div className="controls">
            <select aria-label="Content type" value={kind} onChange={(event) => setKind(event.target.value as 'url' | 'email')}>
              <option value="url">URL</option>
              <option value="email">Email or message</option>
            </select>
            <button disabled={loading}>{loading ? 'Checking…' : 'Check content'}</button>
          </div>
          <textarea id="content" value={content} onChange={(event) => setContent(event.target.value)} rows={7} maxLength={12000} placeholder={kind === 'url' ? 'Paste a URL here' : 'Paste the message text here'} />
          <p className="hint">Avoid pasting passwords, access codes, or other sensitive information.</p>
          <label className="backend-toggle"><input type="checkbox" checked={useBackend} onChange={(event) => setUseBackend(event.target.checked)} /> Use local FastAPI analysis service</label>
          {useBackend && <label className="backend-url">Backend URL<input value={backendUrl} onChange={(event) => setBackendUrl(event.target.value)} /></label>}
          {error && <p className="error" role="alert">{error}</p>}
        </form>
      </section>
      {analysis && <section className={`result ${analysis.level}`} aria-live="polite">
        <div className="result-heading"><div><span className="eyebrow">SCAN RESULT</span><h2>{analysis.level[0].toUpperCase() + analysis.level.slice(1)} risk</h2></div><strong>{analysis.score}/100</strong></div>
        <p>{analysis.recommendation}</p>
        <h3>Signals</h3>
        <ul>{analysis.indicators.map((item) => <li key={item}>{item}</li>)}</ul>
        <p className="hint">A low score is not proof that a message is legitimate. Verify unexpected requests independently.</p>
      </section>}
      <footer>PhishDetect scans text you provide. It does not open links or attachments.</footer>
    </main>
  );
}
