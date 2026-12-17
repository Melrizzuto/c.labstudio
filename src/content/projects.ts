import type { Locale } from '@/i18n/types';

/*
 * The project list in the laptop window on the desk (see src/components/Projects.tsx).
 * Only finished, real projects: the course exercises stay on GitHub.
 * Italian and English side by side, so the two stay in sync.
 */

export interface ProjectLink {
  label: string;
  href: string;
}

export interface Project {
  /** the file name in the fake window, also the React key */
  slug: string;
  title: string;
  year: string;
  tags: string[];
  text: string;
  /** a small note under the text (e.g. "unofficial concept") */
  note?: string;
  links: ProjectLink[];
}

export interface ProjectGroup {
  key: string;
  title: string;
  intro: string;
  items: Project[];
}

const GH = 'https://github.com/Melrizzuto/';
const YT = 'https://www.youtube.com/watch?v=';

export const PROJECTS: Record<Locale, { kicker: string; title: string; intro: string; groups: ProjectGroup[]; github: ProjectLink }> = {
  it: {
    kicker: '~/progetti',
    title: 'Progetti',
    intro: 'Le cose che ho progettato e costruito, oltre ai casi studio sulla scrivania.',
    github: { label: 'Tutto il codice su GitHub', href: 'https://github.com/Melrizzuto' },
    groups: [
      {
        key: 'prodotti',
        title: 'Prodotti',
        intro: 'App vere, online e usate.',
        items: [
          {
            slug: 'oinkonto',
            title: 'oinkonto',
            year: '2026',
            tags: ['App', 'Partite IVA', 'Fatture in Cloud'],
            text: 'Per chi ha la partita IVA: legge le fatture, mette da parte tasse e contributi e ti dice quanto puoi spendere davvero. Gratuita.',
            links: [{ label: 'Apri oinkonto', href: 'https://oinkonto.com' }],
          },
        ],
      },
      {
        key: 'rifatto',
        title: 'Rifatto · redesign di brand',
        intro: 'La mia serie su YouTube: prendo un brand vero e ne rifaccio identità, sito o prodotto.',
        items: [
          {
            slug: 'amarelli',
            title: 'Amarelli',
            year: '2026',
            tags: ['Brand book', 'Sito', 'Packaging'],
            text: 'Il sito della liquirizia Amarelli ripensato intorno alle sue latte storiche, con un brand book nuovo.',
            note: 'Concept non ufficiale, non affiliato al brand.',
            links: [{ label: 'Guarda Rifatto ep. 04', href: `${YT}27sJOpFCa8k` }],
          },
          {
            slug: 'callipo',
            title: 'Callipo',
            year: '2026',
            tags: ['Brand', 'Sito'],
            text: 'Sito e brand di Callipo ridisegnati da zero, dalla tonnara allo scaffale.',
            note: 'Concept non ufficiale, non affiliato al brand.',
            links: [{ label: 'Guarda Rifatto ep. 03', href: `${YT}L_usPzazND4` }],
          },
          {
            slug: 'tiktok-tako',
            title: 'TikTok · Tako',
            year: '2026',
            tags: ['AI', 'Prodotto', 'Prototipo'],
            text: "L'assistente AI di TikTok rifatto in un weekend, con Claude: dall'idea al prototipo che funziona.",
            note: 'Concept non ufficiale, non affiliato al brand.',
            links: [{ label: 'Guarda il video', href: `${YT}4nRnSIMj6x0` }],
          },
        ],
      },
      {
        key: 'ricerca',
        title: 'R&D · esperimenti',
        intro: 'Prototipi per capire dove va il design con l’AI.',
        items: [
          {
            slug: 'androne',
            title: 'Androne · negozio 3D dentro la chat',
            year: '2026',
            tags: ['MCP App', 'Claude', '3D', 'Retail'],
            text: 'Chiedi un look e, al posto di un elenco, nella chat si apre una boutique 3D. Il manichino prende i tuoi capelli e la tua forma, ti consiglia la taglia e cambia il capo mentre scrivi.',
            note: 'Prototipo: marchio, capi e prezzi sono inventati.',
            links: [],
          },
        ],
      },
      {
        key: 'codice',
        title: 'Codice · corso Boolean',
        intro: 'I progetti più completi del corso da full stack developer.',
        items: [
          {
            slug: 'boolbnb',
            title: 'BoolBnB',
            year: '2025',
            tags: ['React', 'Express', 'MySQL'],
            text: 'Progetto di gruppo: una piattaforma per cercare e prenotare case, stile Airbnb: annunci con foto, ricerca e messaggi ai proprietari via email.',
            links: [
              { label: 'Demo', href: 'https://bool-bn-b-fe.vercel.app' },
              { label: 'Front end', href: `${GH}boolBnB-fe` },
              { label: 'Back end', href: `${GH}boolBnB-be` },
            ],
          },
          {
            slug: 'mini-shop',
            title: 'Mini e-commerce',
            year: '2025',
            tags: ['Nuxt 3', 'Vue', 'Pinia', 'TypeScript'],
            text: 'Un piccolo shop ispirato ad ASOS: filtri per categoria, schede prodotto, carrello che resta salvato, login e dark mode.',
            links: [
              { label: 'Demo', href: 'https://mini-shop-black.vercel.app' },
              { label: 'Codice', href: `${GH}mini-ecommerce-nuxt3` },
            ],
          },
          {
            slug: 'travel-log',
            title: 'Travel Log',
            year: '2025',
            tags: ['Nuxt', 'Tailwind'],
            text: 'Un diario di viaggio per segnare tappe e ricordi.',
            links: [
              { label: 'Demo', href: 'https://travel-log-project.vercel.app' },
              { label: 'Codice', href: `${GH}travel-log-project` },
            ],
          },
          {
            slug: 'books',
            title: 'Bookshop',
            year: '2025',
            tags: ['React', 'Express', 'MySQL'],
            text: 'Progetto di gruppo: un catalogo di libri con le recensioni dei lettori.',
            links: [
              { label: 'Demo', href: 'https://book-fe-one.vercel.app' },
              { label: 'Front end', href: `${GH}book-fe` },
              { label: 'Back end', href: `${GH}books-be` },
            ],
          },
          {
            slug: 'boolflix',
            title: 'Boolflix',
            year: '2025',
            tags: ['React', 'API'],
            text: 'Cerca film e serie TV da un database online, con locandine, voti e lingua originale.',
            links: [
              { label: 'Demo', href: 'https://react-boolflix-nine.vercel.app' },
              { label: 'Codice', href: `${GH}react-boolflix` },
            ],
          },
        ],
      },
    ],
  },
  en: {
    kicker: '~/projects',
    title: 'Projects',
    intro: 'Things I designed and built, besides the case studies on the desk.',
    github: { label: 'All the code on GitHub', href: 'https://github.com/Melrizzuto' },
    groups: [
      {
        key: 'prodotti',
        title: 'Products',
        intro: 'Real apps, online and in use.',
        items: [
          {
            slug: 'oinkonto',
            title: 'oinkonto',
            year: '2026',
            tags: ['App', 'Freelancers', 'Fatture in Cloud'],
            text: 'For Italian freelancers: it reads your invoices, sets aside taxes and contributions, and tells you how much you can really spend. Free.',
            links: [{ label: 'Open oinkonto', href: 'https://oinkonto.com' }],
          },
        ],
      },
      {
        key: 'rifatto',
        title: 'Rifatto · brand redesigns',
        intro: 'My YouTube series: I take a real brand and redo its identity, website or product.',
        items: [
          {
            slug: 'amarelli',
            title: 'Amarelli',
            year: '2026',
            tags: ['Brand book', 'Website', 'Packaging'],
            text: "Amarelli liquorice's website rethought around its historic tins, with a new brand book.",
            note: 'Unofficial concept, not affiliated with the brand.',
            links: [{ label: 'Watch Rifatto ep. 04', href: `${YT}27sJOpFCa8k` }],
          },
          {
            slug: 'callipo',
            title: 'Callipo',
            year: '2026',
            tags: ['Brand', 'Website'],
            text: "Callipo's website and brand redesigned from scratch, from the tuna fishery to the shelf.",
            note: 'Unofficial concept, not affiliated with the brand.',
            links: [{ label: 'Watch Rifatto ep. 03', href: `${YT}L_usPzazND4` }],
          },
          {
            slug: 'tiktok-tako',
            title: 'TikTok · Tako',
            year: '2026',
            tags: ['AI', 'Product', 'Prototype'],
            text: "TikTok's AI assistant redone over a weekend, with Claude: from the idea to a working prototype.",
            note: 'Unofficial concept, not affiliated with the brand.',
            links: [{ label: 'Watch the video', href: `${YT}4nRnSIMj6x0` }],
          },
        ],
      },
      {
        key: 'ricerca',
        title: 'R&D · experiments',
        intro: 'Prototypes to see where design goes with AI.',
        items: [
          {
            slug: 'androne',
            title: 'Androne · a 3D shop inside the chat',
            year: '2026',
            tags: ['MCP App', 'Claude', '3D', 'Retail'],
            text: 'Ask for an outfit and, instead of a list, a 3D boutique opens in the chat. The mannequin takes your hair and shape, suggests your size and changes the garment as you type.',
            note: 'Prototype: brand, clothes and prices are made up.',
            links: [],
          },
        ],
      },
      {
        key: 'codice',
        title: 'Code · Boolean course',
        intro: 'The most complete projects from my full stack developer course.',
        items: [
          {
            slug: 'boolbnb',
            title: 'BoolBnB',
            year: '2025',
            tags: ['React', 'Express', 'MySQL'],
            text: 'Team project: a platform to find and book homes, Airbnb style: listings with photos, search and email messages to the owners.',
            links: [
              { label: 'Demo', href: 'https://bool-bn-b-fe.vercel.app' },
              { label: 'Front end', href: `${GH}boolBnB-fe` },
              { label: 'Back end', href: `${GH}boolBnB-be` },
            ],
          },
          {
            slug: 'mini-shop',
            title: 'Mini e-commerce',
            year: '2025',
            tags: ['Nuxt 3', 'Vue', 'Pinia', 'TypeScript'],
            text: 'A small shop inspired by ASOS: category filters, product pages, a cart that stays saved, login and dark mode.',
            links: [
              { label: 'Demo', href: 'https://mini-shop-black.vercel.app' },
              { label: 'Code', href: `${GH}mini-ecommerce-nuxt3` },
            ],
          },
          {
            slug: 'travel-log',
            title: 'Travel Log',
            year: '2025',
            tags: ['Nuxt', 'Tailwind'],
            text: 'A travel diary to keep track of stops and memories.',
            links: [
              { label: 'Demo', href: 'https://travel-log-project.vercel.app' },
              { label: 'Code', href: `${GH}travel-log-project` },
            ],
          },
          {
            slug: 'books',
            title: 'Bookshop',
            year: '2025',
            tags: ['React', 'Express', 'MySQL'],
            text: 'Team project: a book catalogue with readers’ reviews.',
            links: [
              { label: 'Demo', href: 'https://book-fe-one.vercel.app' },
              { label: 'Front end', href: `${GH}book-fe` },
              { label: 'Back end', href: `${GH}books-be` },
            ],
          },
          {
            slug: 'boolflix',
            title: 'Boolflix',
            year: '2025',
            tags: ['React', 'API'],
            text: 'Search films and TV series from an online database, with posters, ratings and original language.',
            links: [
              { label: 'Demo', href: 'https://react-boolflix-nine.vercel.app' },
              { label: 'Code', href: `${GH}react-boolflix` },
            ],
          },
        ],
      },
    ],
  },
};
