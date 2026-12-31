// The newest long videos, so the site keeps itself up to date.
// 1) YouTube's public feed for the channel's long videos (what is really live, with the current titles).
// 2) If that feed is down: this repo's calendar.json, only entries whose publish time has passed.
// No keys, nothing private. The answer is cached for 10 minutes.
const FEED = 'https://www.youtube.com/feeds/videos.xml?playlist_id=UULFf627rtR4-W-FS_p-WnFWnQ';
const CAL = 'https://raw.githubusercontent.com/RenderTheRealities/plainly-silicon/main/calendar.json';
const ID = /^[\w-]{11}$/;
const un = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&amp;/g, '&');
const get = async u => { const r = await fetch(u, { signal: AbortSignal.timeout(5000) }); if (!r.ok) throw new Error(r.status); return r; };

async function fromFeed() {
  const xml = await (await get(FEED)).text();
  return [...xml.matchAll(/<entry>([\s\S]*?)<\/entry>/g)].map(([, e]) => ({
    id: (e.match(/<yt:videoId>([^<]+)/) || [])[1],
    title: un((e.match(/<title>([^<]+)/) || [])[1] || ''),
    date: (e.match(/<published>([^<]+)/) || [])[1],
  }));
}
async function fromCalendar() {
  const cal = await (await get(CAL)).json(), now = Date.now();
  return cal.videos.filter(v => v.youtubeUrl && Date.parse(v.publish) <= now).map(v => ({
    id: (String(v.youtubeUrl).match(/[?&]v=([\w-]{11})/) || [])[1], title: v.title, date: v.publish, length: v.length,
  }));
}
module.exports = async (req, res) => {
  let list = [], source = 'feed';
  try { list = await fromFeed(); } catch (e) { /* use the calendar */ }
  if (!list.length) { source = 'calendar'; try { list = await fromCalendar(); } catch (e) { source = 'none'; } }
  list = list.filter(v => ID.test(v.id || '') && v.title && Date.parse(v.date)).sort((a, b) => Date.parse(b.date) - Date.parse(a.date)).slice(0, 15);
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', list.length ? 'public, s-maxage=600, stale-while-revalidate=86400' : 'public, s-maxage=30');
  res.statusCode = 200;
  res.end(JSON.stringify({ source, videos: list }));
};
