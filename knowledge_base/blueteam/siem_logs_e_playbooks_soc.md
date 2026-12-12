# Guia Prático de SIEM, Logs e Playbooks de SOC (Blue Team)

Este guia resume as práticas essenciais de monitoramento, análise de logs e resposta rápida utilizadas por analistas de **SOC (Security Operations Center)** em ambientes reais.

## 1. O Papel do SIEM na Operação de Defesa
Um **SIEM (Security Information and Event Management)** centraliza logs de múltiplas fontes (firewalls, servidores Linux/Windows, EDR, Active Directory, provedores de identidade e aplicações web) e aplica regras de correlação para transformar milhões de eventos brutos em alertas acionáveis.

### Fontes de Logs Prioritárias
- **Linux**: `/var/log/auth.log` (Ubuntu/Debian), `/var/log/secure` (RHEL), `/var/log/syslog`, auditoria `auditd`.
- **Windows / Active Directory**:
  - `Event ID 4624`: Logon bem-sucedido (observar Logon Type 3 rede e 10 RDP).
  - `Event ID 4625`: Falha de logon (identifica brute force e password spraying).
  - `Event ID 4672`: Privilégios administrativos atribuídos.
  - `Event ID 4688` / Sysmon `Event ID 1`: Criação de processo (essencial para detectar PowerShell codificado e LOLBins).
  - `Event ID 4698`: Criação de tarefa agendada (tática MITRE ATT&CK: *Persistence*).
- **Rede & Perímetro**: Logs de DNS (porta 53), proxy HTTP/HTTPS, firewall stateful e VPN (detecção de *impossible travel*).

## 2. Playbook SOC N1 — Triagem de Phishing
1. **Preservar evidências**: Analise o arquivo `.eml` original sem clicar em links na máquina de trabalho.
2. **Validar autenticação de e-mail**: Verifique os cabeçalhos `SPF`, `DKIM` e `DMARC` (`Authentication-Results`).
3. **Inspecionar domínios e anexos**: Cheque reputação do domínio remetente, URLs redirecionadas e hashes SHA-256 de anexos em ferramentas de Threat Intelligence ou em ambiente descartável (Windows Sandbox / VM isolada).
4. **Conter**: Bloqueie o remetente/domínio no gateway de e-mail e remova mensagens idênticas de outras caixas de entrada.
5. **Verificar impacto**: Confirme nos logs de proxy/DNS e identidade se algum usuário clicou ou inseriu credenciais; se sim, revogue sessões ativas e redefina senha + MFA imediatamente.

## 3. Playbook SOC N1 — Força Bruta SSH e Comprometimento Linux
1. **Detectar no terminal ou SIEM**:
   - `grep -i "Failed password" /var/log/auth.log | tail -n 25`
   - `grep -i "Accepted" /var/log/auth.log | tail -n 20`
2. **Correlacionar**: Um pico de falhas seguido por um `Accepted password` do mesmo IP externo é alerta crítico (prioridade P1).
3. **Conter sem destruir evidências**:
   - Isole o host na rede (via EDR ou regra de firewall/VLAN) mantendo a máquina ligada para preservar processos e conexões na RAM.
   - Audite processos (`ps aux`), sockets (`ss -tulnp`), chaves em `~/.ssh/authorized_keys` e tarefas agendadas (`crontab -l`, `/etc/cron*`).
4. **Erradicar e Recuperar**: Remova persistências, rotacione chaves SSH/credenciais, aplique patches (`apt update && apt upgrade`) e valide o retorno seguro.
5. **Lições Aprendidas (NIST SP 800-61)**: Desative login SSH por senha (`PasswordAuthentication no`), exija chaves `Ed25519`, ative `fail2ban` e refine a regra de correlação no SIEM.

## 4. Mapeamento MITRE ATT&CK para Detecção
- **Tática** = objetivo do atacante (ex.: *Initial Access*, *Credential Access*, *Persistence*, *Lateral Movement*, *Exfiltration*).
- **Técnica** = método concreto usado (ex.: *Phishing*, *Valid Accounts*, *Scheduled Task/Job*).
- **Regra de ouro Purple Team**: Cada técnica relevante para o ambiente deve ter pelo menos uma fonte de log coletada e uma regra de alerta validada.
