'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import type { Dictionary, Locale } from '@/i18n/types';
import { TV_CHANNELS as ALL_CHANNELS, released, rifattoFromYoutube, type TvEpisode } from '@/content/tv';
import type { YtVideo } from '@/lib/youtube';

/*
 * The remote under the TV card: pick a channel and an episode, turn the sound on, or watch it big.
 * It drives the TV in the room (#tvclip and its YouTube-style title, in RoomStage); Room.tsx still decides
 * when the TV is on (when you get close to the weekend chapter: #tvclip gets the class `on`).
 * "Rifatto" comes from the YouTube channel (/api/youtube): a new episode shows up by itself, and the TV tunes to the latest one.
 * Episodes with a `yt` id and no file of their own play on the TV through YouTube's player, muted, in a loop.
 */
const ytEmbed = (id: string, params: string) => `https://www.youtube-nocookie.com/embed/${id}?${params}&playsinline=1&rel=0&modestbranding=1&enablejsapi=1`;
const ytCommand = (frame: HTMLIFrameElement | null, func: string) =>
  frame?.contentWindow?.postMessage(JSON.stringify({ event: 'command', func, args: [] }), '*');

export function TvRemote({ t, locale }: { t: Dictionary['weekend']['remote']; locale: Locale }) {
  const [ch, setCh] = useState(0);
  const [ep, setEp] = useState(0);
  const [sound, setSound] = useState(false);
  const [rifatto, setRifatto] = useState<TvEpisode[] | null>(null);
  const [tvOn, setTvOn] = useState(false);
  const [player, setPlayer] = useState<HTMLElement | null>(null);
  const [bigOpen, setBigOpen] = useState(false);
  /* the time is read in the browser, after the first render, so the server and the browser render the same list */
  const [now, setNow] = useState<number | null>(null);
  useEffect(() => setNow(Date.now()), []);
  const TV_CHANNELS = ALL_CHANNELS.map((c) => released(c.id === 'rifatto' && rifatto ? { ...c, episodes: rifatto } : c, now));
  const big = useRef<HTMLDialogElement>(null);
  const bigVideo = useRef<HTMLVideoElement>(null);
  const tvFrame = useRef<HTMLIFrameElement>(null);
  const row = useRef<HTMLDivElement>(null);
  const first = useRef(true);
  const soundRef = useRef(sound);
  soundRef.current = sound;
  const channel = TV_CHANNELS[ch];
  const epIdx = Math.min(ep, channel.episodes.length - 1);
  const episode = channel.episodes[epIdx];
  const onYoutube = !!episode.yt && !episode.tv;
  const epLabel = (x: TvEpisode) => x.label?.[locale] ?? `ep. ${x.n}`;
  const label = (c: number, e: number) => {
    const x = TV_CHANNELS[c].episodes[Math.min(e, TV_CHANNELS[c].episodes.length - 1)];
    return `${TV_CHANNELS[c].name} · ${epLabel(x)}: ${x.title[locale]}`;
  };

  /* the channel's videos: "Rifatto" becomes the full series, and the TV starts on the newest episode */
  useEffect(() => {
    fetch('/api/youtube/')
      .then((r) => (r.ok ? r.json() : { videos: [] }))
      .then((d: { videos?: YtVideo[] }) => {
        const eps = rifattoFromYoutube(d.videos ?? [], ALL_CHANNELS[0].episodes);
        if (!eps) return;
        setRifatto(eps);
        setEp((e) => (ch === 0 ? eps.length - 1 : e));
      })
      .catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /* where the TV screen is, and whether Room.tsx has it on */
  useEffect(() => {
    const clip = document.querySelector<HTMLVideoElement>('#tvclip');
    if (!clip) return;
    setPlayer(clip.closest<HTMLElement>('.tvplayer'));
    const check = () => setTvOn(clip.classList.contains('on'));
    check();
    const mo = new MutationObserver(check);
    mo.observe(clip, { attributes: true, attributeFilter: ['class'] });
    return () => mo.disconnect();
  }, []);

  const count = channel.episodes.length;
  const next = useCallback(() => setEp((e) => (e + 1) % count), [count]);
  const prev = () => setEp((e) => (e - 1 + count) % count);

  /* tune the TV in the room to the chosen episode (not on first render: the page ships with Rifatto already on) */
  useEffect(() => {
    const clip = document.querySelector<HTMLVideoElement>('#tvclip');
    const title = document.querySelector<HTMLElement>('#ytTitleText');
    if (title) title.textContent = label(ch, ep);
    if (!clip) return;
    clip.loop = count === 1;
    if (first.current) { first.current = false; return; }
    if (onYoutube) {
      /* YouTube's player plays it on top: the TV's own video stays empty */
      clip.pause();
      clip.removeAttribute('src');
      clip.load();
      return;
    }
    clip.src = episode.tv;
    if (clip.classList.contains('on')) clip.play()?.catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ch, ep, rifatto, now]);

  /* the previews follow the remote: the current episode slides to the middle of the row */
  useEffect(() => {
    const r = row.current, el = r?.querySelector<HTMLElement>('.on');
    if (r && el) r.scrollTo({ left: el.offsetLeft - (r.clientWidth - el.clientWidth) / 2, behavior: 'smooth' });
  }, [ch, epIdx, rifatto, now]);

  /* a channel with several episodes plays them in a row */
  useEffect(() => {
    const clip = document.querySelector<HTMLVideoElement>('#tvclip');
    if (!clip) return;
    clip.addEventListener('ended', next);
    return () => clip.removeEventListener('ended', next);
  }, [next]);

  useEffect(() => {
    const clip = document.querySelector<HTMLVideoElement>('#tvclip');
    if (clip) clip.muted = !sound;
    ytCommand(tvFrame.current, sound ? 'unMute' : 'mute');
  }, [sound]);

  const openBig = () => {
    const d = big.current;
    if (!d) return;
    document.querySelector<HTMLVideoElement>('#tvclip')?.pause();
    setBigOpen(true);
    d.showModal();
    const v = bigVideo.current;
    if (v && !onYoutube) {
      v.src = episode.big;
      v.play()?.catch(() => {});
    }
  };
  const closeBig = () => {
    bigVideo.current?.pause();
    setBigOpen(false);
    if (big.current?.open) big.current.close();
    const clip = document.querySelector<HTMLVideoElement>('#tvclip');
    if (clip?.classList.contains('on') && clip.getAttribute('src')) clip.play()?.catch(() => {});
  };

  return (
    <div className="tvremote" role="group" aria-label={t.label}>
      <div className="tv-ch" role="radiogroup" aria-label={t.channels}>
        {TV_CHANNELS.map((c, i) => (
          <button key={c.id} type="button" role="radio" aria-checked={ch === i} className={ch === i ? 'on' : ''} onClick={() => { setCh(i); setEp(Math.max(0, c.episodes.length - 1)); }}>
            <b>{i + 1}</b> {c.name}
          </button>
        ))}
      </div>
      {/* the channel's episodes as previews: the remote's arrows move along them, a tap picks one */}
      <div className="tv-eps" ref={row}>
        {channel.episodes.map((x, i) => (
          <button key={`${channel.id}-${x.yt ?? x.tv}`} type="button" className={i === epIdx ? 'tv-ep on' : 'tv-ep'} aria-pressed={i === epIdx} onClick={() => setEp(i)}>
            <img src={x.yt ? `https://i.ytimg.com/vi/${x.yt}/mqdefault.jpg` : x.poster} alt="" loading="lazy" width={320} height={180} />
            <small>{epLabel(x)}</small>
            <b>{x.title[locale]}</b>
          </button>
        ))}
      </div>
      <div className="tv-now">
        <button type="button" className="tv-step" onClick={prev} aria-label={t.prev} disabled={count < 2}>◀</button>
        <p aria-live="polite">
          <small>{epLabel(episode)}</small>
          {episode.title[locale]}
        </p>
        <button type="button" className="tv-step" onClick={next} aria-label={t.next} disabled={count < 2}>▶</button>
      </div>
      <div className="tv-actions">
        <button type="button" className="chip" aria-pressed={sound} onClick={() => setSound((s) => !s)}>{sound ? t.soundOn : t.soundOff}</button>
        <button type="button" className="chip" onClick={openBig}>{t.big}</button>
      </div>
      {locale === 'en' && channel.id === 'calimel' && <p className="tv-note">{t.note}</p>}

      {/* on the TV in the room: YouTube's player, only while the TV is on and the big view is closed */}
      {player && onYoutube && tvOn && !bigOpen &&
        createPortal(
          <iframe
            key={episode.yt}
            ref={tvFrame}
            className="tvyt"
            src={ytEmbed(episode.yt!, `autoplay=1&mute=1&controls=0&loop=1&playlist=${episode.yt}`)}
            title={label(ch, ep)}
            allow="autoplay; encrypted-media"
            tabIndex={-1}
            onLoad={() => { if (soundRef.current) ytCommand(tvFrame.current, 'unMute'); }}
          />,
          player,
        )}

      <dialog className={episode.vertical ? 'tvbig vertical' : 'tvbig'} ref={big} aria-label={label(ch, ep)} onClose={closeBig} onClick={(e) => { if (e.target === big.current) closeBig(); }}>
        {onYoutube ? (
          bigOpen && <iframe className="tvbig-yt" src={ytEmbed(episode.yt!, 'autoplay=1')} title={label(ch, ep)} allow="autoplay; encrypted-media; fullscreen" allowFullScreen />
        ) : (
          <video ref={bigVideo} poster={episode.poster} controls controlsList="nodownload noplaybackrate" disablePictureInPicture playsInline></video>
        )}
        <button type="button" className="gb-close" onClick={closeBig} aria-label={t.close}>×</button>
      </dialog>
    </div>
  );
}
