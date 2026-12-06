import { YOUTUBE_URL } from '@/config';

/*
 * The latest videos of the YouTube channel, from its public RSS feed (no API key needed).
 * The feed wants the channel id: YOUTUBE_CHANNEL_ID if set, otherwise it is read once from the channel page.
 * Shorts are marked: youtube.com/shorts/<id> answers 200 only for a Short.
 */
export type YtVideo = { id: string; title: string; published: string; short: boolean };

const HOUR = 3600;

async function channelId(): Promise<string | null> {
  if (process.env.YOUTUBE_CHANNEL_ID) return process.env.YOUTUBE_CHANNEL_ID;
  const res = await fetch(YOUTUBE_URL, { next: { revalidate: 24 * HOUR }, headers: { 'Accept-Language': 'en' } });
  if (!res.ok) return null;
  const html = await res.text();
  return html.match(/"(?:externalId|channelId)":"(UC[\w-]{22})"/)?.[1] ?? html.match(/channel\/(UC[\w-]{22})/)?.[1] ?? null;
}

const decode = (s: string) =>
  s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");

async function isShort(id: string): Promise<boolean> {
  try {
    const res = await fetch(`https://www.youtube.com/shorts/${id}`, { method: 'HEAD', redirect: 'manual', next: { revalidate: 7 * 24 * HOUR } });
    return res.status === 200;
  } catch {
    return false;
  }
}

export async function latestVideos(): Promise<YtVideo[]> {
  const id = await channelId();
  if (!id) return [];
  const res = await fetch(`https://www.youtube.com/feeds/videos.xml?channel_id=${id}`, { next: { revalidate: HOUR } });
  if (!res.ok) return [];
  const xml = await res.text();
  const entries = xml.split('<entry>').slice(1).map((e) => ({
    id: e.match(/<yt:videoId>([\w-]{11})<\/yt:videoId>/)?.[1] ?? '',
    title: decode(e.match(/<title>([\s\S]*?)<\/title>/)?.[1] ?? ''),
    published: e.match(/<published>([^<]+)<\/published>/)?.[1] ?? '',
  }));
  const videos = entries.filter((v) => v.id);
  const shorts = await Promise.all(videos.map((v) => isShort(v.id)));
  return videos.map((v, i) => ({ ...v, short: shorts[i] }));
}
