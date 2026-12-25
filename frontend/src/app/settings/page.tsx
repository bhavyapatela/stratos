import { SlidersHorizontal } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="intelligence-route settings-route">
      <header className="route-heading">
        <h1>Settings</h1>
        <p>Application preferences and configuration.</p>
      </header>
      <section className="settings-empty">
        <SlidersHorizontal size={20} />
        <div><h2>No preferences to change yet</h2><p>Settings will appear here when configurable platform options are available.</p></div>
      </section>
    </div>
  );
}
