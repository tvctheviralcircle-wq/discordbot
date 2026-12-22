// TVC Video Editor: one live Discord gateway connection for this bot.
//
// - Connects to wss://gateway.discord.gg only (the cloud proxy blocks Discord's
//   regional resume hosts), through the session's HTTPS proxy.
// - Wake rule (Moazzam's order, 2026-12-22): a message is queued only when it tags this bot
//   (user mention or the bot's role) from Moazzam, Hayfa, the lead bot or another bot (the
//   owner's agent bots), in any channel, thread or DM; or when Moazzam (or Hayfa, delegated)
//   replies to one of this bot's own messages. Untagged messages never wake the session,
//   including in #video-editing and #jobs. This bot's own messages are skipped.
// - A ✅ reaction from Moazzam on one of this bot's own messages, anywhere, is queued as
//   {kind:"reaction"} (approval). Other reactions are ignored.
// - Presence: idle (yellow) on every connect/resume. The session writes "online"
//   or "idle" to the status file while it works; the change is sent at once.
//
// Token: VIDEO_EDITOR_BOT_TOKEN (environment), never printed or logged.
import { appendFileSync, existsSync, mkdirSync, readFileSync, watch, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import WebSocket from 'ws'
import { HttpsProxyAgent } from 'https-proxy-agent'
import { get as httpsGet } from 'node:https'

const TOKEN = process.env.VIDEO_EDITOR_BOT_TOKEN
const DIR = process.env.VIDEO_EDITOR_RUNTIME || join(process.env.HOME, '.tvc-video-editor')
const CHANNEL = '1478116788200804362'          // #video-editing
const OWNER = '1136226677911986198'            // moazzam.golra
const LEAD = '1563326253874942032'             // The Viral Circle lead bot
const BOT_ROLE = '1581324867033243741'         // this bot's role; tagging it counts as a tag
const TRUSTED = new Set([OWNER, '1408860548858380450'])  // + hayfaahmad. (delegated by Moazzam, msg 1582450305935868086)
const GATEWAY = 'wss://gateway.discord.gg/?v=10&encoding=json'
const INTENTS = (1 << 0) | (1 << 9) | (1 << 10) | (1 << 12) | (1 << 13) | (1 << 15)
  // GUILDS | GUILD_MESSAGES | GUILD_MESSAGE_REACTIONS | DIRECT_MESSAGES | DIRECT_MESSAGE_REACTIONS | MESSAGE_CONTENT

mkdirSync(DIR, { recursive: true })
const QUEUE = join(DIR, 'queue.jsonl')
const STATUS = join(DIR, 'status')
const LOG = join(DIR, 'listener.log')
const THREADS = join(DIR, 'threads.json')       // #jobs posts we were tagged in
const threads = new Set((() => { try { return JSON.parse(readFileSync(THREADS, 'utf8')) } catch { return [] } })())
const saveThreads = () => writeFileSync(THREADS, JSON.stringify([...threads]))
const VTHREADS = join(DIR, 'vthreads.json')     // job threads under #video-editing
const vthreads = new Set((() => { try { return JSON.parse(readFileSync(VTHREADS, 'utf8')) } catch { return [] } })())
const addV = id => { if (!vthreads.has(id)) { vthreads.add(id); writeFileSync(VTHREADS, JSON.stringify([...vthreads])) } }
const noteThread = th => { if (th && th.parent_id === CHANNEL) addV(th.id) }
if (!existsSync(QUEUE)) writeFileSync(QUEUE, '')
writeFileSync(STATUS, 'idle\n')

const log = m => appendFileSync(LOG, `${new Date().toISOString()} ${m}\n`)
if (!TOKEN) { log('VIDEO_EDITOR_BOT_TOKEN is not set; not connecting'); process.exit(2) }

const proxy = process.env.HTTPS_PROXY || process.env.https_proxy
const agent = proxy ? new HttpsProxyAgent(proxy) : undefined

let ws = null, hb = null, seq = null, sessionId = null, selfId = null, acked = true, backoff = 1000

// Status file: line 1 "online" or "idle", line 2 (optional) the custom status text.
const readStatus = () => {
  try {
    const [a = '', b = ''] = readFileSync(STATUS, 'utf8').split('\n')
    const status = a.trim() === 'online' ? 'online' : 'idle'
    const text = status === 'online' ? b.trim().slice(0, 128) : ''
    return { status, text }
  } catch { return { status: 'idle', text: '' } }
}
// Custom status (type 4): Discord shows `state` exactly as written under the name.
const presence = ({ status, text }) => ({
  since: null, afk: false, status,
  activities: text ? [{ type: 4, name: 'Custom Status', state: text }] : [],
})
const send = o => { if (ws?.readyState === WebSocket.OPEN) ws.send(JSON.stringify(o)) }
const setPresence = st => { send({ op: 3, d: presence(st) }); log(`presence ${st.status}${st.text ? ` "${st.text}"` : ''}`) }

// A forgotten line clears itself after 2 hours (back to idle, no text).
const LINE_TTL = 2 * 60 * 60 * 1000
let lineTimer = null
const armLineTimer = st => {
  clearTimeout(lineTimer); lineTimer = null
  if (st.text) lineTimer = setTimeout(() => { log('status line expired after 2 h'); writeFileSync(STATUS, 'idle\n') }, LINE_TTL)
}

// Status changes come from the session writing the status file (inotify, no polling).
let lastKey = 'idle|'
watch(DIR, (_e, f) => {
  if (f !== 'status') return
  const st = readStatus(), key = `${st.status}|${st.text}`
  if (key !== lastKey) { lastKey = key; armLineTimer(st); setPresence(st) }
})

function connect() {
  ws = new WebSocket(GATEWAY, { agent })
  ws.on('open', () => log('socket open'))
  ws.on('message', raw => onPayload(JSON.parse(raw.toString())))
  ws.on('close', (code, reason) => {
    clearInterval(hb); hb = null
    log(`closed ${code} ${reason || ''}`.trim())
    if ([4004, 4010, 4011, 4012, 4013, 4014].includes(code)) { log('fatal close code; stopping'); process.exit(1) }
    if ([4007, 4009].includes(code)) { sessionId = null; seq = null }
    setTimeout(connect, backoff); backoff = Math.min(backoff * 2, 60000)
  })
  ws.on('error', e => log(`socket error: ${e.message}`))
}

function onPayload(p) {
  if (p.s != null) seq = p.s
  switch (p.op) {
    case 10: { // HELLO
      const every = p.d.heartbeat_interval
      acked = true
      setTimeout(() => { send({ op: 1, d: seq }) }, Math.floor(every * Math.random()))
      hb = setInterval(() => {
        if (!acked) { log('heartbeat not acked; reconnecting'); ws.terminate(); return }
        acked = false; send({ op: 1, d: seq })
      }, every)
      if (sessionId) send({ op: 6, d: { token: TOKEN, session_id: sessionId, seq } })
      else send({ op: 2, d: { token: TOKEN, intents: INTENTS, presence: presence(readStatus()),
        properties: { os: 'linux', browser: 'tvc-video-editor', device: 'tvc-video-editor' } } })
      break
    }
    case 11: acked = true; break
    case 1: send({ op: 1, d: seq }); break
    case 7: log('server asked to reconnect'); ws.close(4000, 'reconnect'); break
    case 9: log('invalid session'); if (!p.d) { sessionId = null; seq = null }
      setTimeout(() => ws.close(4000, 'invalid session'), 1500); break
    case 0: onDispatch(p.t, p.d); break
  }
}

function onDispatch(t, d) {
  if (t === 'READY' || t === 'RESUMED') {
    if (t === 'READY') { sessionId = d.session_id; selfId = d.user.id; log(`ready as ${d.user.username}`) }
    else log('resumed')
    // d.resume_gateway_url is ignored on purpose: always come back to gateway.discord.gg.
    backoff = 1000
    { const st = readStatus(); lastKey = `${st.status}|${st.text}`; setPresence(st) } // idle again after every (re)connect
    return
  }
  if (t === 'GUILD_CREATE') { (d.threads || []).forEach(noteThread); return }
  if (t === 'THREAD_CREATE' || t === 'THREAD_UPDATE') { noteThread(d); return }
  if (t === 'THREAD_LIST_SYNC') { (d.threads || []).forEach(noteThread); return }
  if (t === 'MESSAGE_REACTION_ADD') {
    if (d.user_id !== OWNER || d.emoji?.name !== '✅') return
    const queue = () => {
      const ch = d.channel_id
      appendFileSync(QUEUE, JSON.stringify({ kind: 'reaction', emoji: '✅', id: d.message_id, channel_id: ch,
        at: new Date().toISOString(), author: 'moazzam.golra', author_id: d.user_id,
        message_author_id: selfId, thread: ch !== CHANNEL }) + '\n')
      log(`queued ✅ on ${d.message_id}`)
    }
    if (d.message_author_id) { if (d.message_author_id === selfId) queue(); return }
    // Older payloads may lack message_author_id: look the message up once (REST, no polling).
    messageAuthor(d.channel_id, d.message_id).then(id => { if (id === selfId) queue() },
      e => log(`✅ lookup failed for ${d.message_id}: ${e.message}`))
    return
  }
  if (t !== 'MESSAGE_CREATE') return
  const a = d.author || {}
  if (a.id === selfId) return                    // our own messages are skipped
  const tagged = (d.mentions || []).some(m => m.id === selfId) || (d.mention_roles || []).includes(BOT_ROLE)
  const tagger = TRUSTED.has(a.id) || a.id === LEAD || !!a.bot   // Moazzam, Hayfa, lead, the owner's agent bots
  const replyToUs = d.referenced_message?.author?.id === selfId && TRUSTED.has(a.id)
  if (!(tagged && tagger) && !replyToUs) return  // untagged messages never wake the session
  const ch = d.channel_id
  if (ch !== CHANNEL && !vthreads.has(ch) && !threads.has(ch) && d.guild_id) { threads.add(ch); saveThreads() }
  const entry = {
    kind: 'message', thread: ch !== CHANNEL, why: tagged && tagger ? 'tag' : 'reply',
    id: d.id, channel_id: d.channel_id, guild_id: d.guild_id ?? null, at: d.timestamp, author: a.username, author_id: a.id, bot: !!a.bot,
    content: d.content, reply_to: d.message_reference?.message_id ?? null,
    attachments: (d.attachments || []).map(x => x.url),
    mentions: (d.mentions || []).map(m => m.id), role_mentions: d.mention_roles || [],
  }
  appendFileSync(QUEUE, JSON.stringify(entry) + '\n')
  log(`queued ${d.id} from ${a.username} (${entry.why})`)
}

// Author id of one message (used only when a ✅ payload lacks message_author_id).
function messageAuthor(ch, id) {
  return new Promise((resolve, reject) => {
    const req = httpsGet({ host: 'discord.com', path: `/api/v10/channels/${ch}/messages/${id}`, agent,
      headers: { Authorization: `Bot ${TOKEN}`, 'User-Agent': 'tvc-video-editor' } }, res => {
      let body = ''; res.on('data', c => { body += c }); res.on('end', () => {
        if (res.statusCode !== 200) return reject(new Error(`HTTP ${res.statusCode}`))
        try { resolve(JSON.parse(body).author?.id) } catch (e) { reject(e) } })
    })
    req.on('error', reject); req.setTimeout(15000, () => req.destroy(new Error('timeout')))
  })
}

process.on('SIGTERM', () => { try { ws?.close(1000) } catch {} process.exit(0) })
connect()
