import Link from "next/link";
import { Swords, UserRound, Users } from "lucide-react";

const modules = [
  { icon: Swords, number: "01", title: "Meta intelligence", planned: false, copy: "Compare agent appearances and map picks in the validation sample.", href: "/meta-intelligence" },
  { icon: Users, number: "02", title: "Team intelligence", planned: true, copy: "Series results, round performance and per-map records.", href: "/team-intelligence" },
  { icon: UserRound, number: "03", title: "Player intelligence", planned: true, copy: "Series appearances, roster activity and player-level agent use.", href: "/player-intelligence" },
];

export function ModuleList() {
  return (
    <div className="module-grid">
      {modules.map(({ icon: Icon, number, title, planned, copy, href }) => (
        <Link href={href} className="module-tile" key={number} data-reveal>
          <span className="module-number">{number}</span>
          <span className="module-icon"><Icon size={19} strokeWidth={1.5} /></span>
          <h3>{title}{planned && <span className="planned-tag">Planned</span>}</h3>
          <p>{copy}</p>
          <span className="module-link">{planned ? "Preview" : "Explore"}</span>
        </Link>
      ))}
    </div>
  );
}
