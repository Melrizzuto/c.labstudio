/*
 * The channel's latest videos for the "In TV" card (see src/lib/youtube.ts). Rebuilt at most once an hour;
 * if YouTube does not answer, the list is empty and the card keeps its fixed covers.
 */
import { latestVideos } from '@/lib/youtube';

export const revalidate = 3600;

export async function GET() {
  const videos = await latestVideos().catch(() => []);
  return Response.json({ videos }, { headers: { 'Cache-Control': 'public, s-maxage=3600, stale-while-revalidate=86400' } });
}
