// Inbound extraction + send options for the bridge (founder amendment, 2026-11-28: reply-to-approve).
//
// A reviewer approves a draft by REPLYING "TUMA" to its card, quoting it. WhatsApp delivers a quoted reply as an `extendedTextMessage`
// whose `contextInfo.stanzaId` is the id of the message it quotes. Until now the bridge forwarded only the text and DROPPED that id, so a reply to a
// card was indistinguishable from any other message. This module is pure (no sockets, no I/O) so it can be tested, and mutation-tested, like the pacer.
//
// The text rule is deliberately UNCHANGED from what server.mjs did inline before (`conversation`, else `extendedTextMessage.text`): this change must not
// admit or drop any message that was previously admitted or dropped. It only ADDS the quoted id.
//
// MEDIA (founder, 2026-12-07): the live bridge DROPPED voice notes, stickers, images and documents, and the captions on images and documents, because `text` was empty. The caption of an image,
// document or video is now the message's text (a caption IS a normal question). A media message with NO caption carries `mediaKind` instead (see mediaKindOf), and the handler answers it with the
// one approved string. A plain text message is untouched: text still comes first, so conversation / extended text win over any caption.
const _CAPTIONED = ["imageMessage", "documentMessage", "videoMessage"];
const _WRAPPERS = ["documentWithCaptionMessage", "ephemeralMessage", "viewOnceMessage", "viewOnceMessageV2"];

function _unwrap(message) {
  let m = message || {};
  for (let i = 0; i < 3; i++) {                       // bounded: a WhatsApp wrapper nests at most a couple of levels
    const w = _WRAPPERS.find((k) => m[k] && m[k].message && typeof m[k].message === "object");
    if (!w) break;
    m = m[w].message;
  }
  return m;
}

export function extractInbound(message) {
  const m = _unwrap(message);
  let caption = "";
  for (const k of _CAPTIONED) { const c = m[k]?.caption; if (typeof c === "string" && c.trim()) { caption = c; break; } }
  const text = m.conversation || m.extendedTextMessage?.text || caption || "";
  const q = m.extendedTextMessage?.contextInfo?.stanzaId;
  return { text, quotedId: typeof q === "string" ? q : "" };
}

// The kind of an UNCAPTIONED media message, or "" for anything else. Voice notes (audio, ptt), stickers, images, documents and videos. A message with text is never media here
// (the caller asks only when extractInbound found no text), and an unrecognised message type (a reaction, a poll, a protocol message) is "" so it is still ignored exactly as before.
export function mediaKindOf(message) {
  const m = _unwrap(message);
  if (m.audioMessage) return "voice";
  if (m.stickerMessage) return "sticker";
  if (m.imageMessage) return "image";
  if (m.documentMessage) return "document";
  if (m.videoMessage) return "video";
  return "";
}

// `wait_receipt` is honoured ONLY when it is exactly `false`. Anything else (missing, true, "false", 0, null) keeps the old behaviour of waiting for the delivery
// receipt, so a mistyped or absent hint can never change what a participant send does.
export function wantsReceiptWait(payload) {
  return !(payload && payload.wait_receipt === false);
}
