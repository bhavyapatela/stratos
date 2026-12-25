"use client";

import { useMemo, useState } from "react";
import { Map as MapIcon, Swords } from "lucide-react";
import {
  LiquidTabs,
  LiquidTabsList,
  LiquidTabsTrigger,
} from "@/components/ui/liquid-tabs";
import { LiquidSlider } from "@/components/ui/liquid-slider";
import { LiquidSwitch } from "@/components/ui/liquid-switch";

type Datum = { name: string; value: number; count: number; note?: string };

export function LandingAnalytics({
  agents,
  maps,
}: {
  agents: Datum[];
  maps: Datum[];
}) {
  const [range, setRange] = useState([0]);
  const [showCounts, setShowCounts] = useState(true);
  const [view, setView] = useState("agents");
  const rows = view === "agents" ? agents : maps;
  const visible = useMemo(
    () => rows.filter((item) => item.value >= range[0]).slice(0, 7),
    [rows, range],
  );

  return (
    <div className="analytics-console" data-animate="console">
      <div className="analytics-toolbar">
        <div className="analytics-live">January 2026 sample</div>
        <LiquidTabs value={view} onValueChange={setView} className="analytics-tabs">
          <LiquidTabsList size="small" tint="rgba(230,0,38,.45)" className="analytics-tabs-list">
            <LiquidTabsTrigger value="agents"><Swords size={12} /> Agents</LiquidTabsTrigger>
            <LiquidTabsTrigger value="maps"><MapIcon size={12} /> Maps</LiquidTabsTrigger>
          </LiquidTabsList>
        </LiquidTabs>
        <label className="count-toggle"><span>Show sample counts</span><LiquidSwitch checked={showCounts} onCheckedChange={setShowCounts} tint="#E60026" size="small" aria-label="Show sample counts" /></label>
      </div>
      <div className="analytics-main">
        <div className="chart-caption"><div><h3>{view === "agents" ? "Agent appearances" : "Map picks"}</h3><p>{view === "agents" ? "Share of player-game appearances" : "Share of games in the sample"}</p></div><span className="chart-unit">{showCounts ? "Share and count" : "Percentage share"}</span></div>
        <div className="bar-chart" aria-label={view === "agents" ? "Agent appearance share in research sample" : "Map popularity in research sample"}>
          {visible.map((item, index) => <div className="bar-row" key={item.name}>
            <span className="bar-rank">0{index + 1}</span><span className="bar-name">{item.name}</span>
            <div className="bar-track"><span style={{ width: `${Math.max(4, (item.value / (view === "agents" ? 12 : 20)) * 100)}%` }} /></div>
            <strong>{item.value.toFixed(1)}<small>%</small></strong>{showCounts && <span className="bar-count">{item.count.toLocaleString()}</span>}
          </div>)}
          {visible.length === 0 && <p className="empty-filter">No values meet this threshold. Adjust the filter to explore the sample.</p>}
        </div>
        <div className="chart-controls"><span>Minimum share: <b>{range[0] === 0 ? "All results" : `${range[0]}% and above`}</b></span><LiquidSlider value={range} onValueChange={setRange} min={0} max={view === "agents" ? 12 : 20} step={1} aria-label="Minimum share filter" tint="#E60026" className="analytics-slider" /></div>
        <div className="chart-footnote"><span>Top seven shown. {view === "agents" ? "Count is player-game appearances." : "Count is number of games."}</span><span>Based on the validation sample</span></div>
      </div>
    </div>
  );
}
