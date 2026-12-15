/** Links and addresses that are the same in every language. */
/** The site's own address (bought on Cloudflare, served by Vercel). It matches the @c.labstudio.milano profiles. */
export const SITE_URL = 'https://clabstudiomilano.com';
export const YOUTUBE_URL = 'https://www.youtube.com/@c.labstudio.milano';
export const GITHUB_URL = 'https://github.com/Melrizzuto';
export const EMAIL = 'ciao@clabstudiomilano.com';
/** a free 30-minute call, booked on Calendly (the free plan: no payments, no prices) */
export const CALENDLY_URL = 'https://calendly.com/melrizzuto4/30min';
/** Melania's profiles, in the order of the footer pills (Instagram handle: @c.labstudio.milano) */
export const SOCIALS = {
  instagram: 'https://www.instagram.com/c.labstudio.milano/',
  linkedin: 'https://www.linkedin.com/in/melania-rizzuto-57a42790/',
  youtube: YOUTUBE_URL,
  github: GITHUB_URL,
} as const;
export type SocialKey = keyof typeof SOCIALS;
