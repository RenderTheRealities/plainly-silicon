// The newest long videos, so the site keeps itself up to date.
// 1) YouTube's public feed for the channel's long videos (what is really live, with the current titles).
// 2) This repo's calendar.json, only entries whose publish time has passed: lengths, older videos, and a backup if the feed is down.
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
  const [f, c] = await Promise.allSettled([fromFeed(), fromCalendar()]);
  const ok = l => (l.status === 'fulfilled' ? l.value : []).filter(v => ID.test(v.id || '') && v.title && Date.parse(v.date));
  const feed = ok(f), cal = ok(c), newest = Math.max(...feed.map(v => Date.parse(v.date)));
  // The feed knows what is live; the calendar fills in lengths and everything older than the feed's 15 videos.
  const list = feed.map(v => ({ ...v, live: 1, length: (cal.find(x => x.id === v.id) || {}).length }))
    .concat(cal.filter(v => !feed.some(x => x.id === v.id) && (!feed.length || Date.parse(v.date) < newest)))
    .sort((a, b) => Date.parse(b.date) - Date.parse(a.date));
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', list.length ? 'public, s-maxage=600, stale-while-revalidate=86400' : 'public, s-maxage=30');
  res.statusCode = 200;
  res.end(JSON.stringify({ videos: list }));
};
