import { authorize, sendJson } from "../lib/vercel-auth.js";

const MAX_AUDIO_BYTES = 2 * 1024 * 1024;
const MIME_TYPES = new Map([
  ["audio/webm", "voice.webm"],
  ["audio/ogg", "voice.ogg"],
  ["audio/mp4", "voice.mp4"],
  ["audio/wav", "voice.wav"],
  ["audio/mpeg", "voice.mp3"]
]);

export default async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return sendJson(res, 405, { error: "Método não permitido." });
  }
  if (!authorize(req, res)) return;

  const body = req.body;
  const mime = typeof body?.mimeType === "string" ? body.mimeType.split(";")[0].toLowerCase() : "";
  const filename = MIME_TYPES.get(mime);
  const encoded = typeof body?.audioBase64 === "string" ? body.audioBase64 : "";
  if (!filename || !encoded || encoded.length > 3 * 1024 * 1024 || !/^[A-Za-z0-9+/]*={0,2}$/.test(encoded)) {
    return sendJson(res, 400, { error: "Formato ou tamanho de áudio inválido." });
  }

  const audio = Buffer.from(encoded, "base64");
  if (audio.length < 1000 || audio.length > MAX_AUDIO_BYTES) {
    return sendJson(res, 413, { error: "Grave até 20 segundos de áudio (limite de 2 MB)." });
  }

  try {
    const form = new FormData();
    form.append("file", new Blob([audio], { type: mime }), filename);
    form.append("model", process.env.NINO_STT_MODEL || "whisper-large-v3-turbo");
    form.append("language", "pt");
    form.append("response_format", "json");

    const response = await fetch("https://api.groq.com/openai/v1/audio/transcriptions", {
      method: "POST",
      headers: { "Authorization": "Bearer " + process.env.GROQ_API_KEY },
      body: form
    });

    if (!response.ok) {
      return sendJson(res, 502, { error: "O serviço de transcrição não aceitou o áudio." });
    }
    const result = await response.json();
    const text = typeof result?.text === "string" ? result.text.trim() : "";
    return sendJson(res, 200, { text, provider: "Groq Whisper" });
  } catch {
    return sendJson(res, 502, { error: "Não consegui transcrever o áudio agora." });
  }
}
