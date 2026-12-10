# Guia Prático de Redes, TCP/IP e Filtros no Wireshark

## Camadas Essenciais (Modelo TCP/IP)
1. **Acesso à Rede (Camada 1–2):** Ethernet, Wi-Fi, endereços **MAC** e protocolo **ARP** (resolve IP -> MAC na rede local).
2. **Internet (Camada 3):** Endereçamento **IP** (IPv4/IPv6), roteamento e **ICMP** (`ping`, `traceroute`).
3. **Transporte (Camada 4):**
   - **TCP:** orientado a conexão, confiável, inicia com *Three-Way Handshake* (`SYN` -> `SYN-ACK` -> `ACK`).
   - **UDP:** sem conexão, baixa latência (usado em DNS, DHCP, VoIP, QUIC).
4. **Aplicação (Camada 7):** HTTP/HTTPS, DNS, SSH, SMB, RDP, SMTP.

## Portas Clássicas para Memorizar
| Porta | Protocolo | Serviço | Atenção de Segurança |
| :--- | :--- | :--- | :--- |
| 22 | TCP | SSH | Desabilitar login root com senha; usar chaves SSH |
| 53 | UDP/TCP | DNS | Monitorar exfiltração via DNS tunneling e spoofing |
| 80 / 443 | TCP | HTTP / HTTPS | Sempre redirecionar HTTP para HTTPS com TLS forte |
| 445 | TCP | SMB | Nunca expor na internet; alvo clássico de movimento lateral |
| 3389 | TCP | RDP | Proteger atrás de VPN e MFA |

## Filtros de Exibição Mais Úteis no Wireshark
- Filtrar por IP específico: `ip.addr == 192.168.0.10`
- Apenas tráfego HTTP (texto claro): `http`
- Requisições HTTP POST (ex.: logins/formulários): `http.request.method == "POST"`
- Consultas DNS: `dns`
- Início de conexões TCP (detectar varreduras SYN scan): `tcp.flags.syn == 1 and tcp.flags.ack == 0`
- Pacotes com erro / reset de conexão: `tcp.flags.reset == 1`
- Handshake TLS (ver SNI — domínio acessado): `tls.handshake.type == 1`
- Seguir uma conversa completa: clique direito no pacote -> **Follow -> TCP Stream**.
