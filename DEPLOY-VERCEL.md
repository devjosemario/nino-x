# Publicar a beta web no Vercel

A publicação do Vercel é uma versão online separada da beta local. O navegador acessa a API serverless em `api/`, e a conversa e a transcrição de voz usam a Groq. A senha e a chave ficam como variáveis privadas do projeto Vercel. Esta implantação não consegue abrir programas ou controlar o computador do visitante.

## Configurar

1. No Vercel, importe o repositório `devjosemario/nino-x`.
2. Selecione a branch `codex/nino-x-beta-web` e o preset **Other**. O `vercel.json` aponta a pasta pública `public` e define as funções da pasta `api`.
3. Em **Settings > Environment Variables**, adicione no mínimo:
   - `GROQ_API_KEY`: sua chave de API da Groq. Cadastre diretamente no painel do Vercel; não a coloque no Git.
   - `NINO_BETA_PASSWORD`: senha forte e exclusiva, com pelo menos 24 caracteres. Compartilhe-a apenas com quem deve acessar a beta.
4. Opcionalmente, configure `NINO_GROQ_MODEL` (padrão `openai/gpt-oss-120b`) e `NINO_STT_MODEL` (padrão `whisper-large-v3-turbo`).
5. Faça o deploy. Ao mudar variáveis, crie um novo deploy. Para atualizar a beta, envie commits para a branch selecionada.

O formulário de acesso mantém a senha apenas na sessão atual do navegador. As chamadas verificam a mesma origem e limitam tentativas incorretas. O áudio gravado pela interface tem limite de 20 segundos e 2 MB; o navegador precisa permitir microfone e HTTPS. Comandos básicos de hora/data e abertura de sites são tratados no navegador. O chat e a transcrição de voz são enviados à Groq.

## Testar localmente

Instale Node.js 20 ou superior. Defina as variáveis `GROQ_API_KEY` e `NINO_BETA_PASSWORD` no ambiente de desenvolvimento e use o Vercel CLI para iniciar a aplicação. Não use uma chave real em arquivos versionados. A versão local Python continua disponível pelas instruções de `README.md`.
