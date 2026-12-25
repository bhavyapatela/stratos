"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";

const STALL_LIMIT_SECONDS = 5;

export function HeroVideo({ children }: { children: ReactNode }) {
  const ref = useRef<HTMLVideoElement>(null);
  const [done, setDone] = useState(false);
  const [soundBlocked, setSoundBlocked] = useState(false);

  useEffect(() => {
    const video = ref.current;
    if (!video) return;
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let finished = false;
    let onScreen = true;
    let blocked = false;
    let lastTime = -1;
    let stalled = 0;

    const finish = () => {
      finished = true;
      video.pause();
      setSoundBlocked(false);
      setDone(true);
    };

    const play = async () => {
      video.muted = false;
      try {
        await video.play();
      } catch {
        if (finished) return;
        video.muted = true;
        blocked = true;
        setSoundBlocked(true);
        await video.play().catch(finish);
      }
    };

    const restartWithSound = () => {
      if (finished || !blocked) return;
      blocked = false;
      setSoundBlocked(false);
      video.muted = false;
      video.currentTime = 0;
      video.play().catch(finish);
    };

    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") finish();
      else restartWithSound();
    };

    const observer = new IntersectionObserver(([entry]) => {
      onScreen = entry.intersectionRatio >= 0.25;
      if (finished) return;
      if (!onScreen) video.pause();
      else if (video.paused && video.currentTime > 0) video.play().catch(finish);
    }, { threshold: [0, 0.25] });

    const watchdog = window.setInterval(() => {
      if (finished || !onScreen || document.hidden) return;
      stalled = video.currentTime === lastTime ? stalled + 1 : 0;
      lastTime = video.currentTime;
      if (stalled >= STALL_LIMIT_SECONDS) finish();
    }, 1000);

    video.addEventListener("ended", finish);
    video.addEventListener("error", finish);
    window.addEventListener("click", restartWithSound);
    window.addEventListener("keydown", onKey);

    if (reducedMotion.matches || video.error) finish();
    else {
      observer.observe(video);
      play();
    }

    return () => {
      finished = true;
      window.clearInterval(watchdog);
      observer.disconnect();
      video.pause();
      video.removeEventListener("ended", finish);
      video.removeEventListener("error", finish);
      window.removeEventListener("click", restartWithSound);
      window.removeEventListener("keydown", onKey);
    };
  }, []);

  return (
    <section className={`video-hero${done ? " is-done" : ""}`}>
      <video ref={ref} src="/video/hero.mp4" poster="/video/hero-poster.jpg" playsInline preload="auto" aria-hidden="true" tabIndex={-1} />
      {soundBlocked && <p className="hero-sound-hint">Click anywhere for sound</p>}
      <div className="hero-final">{children}</div>
      <noscript>
        <style>{".hero-final{opacity:1!important}"}</style>
      </noscript>
    </section>
  );
}
