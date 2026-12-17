'use client';

import { useEffect, useRef } from 'react';
import { PROJECTS } from '@/content/projects';
import type { Locale } from '@/i18n/types';

/*
 * The laptop on the desk opens this window: the real projects that are not case studies
 * (products, the Rifatto redesigns, the most complete course projects). Opens on any [data-laptop].
 */
export function Projects({ locale, closeLabel }: { locale: Locale; closeLabel: string }) {
  const p = PROJECTS[locale];
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if ((e.target as Element).closest('[data-laptop]')) dialog.current?.showModal();
    };
    const d = dialog.current;
    /* a click on the backdrop closes it */
    const onBackdrop = (e: MouseEvent) => {
      if (e.target === d) d?.close();
    };
    document.addEventListener('click', onClick);
    d?.addEventListener('click', onBackdrop);
    return () => {
      document.removeEventListener('click', onClick);
      d?.removeEventListener('click', onBackdrop);
    };
  }, []);

  return (
    <dialog className="laptop-win" id="laptop" ref={dialog} aria-labelledby="laptop-title">
      <div className="lw-frame">
        <header className="lw-bar">
          <span className="lw-dots" aria-hidden="true"><i></i><i></i><i></i></span>
          <span className="lw-path">{p.kicker}</span>
          <button className="lw-close" type="button" data-close="" aria-label={closeLabel}>×</button>
        </header>
        <div className="lw-body">
          <h2 id="laptop-title">{p.title}</h2>
          <p className="lw-intro">{p.intro}</p>
          {p.groups.map((g) => (
            <section key={g.key} className={`lw-group lw-${g.key}`}>
              <h3>{g.title}</h3>
              <p className="lw-gintro">{g.intro}</p>
              <ul>
                {g.items.map((it) => (
                  <li key={it.slug} className="lw-item">
                    <div className="lw-head">
                      <h4>{it.title}</h4>
                      <span className="lw-year">{it.year}</span>
                    </div>
                    <p className="lw-tags">{it.tags.map((t) => <span key={t}>{t}</span>)}</p>
                    <p className="lw-text">{it.text}</p>
                    {it.note && <p className="lw-note">{it.note}</p>}
                    {it.links.length > 0 && <p className="lw-links">
                      {it.links.map((l) => (
                        <a key={l.href} href={l.href} target="_blank" rel="noopener noreferrer">{l.label} ↗</a>
                      ))}
                    </p>}
                  </li>
                ))}
              </ul>
            </section>
          ))}
          <p className="lw-gh"><a href={p.github.href} target="_blank" rel="noopener noreferrer">{p.github.label} ↗</a></p>
        </div>
      </div>
    </dialog>
  );
}
