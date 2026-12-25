import Link from "next/link";
import { CheckCircle2, CircleAlert } from "lucide-react";
import { VERIFIED_DISCOVERY } from "@/lib/constants";

const dataCategories = [
  ["Series metadata", "Series, tournaments, stages, teams and schedules from GRID Central Data."],
  ["Series state", "Scores, player statistics and game-level results from completed series."],
  ["Discovery method", "Cursor pagination ordered by scheduled start time."],
];

const limitations = [
  "Discovery totals are not the same as fully processed or validated match records.",
  "Series State was verified against one completed series; broader coverage remains unconfirmed.",
  "Player and agent comparisons use a validation sample while historical expansion continues.",
];

export default function ResearchPage() {
  return (
    <div className="intelligence-route research-route">
      <header className="route-heading">
        <h1>Data sources and method</h1>
        <p>Review where STRATOS gets its data, what has been checked and what the current totals mean.</p>
      </header>

      <section className="research-source">
        <div className="source-title"><span className="source-mark"><CheckCircle2 size={18} /></span><div><h2>GRID Open Access</h2><p>Central Data and Series State APIs</p></div></div>
        <p className="source-status"><i /> Both connections verified</p>
      </section>

      <div className="research-columns">
        <section className="research-list">
          <h2>Available records</h2>
          <ul>{dataCategories.map(([title, description]) => <li key={title}><span><CheckCircle2 size={15} /></span><div><h3>{title}</h3><p>{description}</p></div></li>)}</ul>
        </section>
        <section className="coverage-panel">
          <h2>Accessible coverage</h2>
          <div><span>VALORANT series in index</span><strong>{VERIFIED_DISCOVERY.accessibleSeries.toLocaleString()}</strong></div>
          <div><span>Earliest series</span><strong>{VERIFIED_DISCOVERY.earliestSeriesDate}</strong></div>
          <div><span>Latest scheduled</span><strong>{VERIFIED_DISCOVERY.latestSeriesDate}</strong></div>
          <p>Discovery figures describe the accessible index, not analyzed match counts.</p>
        </section>
      </div>

      <section className="limitations-panel">
        <div><CircleAlert size={18} /><div><h2>Limits of the current analysis</h2><p>Use these notes when comparing samples or interpreting coverage.</p></div></div>
        <ul>{limitations.map((limitation) => <li key={limitation}>{limitation}</li>)}</ul>
        <Link href="/meta-intelligence" className="route-inline-link">Open the sample analysis</Link>
      </section>
    </div>
  );
}
