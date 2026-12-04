import { useCallback, useEffect, useState } from "react";
import { serviceMessage, displayCopy } from "./presentation";
const API = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api/v1";
const rupees = (value) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(Number(value));
const dated = (value) =>
  new Date(value).toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "short",
  }) + " IST";
async function request(path, body) {
  const response = await fetch(
    API + path,
    body
      ? {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Idempotency-Key": crypto.randomUUID(),
          },
          body: JSON.stringify(body),
        }
      : {},
  );
  const data = await response.json();
  if (!response.ok)
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check your research brief and try again.",
    );
  return data;
}
function exportReport(report) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = `india-research-${report.id.slice(0, 8)}.json`;
  link.click();
  URL.revokeObjectURL(url);
}
export default function MarketResearch({ health, reportId, home = false }) {
  const [brief, setBrief] = useState({
    query: "",
    audience: "Young adults and first-time online buyers",
    region: "All India",
    language: "English",
    max_price: "2000",
  });
  const [signals, setSignals] = useState(null);
  const [reports, setReports] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const report = reports.find((r) => r.id === reportId);
  const reload = useCallback(async () => {
    setReports(await request("/research"));
    setLoading(false);
  }, []);
  useEffect(() => {
    let mounted = true;
    request("/trends")
      .then((s) => {
        if (mounted) setSignals(s);
      })
      .catch(() => {
        if (mounted)
          setSignals({
            status: "unavailable",
            signals: [],
            note: "The live trend feed could not be reached.",
          });
      });
    reload().catch((e) => {
      if (mounted) {
        setError(serviceMessage(e.message));
        setLoading(false);
      }
    });
    return () => {
      mounted = false;
    };
  }, [reload]);
  const pending = reports.some((r) => ["QUEUED", "RUNNING"].includes(r.status));
  useEffect(() => {
    if (!pending) return;
    const id = setInterval(
      () => reload().catch((e) => setError(serviceMessage(e.message))),
      1800,
    );
    return () => clearInterval(id);
  }, [pending, reload]);
  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const r = await request("/research", brief);
      await reload();
      window.location.hash = `discover/${r.id}`;
    } catch (e) {
      setError(serviceMessage(e.message));
    } finally {
      setBusy(false);
    }
  };
  const retry = async () => {
    setBusy(true);
    setError("");
    try {
      await request(`/research/${report.id}/retry`, {});
      await reload();
    } catch (e) {
      setError(serviceMessage(e.message));
    } finally {
      setBusy(false);
    }
  };
  if (reportId)
    return (
      <>
        <a className="back-link" href="#discover">
          ← New research brief
        </a>
        <div className="page-heading inner-heading">
          <div>
            <span className="eyebrow">
              INDIA RESEARCH / {reportId.slice(0, 8).toUpperCase()}
            </span>
            <h1>{report?.input.query || "Research report"}</h1>
            <p>
              {report
                ? `${report.input.region} · ${report.input.language} · retail budget ${rupees(report.input.max_price)}`
                : "Loading your saved report…"}
            </p>
          </div>
          {report?.result && (
            <button
              className="button secondary"
              onClick={() => exportReport(report)}
            >
              Export research ↓
            </button>
          )}
        </div>
        {error && (
          <div className="banner error" role="alert">
            {error}
          </div>
        )}
        {!report && !loading && (
          <div className="panel">
            Report not found. <a href="#discover">Create a research brief.</a>
          </div>
        )}
        {report && ["QUEUED", "RUNNING"].includes(report.status) && (
          <div className="processing" role="status">
            <span className="spinner" />
            <div>
              <strong>Researching your corner of India.</strong>
              <p>
                Reviewing search signals and product opportunities. Your report
                is saved automatically.
              </p>
            </div>
          </div>
        )}
        {report?.status === "FAILED" && (
          <div className="banner error" role="alert">
            <span>{serviceMessage(report.error)}</span>
            <button
              className="button secondary"
              disabled={busy}
              onClick={retry}
            >
              Retry research
            </button>
          </div>
        )}
        {report?.result && (
          <>
            <div className="report-meta">
              <span className="india-chip">INDIA / INR</span>
              <span>{dated(report.completed_at)}</span>
            </div>
            <section className="panel report-overview">
              <span className="eyebrow">THE RESEARCH TAKE</span>
              <h2>Where the opportunity might be.</h2>
              <p>
                {report.mode === "demo"
                  ? "Illustrative report. These sample ideas are not tailored to your brief."
                  : report.result.summary}
              </p>
              <div className="insight">
                <p>{displayCopy(report.result.market_caveat)}</p>
              </div>
              <small>
                Feed status: {report.sources.status} · retrieved{" "}
                {dated(report.sources.fetched_at)}. Prices below are testing
                hypotheses, not verified quotes.
              </small>
            </section>
            <div className="idea-grid">
              {report.result.ideas.map((idea, i) => (
                <article className="panel idea-card" key={`${i}-${idea.name}`}>
                  <div className="idea-top">
                    <span className="idea-number">0{i + 1}</span>
                    <span className="tag">{idea.evidence_status}</span>
                  </div>
                  <span className="eyebrow">{idea.category}</span>
                  <h2>{idea.name}</h2>
                  <a className="button secondary" href={`#sell/new?report=${report.id}&idea=${i}`}>Select product → Selling studio</a>
                  <a className="button secondary" href={`#voice?product=${encodeURIComponent(idea.name)}`}>Analyse customer reviews ↗</a>
                  <p>{idea.rationale}</p>
                  <div className="idea-price">
                    <div>
                      <small>Suggested retail test range</small>
                      <strong>
                        {rupees(idea.price_low)} – {rupees(idea.price_high)}
                      </strong>
                    </div>
                    <span>
                      INR
                      <br />
                      Hypothesis
                    </span>
                  </div>
                  <dl className="idea-details">
                    <dt>Who it could work for</dt>
                    <dd>{idea.audience}</dd>
                    <dt>Trend assessment</dt>
                    <dd>{idea.trend_assessment}</dd>
                    <dt>Seasonal context</dt>
                    <dd>{idea.seasonality}</dd>
                    <dt>Indian sourcing direction</dt>
                    <dd>{idea.sourcing_direction}</dd>
                  </dl>
                  <div className="origin-note">{idea.origin_status}</div>
                  <h4>What could go wrong</h4>
                  <ul className="risk-list">
                    {idea.risks.map((s, j) => (
                      <li key={j}>{s}</li>
                    ))}
                  </ul>
                  <h4>Validate before you invest</h4>
                  <ol className="validation-list">
                    {idea.validation_steps.map((s, j) => (
                      <li key={j}>{s}</li>
                    ))}
                  </ol>
                  {idea.evidence_ids.length > 0 && (
                    <div className="idea-sources">
                      <strong>Cited search signals</strong>
                      {idea.evidence_ids.map((id) => {
                        const s = report.sources.signals.find(
                          (s) => s.id === id,
                        );
                        return s ? (
                          <a
                            key={id}
                            href={s.url}
                            target="_blank"
                            rel="noreferrer"
                          >
                            {s.title} ↗ <small>{dated(s.published_at)}</small>
                          </a>
                        ) : null;
                      })}
                      <small>
                        These citations establish search attention, not product
                        sales.
                      </small>
                    </div>
                  )}
                  <div className="idea-links">
                    <a
                      target="_blank"
                      rel="noreferrer"
                      href={`https://trends.google.com/trends/explore?geo=IN&q=${encodeURIComponent(idea.name)}`}
                    >
                      Check Google Trends India ↗
                    </a>
                    <a
                      target="_blank"
                      rel="noreferrer"
                      href={`https://www.amazon.in/s?k=${encodeURIComponent(idea.name)}`}
                    >
                      Research marketplace offers ↗
                    </a>
                  </div>
                </article>
              ))}
            </div>
          </>
        )}
      </>
    );
  return (
    <>
      <div className="page-heading india-heading">
        <div>
          <span className="eyebrow">DROPFLOW INDIA · PRODUCT INTELLIGENCE</span>
          <h1>Research your next product.</h1>
          <p>Market signals and considered insights for Indian commerce.</p>
        </div>
      </div>
      <div className="market-layout">
        <section className="research-brief">
          <span className="eyebrow">NEW RESEARCH</span>
          <h2>Start with an idea.</h2>
          <p>
            Choose a niche, audience and budget. We’ll help you explore the
            possibilities.
          </p>
          <form onSubmit={submit}>
            <label className="brief-query">
              Your product or niche
              <input
                required
                minLength={3}
                maxLength={300}
                value={brief.query}
                onChange={(e) => setBrief({ ...brief, query: e.target.value })}
                placeholder="e.g. affordable festive gifting for Indian homes"
              />
            </label>
            <div className="suggestion-chips">
              {[
                "Festive home decor",
                "Everyday essentials",
                "Indian artisan gifts",
                "Small kitchen upgrades",
              ].map((q) => (
                <button
                  type="button"
                  key={q}
                  onClick={() => setBrief({ ...brief, query: q })}
                >
                  {q} ↗
                </button>
              ))}
            </div>
            <div className="form-grid">
              <label>
                Target audience
                <input
                  required
                  minLength={3}
                  maxLength={200}
                  value={brief.audience}
                  onChange={(e) =>
                    setBrief({ ...brief, audience: e.target.value })
                  }
                />
              </label>
              <label>
                Retail budget per product (₹)
                <input
                  required
                  type="number"
                  min="100"
                  max="100000"
                  step="1"
                  value={brief.max_price}
                  onChange={(e) =>
                    setBrief({ ...brief, max_price: e.target.value })
                  }
                />
              </label>
              <label>
                Market focus
                <select
                  value={brief.region}
                  onChange={(e) =>
                    setBrief({ ...brief, region: e.target.value })
                  }
                >
                  {[
                    "All India",
                    "Metro cities",
                    "Tier 2 & 3 cities",
                    "North India",
                    "South India",
                    "West India",
                    "East India",
                  ].map((r) => (
                    <option key={r}>{r}</option>
                  ))}
                </select>
              </label>
              <label>
                Research language
                <select
                  value={brief.language}
                  onChange={(e) =>
                    setBrief({ ...brief, language: e.target.value })
                  }
                >
                  {["English", "Hindi", "Hinglish"].map((l) => (
                    <option key={l}>{l}</option>
                  ))}
                </select>
              </label>
            </div>
            {error && (
              <p className="form-error" role="alert">
                {error}
              </p>
            )}
            <div className="brief-footer">
              <span>
                {health?.mode === "demo"
                  ? "Illustrative report · sample data"
                  : "Your research is saved automatically."}
              </span>
              <button className="button primary" disabled={busy}>
                {busy ? "Starting…" : "Start research →"}
              </button>
            </div>
          </form>
        </section>
        <aside className="search-pulse">
          <div className="section-heading">
            <div>
              <span className="eyebrow">GOOGLE TRENDS · IN</span>
              <h2>Search interest</h2>
            </div>
            <span className="pulse-dot" />
          </div>
          <p>
            Recent searches in India. Search attention does not establish
            product demand.
          </p>
          {!signals ? (
            <div className="pulse-empty">Fetching public search signals…</div>
          ) : signals.signals.length ? (
            <ol>
              {signals.signals.slice(0, 4).map((s, i) => (
                <li key={s.id}>
                  <span>{String(i + 1).padStart(2, "0")}</span>
                  <div>
                    <a href={s.url} target="_blank" rel="noreferrer">
                      {s.title} ↗
                    </a>
                    <small>
                      {s.approximate_searches} searches ·{" "}
                      {dated(s.published_at)}
                    </small>
                  </div>
                </li>
              ))}
            </ol>
          ) : (
            <div className="pulse-empty">
              No recent search signals are available. Please check again later.
            </div>
          )}
          {signals?.fetched_at && (
            <small className="pulse-date">
              Updated {dated(signals.fetched_at)}
            </small>
          )}
          <a
            className="pulse-source"
            href="https://trends.google.com/trending?geo=IN"
            target="_blank"
            rel="noreferrer"
          >
            Explore Google Trends India ↗
          </a>
        </aside>
      </div>
      {health?.mode === "live" && !health.llm_configured && (
        <p className="availability-note" role="status">
          Personalized research is currently unavailable. You can still explore
          market signals and your saved reports.
        </p>
      )}
      <section className="panel">
        <div className="section-heading">
          <h2>Saved research</h2>
          <a href="#sell">Open selling studio ↗</a>
        </div>
        {reports.length ? (
          <div className="research-shelf">
            {reports.slice(0, home ? 4 : 20).map((r) => (
              <a key={r.id} href={`#discover/${r.id}`}>
                <div>
                  <strong>{r.input.query}</strong>
                  <small>
                    {r.input.region} · {rupees(r.input.max_price)} ·{" "}
                    {dated(r.created_at)}
                  </small>
                </div>
                <span className={`badge badge-${r.status.toLowerCase()}`}>
                  {r.status.replaceAll("_", " ").toLowerCase()} ↗
                </span>
              </a>
            ))}
          </div>
        ) : (
          <p>
            {loading
              ? "Loading saved research…"
              : "Your reports will appear here. Start with a research brief above."}
          </p>
        )}
      </section>
    </>
  );
}
