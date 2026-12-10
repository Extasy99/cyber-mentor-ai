# Linux para Cibersegurança e Isolamento de Laboratórios

## Permissões e Identidade no Linux
- Cada arquivo/pasta tem permissões para **Dono (u)**, **Grupo (g)** e **Outros (o)**: `r` (4 = leitura), `w` (2 = escrita), `x` (1 = execução).
- Exemplo: `chmod 600 ~/.ssh/id_ed25519` (apenas o dono lê e escreve — obrigatório para chaves SSH privadas).
- **SUID (`4xxx`):** binários com bit SUID executam com privilégio do dono (frequentemente `root`). Em auditorias defensivas, listar SUIDs incomuns ajuda a detectar vetores de escalação de privilégio:
  `find / -perm -4000 -type f 2>/dev/null`

## Comandos Essenciais de Diagnóstico e Blue Team
- Processos em execução: `ps aux` ou `htop`
- Portas e sockets abertos no host: `ss -tulnp`
- Logs do sistema (systemd): `journalctl -u ssh -n 50` e `/var/log/auth.log`
- Verificar integridade de arquivo (hash): `sha256sum arquivo.iso`
- Buscar strings legíveis em binário: `strings -n 8 binario`

## Regras de Ouro para Labs Isolados (VMware / Docker / WSL2)
1. **Rede `NAT`:** usar para atualizar o Kali ou conectar a VPNs de plataformas de treino (TryHackMe / Hack The Box).
2. **Rede `Host-Only` / `LAN Segment`:** usar quando conectar sua VM Kali a uma VM vulnerável local (isolamento total da rede doméstica).
3. **Nunca use `Bridged`** em máquinas propositalmente vulneráveis.
4. **Snapshots:** sempre tire um Snapshot da VM limpa antes de iniciar experimentos.
5. **WSL2 vs VM:** use o WSL2 para estudos rápidos, Docker e automação; use a VM completa no VMware para ferramentas ofensivas e testes com alvos vulneráveis.
