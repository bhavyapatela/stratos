export const NAV_ITEMS = [
  { label: "Overview", href: "/" },
  { label: "Meta Intelligence", href: "/meta-intelligence" },
  { label: "Team Intelligence", href: "/team-intelligence" },
  { label: "Player Intelligence", href: "/player-intelligence" },
  { label: "Research / Data Sources", href: "/research" },
  { label: "Settings", href: "/settings" },
] as const;

/**
 * Verified discovery figures from GRID Open Access (Central Data + Series State).
 * Sources: docs/historical_dataset_assessment.md (VALORANT series count,
 * title.id = 6) and docs/data_availability_report.md (dates, connections).
 * These are index results, including scheduled and test series, not
 * completed-match counts or fully processed records.
 */
export const VERIFIED_DISCOVERY = {
  accessibleSeries: 7226,
  historicalCoverageStart: "May 2022",
  earliestSeriesDate: "2022-05-09",
  latestSeriesDate: "2026-12-20",
  lastDiscoveryDate: "2026-12-13",
  centralDataStatus: "connected" as const,
  seriesStateStatus: "connected" as const,
  titlesObserved: ["Valorant", "League of Legends"],
};
