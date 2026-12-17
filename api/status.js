import { authorize, sendJson } from "../lib/vercel-auth.js";

export default function handler(req, res) {
  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    return sendJson(res, 405, { error: "Método não permitido." });
  }

  const configured = Boolean(
    process.env.GROQ_API_KEY && (process.env.NINO_BETA_PASSWORD || "").length >= 24
  );
  if (!configured) {
    return sendJson(res, 200, {
      configured: false,
      provider: "Groq",
      message: "Defina GROQ_API_KEY e NINO_BETA_PASSWORD nas variáveis do Vercel."
    });
  }

  if (!authorize(req, res)) return;
  return sendJson(res, 200, { configured: true, provider: "Groq", voice: true });
}
