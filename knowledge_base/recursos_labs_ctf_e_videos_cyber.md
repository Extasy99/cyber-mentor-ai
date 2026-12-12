# Recursos Oficiais de Prática: Labs, CTFs, Documentação e Canais de Cibersegurança

Para evoluir com consistência e evitar o platô de "só ler teoria", combine a trilha interativa do **CyberMentor AI** (lições + revisão espaçada SM-2) com prática guiada nos laboratórios oficiais abaixo.

## 1. Laboratórios Práticos Gratuitos e Guiados
- **TryHackMe** (`https://tryhackme.com`): Trilhas interativas passo a passo no navegador para **Pre-Security**, **Linux Fundamentals**, **SOC Level 1** e **Jr Penetration Tester**.
- **PortSwigger Web Security Academy** (`https://portswigger.net/web-security`): A referência mundial gratuita para aprender **SQLi, XSS, CSRF, IDOR, SSRF e Autenticação** com laboratórios práticos integrados ao Burp Suite.
- **OverTheWire — Bandit** (`https://overthewire.org/wargames/bandit/`): Wargame clássico via SSH para dominar terminal Linux, pipes, `grep`, `find`, permissões e scripting.
- **Hack The Box Academy** (`https://academy.hackthebox.com`): Módulos estruturados de redes, Linux, Active Directory, Blue Team e Pentest.
- **Blue Team Labs Online (BTLO)** (`https://blueteamlabs.online`): Investigações práticas de SOC, análise de logs, PCAPs no Wireshark, phishing e resposta a incidentes.
- **OWASP Juice Shop** (Docker local): Aplicação web intencionalmente vulnerável para treinar OWASP Top 10 offline em `127.0.0.1:3000`.

## 2. Documentação e Padrões Oficiais (Base da Área)
- **NIST Cybersecurity Framework (CSF) 2.0**: Referência de governança e gestão de riscos (Govern, Identify, Protect, Detect, Respond, Recover).
- **NIST SP 800-61r3**: Guia oficial de Resposta a Incidentes para times de Blue Team e SOC.
- **MITRE ATT&CK** (`https://attack.mitre.org`): Matriz global de Táticas e Técnicas de adversários com mapeamento de mitigações e fontes de detecção.
- **OWASP Top 10 & OWASP WSTG** (`https://owasp.org`): Padrão de segurança para aplicações web e guia completo de testes.
- **OWASP Top 10 for LLM Applications**: Guia de referência para proteger sistemas com IA, RAG e agentes (LLM01 Prompt Injection, LLM06 Excessive Agency).

## 3. Rotina Recomendada (Anti-Platô)
1. **10 min/dia — Revisão SRS (SM-2)** no CyberMentor AI para manter comandos Linux, portas, filtros Wireshark, OWASP e MITRE frescos na memória.
2. **15 min/dia — 1 Etapa Interativa (20 questões)** + **Click-a-Term** minerando qualquer termo novo para o SRS.
3. **20–30 min — Prática Hands-On**: Rodar comandos no Ubuntu WSL2, analisar capturas no Wireshark ou resolver 1 laboratório no PortSwigger / TryHackMe / OverTheWire.
4. **Portfólio semanal**: Documentar o que aprendeu em um pequeno write-up ou script Python no GitHub (sempre com `.gitignore` e sem credenciais).
