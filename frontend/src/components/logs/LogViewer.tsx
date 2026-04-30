import type { RunEvent, RunSummary } from "../../types/run";

export function LogViewer({
  latestRun,
  events
}: {
  latestRun: RunSummary | undefined;
  events: RunEvent[];
}) {
  return (
    <section className="log-panel">
      <div className="panel-title-row">
        <h2>Run Timeline</h2>
        {latestRun ? <span className="run-id">{latestRun.runId}</span> : null}
      </div>

      {events.length === 0 ? (
        <p className="muted">No run events yet.</p>
      ) : (
        <ol className="event-list">
          {events.map((event, index) => (
            <li key={`${event.timestamp}-${index}`}>
              <div className="event-meta">
                <span>{event.level}</span>
                <time>{new Date(event.timestamp).toLocaleTimeString()}</time>
              </div>
              <p>{event.message}</p>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

