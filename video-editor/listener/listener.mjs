// TVC Video Editor: one live Discord gateway connection for this bot.
//
// - Connects to wss://gateway.discord.gg only (the cloud proxy blocks Discord's
//   regional resume hosts), through the session's HTTPS proxy.
// - New messages in #video-editing from the owner or from any other bot (the
//   owner's agent bots) are appended to the queue file, one JSON object per line.
//   This bot's own messages are skipped. Nothing else is read.
// - Presence: idle (yellow) on every connect/resume. The session writes "online"
//   or "idle" to the status file while it works; the change is sent at once.
//
// Token: VIDEO_EDITOR_BOT_TOKEN (environment), never printed or logged.
import { appendFileSync, existsSync, mkdirSync, readFileSync, watch, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import WebSocket from 'ws'
import { HttpsProxyAgent } from 'https-proxy-agent'

const TOKEN = process.env.VIDEO_EDITOR_BOT_TOKEN
const DIR = process.env.VIDEO_EDITOR_RUNTIME || join(process.env.HOME, '.tvc-video-editor')
const CHANNEL = '1478116788200804362'          // #video-editing
const OWNER = '1136226677911986198'            // moazzam.golra
const GATEWAY = 'wss://gateway.discord.gg/?v=10&encoding=json'
const INTENTS = (1 << 0) | (1 << 9) | (1 << 15) // GUILDS | GUILD_MESSAGES | MESSAGE_CONTENT

mkdirSync(DIR, { recursive: true })
const QUEUE = join(DIR, 'queue.jsonl')
const STATUS = join(DIR, 'status')
const LOG = join(DIR, 'listener.log')
if (!existsSync(QUEUE)) writeFileSync(QUEUE, '')
writeFileSync(STATUS, 'idle\n')

const log = m => appendFileSync(LOG, `${new Date().toISOString()} ${m}\n`)
if (!TOKEN) { log('VIDEO_EDITOR_BOT_TOKEN is not set; not connecting'); process.exit(2) }

const proxy = process.env.HTTPS_PROXY || process.env.https_proxy
const agent = proxy ? new HttpsProxyAgent(proxy) : undefined

let ws = null, hb = null, seq = null, sessionId = null, selfId = null, acked = true, backoff = 1000

const readStatus = () => {
  try { return readFileSync(STATUS, 'utf8').trim() === 'online' ? 'online' : 'idle' } catch { return 'idle' }
}
const presence = status => ({ since: null, activities: [], status, afk: false })
const send = o => { if (ws?.readyState === WebSocket.OPEN) ws.send(JSON.stringify(o)) }
const setPresence = status => { send({ op: 3, d: presence(status) }); log(`presence ${status}`) }

// Status changes come from the session writing the status file (inotify, no timer).
let lastStatus = 'idle'
watch(DIR, (_e, f) => {
  if (f !== 'status') return
  const s = readStatus()
  if (s !== lastStatus) { lastStatus = s; setPresence(s) }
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
    lastStatus = readStatus(); setPresence(lastStatus) // idle again after every (re)connect
    return
  }
  if (t !== 'MESSAGE_CREATE' || d.channel_id !== CHANNEL) return
  const a = d.author || {}
  if (a.id === selfId) return                    // only our own messages are skipped
  if (a.id !== OWNER && !a.bot) return           // owner or the owner's agent bots
  const entry = {
    id: d.id, at: d.timestamp, author: a.username, author_id: a.id, bot: !!a.bot,
    content: d.content, reply_to: d.message_reference?.message_id ?? null,
    attachments: (d.attachments || []).map(x => x.url),
    mentions: (d.mentions || []).map(m => m.id), role_mentions: d.mention_roles || [],
  }
  appendFileSync(QUEUE, JSON.stringify(entry) + '\n')
  log(`queued ${d.id} from ${a.username}`)
}

process.on('SIGTERM', () => { try { ws?.close(1000) } catch {} process.exit(0) })
connect()
