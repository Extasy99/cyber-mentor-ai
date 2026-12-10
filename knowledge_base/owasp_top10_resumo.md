# OWASP Top 10 — Resumo Prático para Estudos de Cibersegurança

A **OWASP Top 10** lista os riscos de segurança mais críticos em aplicações web. Entender cada categoria exige saber **como a falha ocorre**, **como identificar em laboratório autorizado** (ex.: OWASP Juice Shop / DVWA) e **como corrigir no código**.

## 1. Broken Access Control (Quebra de Controle de Acesso)
- **O que é:** Usuários conseguem acessar recursos ou executar ações fora de suas permissões (ex.: alterar `user_id=102` na URL para ver dados de outro usuário — **IDOR**).
- **Mitigação:** Validar autorização no servidor (*server-side*) em toda requisição, negar acesso por padrão (*deny by default*) e usar controle baseado em papéis/atributos (RBAC/ABAC).

## 2. Cryptographic Failures (Falhas Criptográficas)
- **O que é:** Exposição de dados sensíveis por falta de criptografia em trânsito (HTTP sem TLS), uso de algoritmos fracos (MD5/SHA1 para senhas) ou chaves hardcoded no repositório Git.
- **Mitigação:** TLS 1.2/1.3 obrigatório, hashing de senhas com **Argon2id** ou **bcrypt**, e gestão de segredos via variáveis de ambiente / cofres (nunca no Git).

## 3. Injection (SQL Injection, Command Injection, SSTI)
- **O que é:** Dados não confiáveis fornecidos pelo usuário são concatenados diretamente em comandos SQL, shell ou templates e interpretados como código.
- **Mitigação:** Usar sempre **Prepared Statements / consultas parametrizadas** (nunca concatenar strings SQL), ORMs seguros, validação estrita de entrada (*allowlist*) e evitar `shell=True` ao chamar processos no Python.

## 4. Insecure Design (Design Inseguro)
- **O que é:** Ausência de controles de segurança desde a arquitetura (ex.: falta de *rate limiting* em login ou fluxos de recuperação de senha previsíveis).
- **Mitigação:** Modelagem de ameaças (*Threat Modeling*), separação de camadas e limitação de taxa (*rate limiting*).

## 5. Security Misconfiguration (Configuração Incorreta)
- **O que é:** Credenciais padrão, modo `DEBUG=True` em produção, portas administrativas expostas, cabeçalhos HTTP de segurança ausentes (`CSP`, `HSTS`, `X-Content-Type-Options`).
- **Mitigação:** Hardening automatizado, princípio do menor privilégio e revisão periódica de configurações.

## 6. Cross-Site Scripting (XSS) — Parte de Injection
- **O que é:** Injeção de JavaScript malicioso em páginas vistas por outros usuários (Refletido, Armazenado ou DOM-based).
- **Mitigação:** Escapar corretamente saídas no contexto HTML/JS, aplicar **Content Security Policy (CSP)** e marcar cookies de sessão com `HttpOnly`, `Secure` e `SameSite`.
