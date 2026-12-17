import { authorize, sendJson } from "../lib/vercel-auth.js";

const SYSTEM_PROMPT =
  "Você é Nino X, um assistente pessoal que conversa em português do Brasil. " +
  "Seja natural, claro e conciso, normalmente em até três frases. " +
  "Você está hospedado em um servidor web e não pode abrir aplicativos do computador, " +
  "controlar a tela ou afirmar que executou ações locais. O navegador trata comandos " +
  "simples de hora, data, sites e pesquisa.";

export default async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return sendJson(res, 405, { error: "Método não permitido." });
  }
  if (!authorize(req, res)) return;

  const body = req.body;
  const text = typeof body?.text === "string" ? body.text.trim() : "";
  if (!text || text.length > 2000) {
    return sendJson(res, 400, { error: "Escreva uma mensagem de até 2.000 caracteres." });
  }

  const history = Array.isArray(body.history) ? body.history.slice(-10) : [];
  const messages = [{ role: "system", content: SYSTEM_PROMPT }];
  for (const item of history) {
    if (
      item &&
      (item.role === "user" || item.role === "assistant") &&
      typeof item.content === "string" &&
      item.content.length <= 2000
    ) {
      messages.push({ role: item.role, content: item.content });
    }
  }
  messages.push({ role: "user", content: text });

  try {
    const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST",
      headers: {
        "Authorization": "Bearer " + process.env.GROQ_API_KEY,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        model: process.env.NINO_GROQ_MODEL || "openai/gpt-oss-120b",
        messages,
        max_tokens: 256,
        temperature: 0.4
      })
    });

    if (!response.ok) {
      return sendJson(res, 502, {
        error: "O provedor de IA não respondeu. Confira a chave e o modelo no Vercel."
      });
    }
    const result = await response.json();
    const answer = result?.choices?.[0]?.message?.content;
    if (typeof answer !== "string" || !answer.trim()) {
      return sendJson(res, 502, { error: "O provedor não retornou uma resposta de texto." });
    }
    return sendJson(res, 200, { text: answer.trim(), provider: "Groq" });
  } catch {
    return sendJson(res, 502, { error: "Não consegui acessar o provedor de IA agora." });
  }
}
