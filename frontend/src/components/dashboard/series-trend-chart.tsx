import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

// Illustrative layout only — not derived from processed match data.
const MOCK_POINTS = [12, 18, 15, 22, 28, 24, 31, 27, 35, 40, 37, 44];

function buildPath(points: number[], width: number, height: number) {
  const max = Math.max(...points);
  const min = Math.min(...points);
  const range = max - min || 1;
  const step = width / (points.length - 1);

  return points
    .map((value, index) => {
      const x = index * step;
      const y = height - ((value - min) / range) * height;
      return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

export function SeriesTrendChart() {
  const width = 480;
  const height = 120;
  const path = buildPath(MOCK_POINTS, width, height);

  return (
    <Card className="flex h-full flex-col">
      <CardHeader>
        <div>
          <CardTitle>Historical Series Volume</CardTitle>
          <CardDescription>Layout placeholder for discovery trend over time</CardDescription>
        </div>
        <Badge variant="outline">Mock layout data</Badge>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col justify-between">
        <svg
          viewBox={`0 0 ${width} ${height}`}
          className="h-28 w-full"
          preserveAspectRatio="none"
        >
          {[0.25, 0.5, 0.75].map((fraction) => (
            <line
              key={fraction}
              x1={0}
              x2={width}
              y1={height * fraction}
              y2={height * fraction}
              stroke="var(--border-subtle)"
              strokeWidth={1}
            />
          ))}
          <path
            d={path}
            fill="none"
            stroke="var(--accent)"
            strokeWidth={1.5}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d={`${path} L${width},${height} L0,${height} Z`}
            fill="var(--accent)"
            opacity={0.06}
          />
        </svg>
        <p className="mt-3 text-[11px] text-muted-foreground">
          Chart shape is for layout demonstration only and does not represent
          verified series counts.
        </p>
      </CardContent>
    </Card>
  );
}
