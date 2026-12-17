import { createHash, timingSafeEqual } from "node:crypto";

const failures = globalThis.__ninoAuthFailures || new Map();
globalThis.__ninoAuthFailures = failures;
const WINDOW_MS = 15 * 60 * 1000;
const MAX_FAILURES = 8;

export function sendJson(res, status, body) {
  res.status(status);
  res.setHeader("Cache-Control", "no-store, max-age=0");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Referrer-Policy", "no-referrer");
  return res.json(body);
}

function sameOrigin(req) {
  const origin = req.headers.origin;
  if (!origin) return true;
  const host = req.headers["x-forwarded-host"] || req.headers.host;
  const proto = String(req.headers["x-forwarded-proto"] || "https").split(",")[0].trim();
  const expected = proto + "://" + host;
  if (origin === expected) return true;
  return process.env.NODE_ENV !== "production" &&
    (origin === "http://localhost:3000" || origin === "http://127.0.0.1:3000");
}

export function authorize(req, res) {
  if (!sameOrigin(req)) {
    sendJson(res, 403, { error: "Origem não permitida." });
    return false;
  }

  const expected = process.env.NINO_BETA_PASSWORD || "";
  const apiKey = process.env.GROQ_API_KEY || "";
  if (!apiKey || expected.length < 24) {
    sendJson(res, 503, { error: "O projeto ainda não foi configurado no Vercel." });
    return false;
  }

  const ip = String(req.headers["x-forwarded-for"] || req.socket?.remoteAddress || "unknown")
    .split(",")[0].trim();
  const now = Date.now();
  const entry = failures.get(ip);
  if (entry && now - entry.startedAt < WINDOW_MS && entry.count >= MAX_FAILURES) {
    sendJson(res, 429, { error: "Muitas tentativas. Aguarde alguns minutos." });
    return false;
  }
  if (!entry || now - entry.startedAt >= WINDOW_MS) failures.set(ip, { count: 0, startedAt: now });

  const provided = String(req.headers["x-nino-password"] || "");
  const expectedHash = createHash("sha256").update(expected).digest();
  const providedHash = createHash("sha256").update(provided).digest();
  if (!timingSafeEqual(expectedHash, providedHash)) {
    const current = failures.get(ip);
    current.count += 1;
    sendJson(res, 401, { error: "Senha de acesso incorreta." });
    return false;
  }

  failures.delete(ip);
  return true;
}
