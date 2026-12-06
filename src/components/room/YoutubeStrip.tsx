'use client';

import { useEffect, useRef, useState } from 'react';
import type { Locale } from '@/i18n/types';
import type { YtVideo } from '@/lib/youtube';

type Cover = { src: string; alt: string };
type Labels = { prev: string; next: string; short: string };

/*
 * The YouTube videos in the "In TV" card: a row that scrolls sideways (finger, trackpad or the arrows).
 * It asks /api/youtube for the channel's latest videos, so a new upload shows up by itself within the hour.
 * Until the list arrives, or if YouTube does not answer, it shows the fixed covers.
 */
export function YoutubeStrip({ covers, locale, t }: { covers: Cover[]; locale: Locale; t: Labels }) {
  const [videos, setVideos] = useState<YtVideo[] | null>(null);
  const [edge, setEdge] = useState({ start: true, end: false });
  const row = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetch('/api/youtube/')
      .then((r) => (r.ok ? r.json() : { videos: [] }))
      .then((d: { videos?: YtVideo[] }) => setVideos(d.videos ?? []))
      .catch(() => setVideos([]));
  }, []);

  const update = () => {
    const el = row.current;
    if (!el) return;
    setEdge({ start: el.scrollLeft < 4, end: el.scrollLeft + el.clientWidth > el.scrollWidth - 4 });
  };

  useEffect(() => {
    const el = row.current;
    if (!el) return;
    update();
    window.addEventListener('resize', update);
    return () => window.removeEventListener('resize', update);
  }, [videos]);

  const step = (dir: 1 | -1) => row.current?.scrollBy({ left: dir * row.current.clientWidth * 0.8, behavior: 'smooth' });
  const date = (iso: string) => new Date(iso).toLocaleDateString(locale === 'it' ? 'it-IT' : 'en-GB', { day: 'numeric', month: 'short', year: 'numeric' });

  const list = videos && videos.length > 0 ? videos : null;
  return (
    <div className="ytstrip">
      <div className="ys-row" ref={row} onScroll={update}>
        {list
          ? list.map((v) => (
              <a key={v.id} className="ys-card" href={v.short ? `https://www.youtube.com/shorts/${v.id}` : `https://www.youtube.com/watch?v=${v.id}`} target="_blank" rel="noopener">
                <span className="ys-thumb">
                  <img src={`https://i.ytimg.com/vi/${v.id}/mqdefault.jpg`} alt="" loading="lazy" width={320} height={180} />
                  {v.short && <span className="ys-badge">{t.short}</span>}
                </span>
                <b>{v.title}</b>
                <small>{date(v.published)}</small>
              </a>
            ))
          : covers.map((c) => (
              <span key={c.src} className="ys-card">
                <span className="ys-thumb">
                  <img src={c.src} alt={c.alt} loading="lazy" width={1280} height={720} />
                </span>
              </span>
            ))}
      </div>
      <div className="ys-arrows">
        <button type="button" onClick={() => step(-1)} disabled={edge.start} aria-label={t.prev}>◀</button>
        <button type="button" onClick={() => step(1)} disabled={edge.end} aria-label={t.next}>▶</button>
      </div>
    </div>
  );
}
