"""Gera 132 ilustracoes vetoriais estilo Duolingo (SVG) de Ciberseguranca.

Cria ilustracoes flat-vector limpas (viewBox="0 0 640 420") para todos os itens
das 22 etapas em src/cyber_mentor/lessons_data/, salvas em
src/cyber_mentor/web/scenes/<item_id>.svg.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS_DIR = ROOT / "src" / "cyber_mentor" / "lessons_data"
SCENES_DIR = ROOT / "src" / "cyber_mentor" / "web" / "scenes"

STROKE = "#1E293B"

PALETTES = {
    "cyber_indigo": ("#EEF2FF", "#E0E7FF", "#C7D2FE"),
    "cyber_mint": ("#ECFDF5", "#D1FAE5", "#A7F3D0"),
    "cyber_sky": ("#F0F9FF", "#E0F2FE", "#BAE6FD"),
    "cyber_amber": ("#FFFBEB", "#FEF3C7", "#FDE68A"),
    "cyber_rose": ("#FFF1F2", "#FFE4E6", "#FECDD3"),
    "cyber_violet": ("#F5F3FF", "#EDE9FE", "#DDD6FE"),
}


def _wrap(body: str, x: float, y: float, scale: float = 1.0, rot: float = 0.0) -> str:
    tf = f"translate({x:.1f} {y:.1f})"
    if rot:
        tf += f" rotate({rot:.1f})"
    if scale != 1.0:
        tf += f" scale({scale:.3f})"
    return f'<g transform="{tf}">{body}</g>'


# ==============================================================================
# Biblioteca de componentes vetoriais de Ciberseguranca (centrados em 0,0)
# ==============================================================================

def p_shadow(rx: float = 110, ry: float = 16) -> str:
    return f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="#1E293B" opacity="0.11"/>'


def p_sparkle(color: str = "#F59E0B") -> str:
    return (
        f'<path d="M0 -13 Q2 -2 13 0 Q2 2 0 13 Q-2 2 -13 0 Q-2 -2 0 -13 Z" '
        f'fill="{color}" stroke="{STROKE}" stroke-width="2" stroke-linejoin="round"/>'
    )


def p_shield(color: str = "#6366F1", inner: str = "#818CF8") -> str:
    return (
        f'<path d="M0 -72 L60 -46 L52 16 Q42 54 0 74 Q-42 54 -52 16 L-60 -46 Z" '
        f'fill="{color}" stroke="{STROKE}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="M0 -56 L44 -36 L38 12 Q30 42 0 58 Q-30 42 -38 12 L-44 -36 Z" '
        f'fill="{inner}" opacity="0.55"/>'
        f'<path d="M-18 2 L-4 16 L22 -14" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def p_padlock(color: str = "#F59E0B", open_shackle: bool = False) -> str:
    shackle = (
        f'<path d="M-24 -22 V-44 A24 24 0 0 1 24 -44 V-32" fill="none" stroke="#94A3B8" stroke-width="10" stroke-linecap="round"/>'
        if open_shackle
        else f'<path d="M-24 -20 V-42 A24 24 0 0 1 24 -42 V-20" fill="none" stroke="#94A3B8" stroke-width="10" stroke-linecap="round"/>'
    )
    return (
        shackle
        + f'<rect x="-42" y="-22" width="84" height="68" rx="14" fill="{color}" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="0" cy="8" r="10" fill="{STROKE}"/>'
        f'<rect x="-4" y="14" width="8" height="16" rx="3" fill="{STROKE}"/>'
    )


def p_terminal(accent: str = "#34D399") -> str:
    return (
        f'<rect x="-105" y="-68" width="210" height="136" rx="14" fill="#1E293B" stroke="{STROKE}" stroke-width="4"/>'
        f'<rect x="-105" y="-68" width="210" height="28" rx="14" fill="#334155" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="-82" cy="-54" r="5" fill="#F87171"/>'
        f'<circle cx="-64" cy="-54" r="5" fill="#FBBF24"/>'
        f'<circle cx="-46" cy="-54" r="5" fill="#34D399"/>'
        f'<path d="M-82 -20 L-68 -10 L-82 0" fill="none" stroke="{accent}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="-56" y="-14" width="82" height="9" rx="4.5" fill="{accent}"/>'
        f'<rect x="-82" y="12" width="136" height="8" rx="4" fill="#64748B"/>'
        f'<rect x="-82" y="28" width="108" height="8" rx="4" fill="#94A3B8"/>'
        f'<rect x="-82" y="44" width="64" height="8" rx="4" fill="#38BDF8"/>'
    )


def p_gpu_chip() -> str:
    pins_h = "".join(
        f'<rect x="{-68 + i*22}" y="-74" width="10" height="14" rx="3" fill="#FBBF24" stroke="{STROKE}" stroke-width="2.5"/>'
        f'<rect x="{-68 + i*22}" y="60" width="10" height="14" rx="3" fill="#FBBF24" stroke="{STROKE}" stroke-width="2.5"/>'
        for i in range(7)
    )
    pins_v = "".join(
        f'<rect x="-88" y="{-44 + i*22}" width="14" height="10" rx="3" fill="#FBBF24" stroke="{STROKE}" stroke-width="2.5"/>'
        f'<rect x="74" y="{-44 + i*22}" width="14" height="10" rx="3" fill="#FBBF24" stroke="{STROKE}" stroke-width="2.5"/>'
        for i in range(5)
    )
    return (
        pins_h + pins_v
        + f'<rect x="-74" y="-60" width="148" height="120" rx="16" fill="#0F172A" stroke="{STROKE}" stroke-width="4.5"/>'
        f'<rect x="-46" y="-36" width="92" height="72" rx="10" fill="#6366F1" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<circle cx="-18" cy="-10" r="10" fill="#34D399" stroke="{STROKE}" stroke-width="2.5"/>'
        f'<circle cx="18" cy="-10" r="10" fill="#38BDF8" stroke="{STROKE}" stroke-width="2.5"/>'
        f'<circle cx="-18" cy="16" r="10" fill="#F472B6" stroke="{STROKE}" stroke-width="2.5"/>'
        f'<circle cx="18" cy="16" r="10" fill="#FBBF24" stroke="{STROKE}" stroke-width="2.5"/>'
    )


def p_firewall_wall() -> str:
    bricks = []
    for row in range(4):
        y = -52 + row * 28
        offset = 18 if row % 2 else 0
        for col in range(4):
            x = -92 + col * 48 + (offset if col < 3 else 0)
            w = 42 if not (row % 2 and col == 3) else 24
            if x + w <= 96:
                bricks.append(
                    f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="5" fill="#EF4444" stroke="{STROKE}" stroke-width="3.5"/>'
                )
    return (
        "".join(bricks)
        + f'<path d="M-96 60 H96" stroke="{STROKE}" stroke-width="5" stroke-linecap="round"/>'
    )


def p_packet_stream() -> str:
    return (
        f'<path d="M-120 -18 H120" stroke="#94A3B8" stroke-width="6" stroke-dasharray="10 8" stroke-linecap="round"/>'
        f'<path d="M-120 26 H120" stroke="#94A3B8" stroke-width="6" stroke-dasharray="10 8" stroke-linecap="round"/>'
        f'<rect x="-86" y="-34" width="44" height="30" rx="8" fill="#38BDF8" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="-18" y="-34" width="44" height="30" rx="8" fill="#34D399" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="52" y="-34" width="44" height="30" rx="8" fill="#F87171" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="-52" y="10" width="44" height="30" rx="8" fill="#A78BFA" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="20" y="10" width="44" height="30" rx="8" fill="#FBBF24" stroke="{STROKE}" stroke-width="3.5"/>'
    )


def p_radar_siem() -> str:
    return (
        f'<circle cx="0" cy="0" r="70" fill="#0F172A" stroke="{STROKE}" stroke-width="4.5"/>'
        f'<circle cx="0" cy="0" r="50" fill="none" stroke="#10B981" stroke-width="2.5" opacity="0.65"/>'
        f'<circle cx="0" cy="0" r="28" fill="none" stroke="#10B981" stroke-width="2.5" opacity="0.65"/>'
        f'<line x1="-66" y1="0" x2="66" y2="0" stroke="#10B981" stroke-width="2" opacity="0.45"/>'
        f'<line x1="0" y1="-66" x2="0" y2="66" stroke="#10B981" stroke-width="2" opacity="0.45"/>'
        f'<path d="M0 0 L48 -42 A64 64 0 0 1 64 0 Z" fill="#34D399" opacity="0.35"/>'
        f'<line x1="0" y1="0" x2="48" y2="-42" stroke="#34D399" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="28" cy="-24" r="7" fill="#F87171" stroke="#FFFFFF" stroke-width="2.5"/>'
        f'<circle cx="-24" cy="22" r="5" fill="#FBBF24"/>'
        f'<circle cx="0" cy="0" r="6" fill="#34D399"/>'
    )


def p_alert_bell() -> str:
    return (
        f'<path d="M-30 22 C-30 -12 -22 -36 0 -36 C22 -36 30 -12 30 22 L40 34 H-40 Z" '
        f'fill="#F59E0B" stroke="{STROKE}" stroke-width="4" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-42" r="7" fill="#FBBF24" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<circle cx="0" cy="40" r="9" fill="#D97706" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<path d="M-46 -18 Q-54 -4 -46 10 M46 -18 Q54 -4 46 10" fill="none" stroke="#EF4444" stroke-width="4.5" stroke-linecap="round"/>'
    )


def p_phishing_email() -> str:
    return (
        f'<rect x="-78" y="-36" width="156" height="100" rx="14" fill="#FFFFFF" stroke="{STROKE}" stroke-width="4"/>'
        f'<path d="M-74 -30 L0 20 L74 -30" fill="none" stroke="{STROKE}" stroke-width="4" stroke-linejoin="round"/>'
        f'<path d="M0 -88 V-26 Q0 -4 -18 -4 Q-32 -4 -32 -18" fill="none" stroke="#EF4444" stroke-width="6" stroke-linecap="round"/>'
        f'<polygon points="-32,-26 -40,-14 -24,-14" fill="#EF4444"/>'
    )


def p_key_vault() -> str:
    return (
        f'<rect x="-66" y="-66" width="132" height="132" rx="22" fill="#475569" stroke="{STROKE}" stroke-width="4.5"/>'
        f'<rect x="-50" y="-50" width="100" height="100" rx="14" fill="#64748B" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<circle cx="0" cy="0" r="30" fill="#CBD5E1" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="0" cy="0" r="11" fill="#F59E0B" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<line x1="0" y1="-26" x2="0" y2="-11" stroke="{STROKE}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<line x1="0" y1="11" x2="0" y2="26" stroke="{STROKE}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<line x1="-26" y1="0" x2="-11" y2="0" stroke="{STROKE}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<line x1="11" y1="0" x2="26" y2="0" stroke="{STROKE}" stroke-width="4.5" stroke-linecap="round"/>'
    )


def p_key(color: str = "#FBBF24") -> str:
    return (
        f'<circle cx="-38" cy="0" r="24" fill="{color}" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="-42" cy="0" r="8" fill="#FFFFFF" stroke="{STROKE}" stroke-width="3"/>'
        f'<rect x="-14" y="-8" width="76" height="16" rx="6" fill="{color}" stroke="{STROKE}" stroke-width="4"/>'
        f'<rect x="26" y="8" width="12" height="16" rx="3" fill="{color}" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="46" y="8" width="12" height="22" rx="3" fill="{color}" stroke="{STROKE}" stroke-width="3.5"/>'
    )


def p_database(color: str = "#3B82F6") -> str:
    return (
        f'<path d="M-56 -42 V44 A56 18 0 0 0 56 44 V-42 Z" fill="{color}" stroke="{STROKE}" stroke-width="4"/>'
        f'<ellipse cx="0" cy="-42" rx="56" ry="18" fill="#93C5FD" stroke="{STROKE}" stroke-width="4"/>'
        f'<path d="M-56 -12 A56 18 0 0 0 56 -12" fill="none" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<path d="M-56 16 A56 18 0 0 0 56 16" fill="none" stroke="{STROKE}" stroke-width="3.5"/>'
    )


def p_router_topology() -> str:
    return (
        f'<line x1="0" y1="0" x2="-82" y2="-48" stroke="{STROKE}" stroke-width="4" stroke-dasharray="6 5"/>'
        f'<line x1="0" y1="0" x2="82" y2="-48" stroke="{STROKE}" stroke-width="4" stroke-dasharray="6 5"/>'
        f'<line x1="0" y1="0" x2="-82" y2="52" stroke="{STROKE}" stroke-width="4" stroke-dasharray="6 5"/>'
        f'<line x1="0" y1="0" x2="82" y2="52" stroke="{STROKE}" stroke-width="4" stroke-dasharray="6 5"/>'
        f'<circle cx="0" cy="0" r="30" fill="#6366F1" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="-82" cy="-48" r="20" fill="#34D399" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<circle cx="82" cy="-48" r="20" fill="#38BDF8" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<circle cx="-82" cy="52" r="20" fill="#FBBF24" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<circle cx="82" cy="52" r="20" fill="#F87171" stroke="{STROKE}" stroke-width="3.5"/>'
    )


def p_mfa_phone() -> str:
    return (
        f'<rect x="-42" y="-70" width="84" height="140" rx="16" fill="#1E293B" stroke="{STROKE}" stroke-width="4"/>'
        f'<rect x="-32" y="-52" width="64" height="98" rx="8" fill="#E0F2FE" stroke="{STROKE}" stroke-width="3"/>'
        f'<circle cx="0" cy="-16" r="18" fill="#22C55E" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<path d="M-8 -16 L-2 -10 L10 -22" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="-20" y="14" width="40" height="8" rx="4" fill="#38BDF8"/>'
        f'<rect x="-14" y="28" width="28" height="8" rx="4" fill="#94A3B8"/>'
        f'<circle cx="0" cy="58" r="5" fill="#94A3B8"/>'
    )


def p_container_box(color: str = "#0EA5E9") -> str:
    ribs = "".join(
        f'<line x1="{-60 + i*24}" y1="-34" x2="{-60 + i*24}" y2="38" stroke="{STROKE}" stroke-width="3.5"/>'
        for i in range(6)
    )
    return (
        f'<rect x="-86" y="-44" width="172" height="92" rx="12" fill="{color}" stroke="{STROKE}" stroke-width="4.5"/>'
        + ribs
        + f'<rect x="-78" y="-60" width="42" height="16" rx="5" fill="#38BDF8" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="-26" y="-60" width="42" height="16" rx="5" fill="#818CF8" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<rect x="26" y="-60" width="42" height="16" rx="5" fill="#34D399" stroke="{STROKE}" stroke-width="3.5"/>'
    )


def p_git_branch() -> str:
    return (
        f'<line x1="-54" y1="-56" x2="-54" y2="56" stroke="{STROKE}" stroke-width="7" stroke-linecap="round"/>'
        f'<path d="M-54 20 C-54 -12 42 12 42 -28" fill="none" stroke="#8B5CF6" stroke-width="7" stroke-linecap="round"/>'
        f'<circle cx="-54" cy="-56" r="15" fill="#34D399" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="-54" cy="56" r="15" fill="#60A5FA" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="42" cy="-28" r="15" fill="#A78BFA" stroke="{STROKE}" stroke-width="4"/>'
    )


def p_folder(color: str = "#FBBF24") -> str:
    return (
        f'<path d="M-74 -42 H-22 L-8 -26 H74 V50 H-74 Z" fill="{color}" stroke="{STROKE}" stroke-width="4" stroke-linejoin="round"/>'
        f'<rect x="-64" y="-12" width="128" height="54" rx="8" fill="#FEF08A" stroke="{STROKE}" stroke-width="3"/>'
    )


def p_magnifier() -> str:
    return (
        f'<line x1="22" y1="22" x2="62" y2="62" stroke="{STROKE}" stroke-width="11" stroke-linecap="round"/>'
        f'<circle cx="-8" cy="-8" r="42" fill="#BAE6FD" stroke="{STROKE}" stroke-width="5"/>'
        f'<path d="M-24 -22 A24 24 0 0 1 6 -28" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>'
    )


def p_document(color: str = "#FFFFFF") -> str:
    return (
        f'<path d="M-52 -66 H24 L52 -38 V66 H-52 Z" fill="{color}" stroke="{STROKE}" stroke-width="4" stroke-linejoin="round"/>'
        f'<path d="M24 -66 V-38 H52" fill="#E2E8F0" stroke="{STROKE}" stroke-width="3.5" stroke-linejoin="round"/>'
        f'<rect x="-34" y="-22" width="68" height="9" rx="4.5" fill="#6366F1"/>'
        f'<rect x="-34" y="-2" width="68" height="8" rx="4" fill="#94A3B8"/>'
        f'<rect x="-34" y="16" width="52" height="8" rx="4" fill="#94A3B8"/>'
        f'<rect x="-34" y="34" width="60" height="8" rx="4" fill="#34D399"/>'
    )


def p_ai_brain() -> str:
    return (
        f'<circle cx="0" cy="0" r="56" fill="#818CF8" stroke="{STROKE}" stroke-width="4.5"/>'
        f'<circle cx="-24" cy="-16" r="12" fill="#E0E7FF" stroke="{STROKE}" stroke-width="3"/>'
        f'<circle cx="24" cy="-16" r="12" fill="#E0E7FF" stroke="{STROKE}" stroke-width="3"/>'
        f'<circle cx="0" cy="24" r="12" fill="#34D399" stroke="{STROKE}" stroke-width="3"/>'
        f'<line x1="-14" y1="-16" x2="14" y2="-16" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<line x1="-18" y1="-6" x2="-6" y2="14" stroke="{STROKE}" stroke-width="3.5"/>'
        f'<line x1="18" y1="-6" x2="6" y2="14" stroke="{STROKE}" stroke-width="3.5"/>'
    )


def p_timeline() -> str:
    return (
        f'<line x1="-115" y1="0" x2="115" y2="0" stroke="{STROKE}" stroke-width="6" stroke-linecap="round"/>'
        f'<circle cx="-90" cy="0" r="18" fill="#60A5FA" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="-30" cy="0" r="18" fill="#F59E0B" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="30" cy="0" r="18" fill="#F87171" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="90" cy="0" r="18" fill="#34D399" stroke="{STROKE}" stroke-width="4"/>'
    )


def p_warning() -> str:
    return (
        f'<path d="M0 -42 L44 34 H-44 Z" fill="#F59E0B" stroke="{STROKE}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<line x1="0" y1="-14" x2="0" y2="10" stroke="{STROKE}" stroke-width="6" stroke-linecap="round"/>'
        f'<circle cx="0" cy="22" r="4" fill="{STROKE}"/>'
    )


def p_checkmark(color: str = "#22C55E") -> str:
    return (
        f'<circle cx="0" cy="0" r="34" fill="{color}" stroke="{STROKE}" stroke-width="4"/>'
        f'<path d="M-14 2 L-4 13 L17 -12" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def p_triad() -> str:
    return (
        f'<polygon points="0,-70 72,54 -72,54" fill="#E0E7FF" stroke="{STROKE}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-70" r="20" fill="#6366F1" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="72" cy="54" r="20" fill="#34D399" stroke="{STROKE}" stroke-width="4"/>'
        f'<circle cx="-72" cy="54" r="20" fill="#38BDF8" stroke="{STROKE}" stroke-width="4"/>'
    )


def p_sandbox_bubble() -> str:
    return (
        f'<circle cx="0" cy="0" r="88" fill="#E0F2FE" fill-opacity="0.65" stroke="#0284C7" stroke-width="4.5" stroke-dasharray="10 8"/>'
        f'<rect x="-46" y="-32" width="92" height="62" rx="10" fill="#334155" stroke="{STROKE}" stroke-width="4"/>'
        f'<rect x="-36" y="-22" width="72" height="42" rx="5" fill="#38BDF8"/>'
    )


def _pick_composition(item_id: str, text: str, key: str) -> tuple[str, list[str]]:
    """Seleciona paleta e composicao flat-vector coerente com cada cenario de ciberseguranca."""
    low = f"{item_id} {text} {key}".lower()

    if "firewall" in low or "inbound" in low:
        return "cyber_rose", [
            _wrap(p_shadow(130, 18), 320, 344),
            _wrap(p_firewall_wall(), 275, 220, 1.05),
            _wrap(p_shield("#22C55E", "#4ADE80"), 415, 225, 0.95),
            _wrap(p_sparkle("#F59E0B"), 148, 118, 0.95),
        ]
    if "phishing" in low:
        return "cyber_amber", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_phishing_email(), 265, 232, 1.05),
            _wrap(p_shield("#6366F1", "#818CF8"), 430, 220, 0.95),
            _wrap(p_sparkle("#EF4444"), 155, 118, 0.9),
        ]
    if "siem" in low or "radar" in low or "impossible travel" in low:
        return "cyber_mint", [
            _wrap(p_shadow(125, 18), 320, 342),
            _wrap(p_radar_siem(), 275, 215, 1.15),
            _wrap(p_alert_bell(), 440, 200, 0.95, 12),
            _wrap(p_sparkle("#10B981"), 145, 115, 0.9),
        ]
    if "wireshark" in low or "handshake" in low or "port 443" in low or "dns" in low:
        return "cyber_sky", [
            _wrap(p_shadow(140, 18), 320, 340),
            _wrap(p_packet_stream(), 300, 215, 1.1),
            _wrap(p_magnifier(), 435, 230, 0.95),
            _wrap(p_shield("#0EA5E9", "#38BDF8"), 155, 175, 0.72),
        ]
    if "vlan" in low or "lateral" in low or "nmap" in low or "ip a" in low or "ss -tulnp" in low:
        return "cyber_indigo", [
            _wrap(p_shadow(135, 18), 320, 344),
            _wrap(p_router_topology(), 310, 215, 1.15),
            _wrap(p_shield("#34D399", "#6EE7B7"), 470, 250, 0.78),
            _wrap(p_sparkle("#818CF8"), 145, 112, 0.9),
        ]
    if "mfa" in low or "oauth" in low or "gh auth" in low:
        return "cyber_mint", [
            _wrap(p_shadow(125, 18), 320, 342),
            _wrap(p_mfa_phone(), 260, 215, 1.1),
            _wrap(p_key("#FBBF24"), 415, 225, 1.05, -18),
            _wrap(p_sparkle("#22C55E"), 165, 115, 0.95),
        ]
    if "sql" in low or "chromadb" in low or "backup" in low or "argon2" in low:
        return "cyber_sky", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_database("#3B82F6"), 270, 218, 1.15),
            _wrap(p_shield("#22C55E", "#4ADE80"), 412, 225, 0.95),
            _wrap(p_sparkle("#F59E0B"), 160, 116, 0.9),
        ]
    if "vault" in low or "ed25519" in low or "rotate" in low or "chmod 600" in low or "api keys" in low:
        return "cyber_amber", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_key_vault(), 268, 215, 1.1),
            _wrap(p_key("#F59E0B"), 430, 232, 1.05, -24),
            _wrap(p_sparkle("#6366F1"), 155, 118, 0.9),
        ]
    if "gpu" in low or "vram" in low or "cuda" in low or "flash attention" in low or "quantization" in low:
        return "cyber_violet", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_gpu_chip(), 315, 212, 1.18),
            _wrap(p_sparkle("#F59E0B"), 160, 120, 1.0),
            _wrap(p_sparkle("#34D399"), 480, 126, 0.85),
        ]
    if "docker" in low or "container" in low or ".venv" in low or "uv sync" in low or "apt update" in low:
        return "cyber_sky", [
            _wrap(p_shadow(135, 18), 320, 342),
            _wrap(p_container_box("#0EA5E9"), 290, 225, 1.1),
            _wrap(p_padlock("#22C55E"), 452, 235, 0.82),
            _wrap(p_sparkle("#38BDF8"), 150, 118, 0.9),
        ]
    if "git" in low or "branch" in low or "commit" in low or "push protection" in low:
        return "cyber_violet", [
            _wrap(p_shadow(125, 18), 320, 342),
            _wrap(p_git_branch(), 265, 215, 1.18),
            _wrap(p_shield("#6366F1", "#818CF8"), 425, 220, 0.92),
            _wrap(p_sparkle("#A78BFA"), 155, 114, 0.9),
        ]
    if "host-only" in low or "sandbox" in low or "snapshot" in low or "bridged" in low or "nat" in low or "containment" in low:
        return "cyber_sky", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_sandbox_bubble(), 295, 210, 1.15),
            _wrap(p_warning() if "bridged" in low else p_padlock("#34D399"), 455, 235, 0.85),
            _wrap(p_sparkle("#0EA5E9"), 148, 116, 0.9),
        ]
    if "prompt injection" in low or "llm" in low or "rag" in low or "embeddings" in low or "agent" in low:
        return "cyber_indigo", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_ai_brain(), 270, 212, 1.18),
            _wrap(p_shield("#22C55E", "#4ADE80") if "poison" not in low else p_warning(), 428, 222, 0.92),
            _wrap(p_sparkle("#818CF8"), 152, 116, 0.95),
        ]
    if "triad" in low or "defense in depth" in low or "zero trust" in low or "govern" in low:
        return "cyber_indigo", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_triad(), 320, 222, 1.12),
            _wrap(p_checkmark("#22C55E"), 465, 165, 0.8),
            _wrap(p_sparkle("#F59E0B"), 165, 125, 0.95),
        ]
    if "timeline" in low or "lessons learned" in low or "mitre" in low or "tactics" in low or "star" in low or "retest" in low:
        return "cyber_mint", [
            _wrap(p_shadow(145, 18), 320, 340),
            _wrap(p_timeline(), 320, 220, 1.15),
            _wrap(p_checkmark("#22C55E"), 470, 145, 0.78),
            _wrap(p_sparkle("#6366F1"), 155, 130, 0.9),
        ]
    if "/etc" in low or "/var/log" in low or "/tmp" in low or "/home" in low or "mkdir" in low or "find" in low:
        return "cyber_amber", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_folder("#FBBF24"), 275, 222, 1.15),
            _wrap(p_warning() if "/tmp" in low else p_magnifier(), 428, 225, 0.92),
            _wrap(p_sparkle("#F59E0B"), 152, 118, 0.9),
        ]
    if "chmod 777" in low or "suid" in low or "persistence" in low or "typosquatting" in low:
        return "cyber_rose", [
            _wrap(p_shadow(130, 18), 320, 342),
            _wrap(p_terminal("#F87171"), 278, 215, 1.05),
            _wrap(p_warning(), 448, 228, 0.95),
            _wrap(p_sparkle("#EF4444"), 148, 116, 0.9),
        ]
    if "readme" in low or "document" in low or "report" in low or "wstg" in low or "authorization" in low or "chunking" in low or "pyproject" in low or "modelfile" in low:
        return "cyber_indigo", [
            _wrap(p_shadow(125, 18), 320, 342),
            _wrap(p_document(), 278, 215, 1.15),
            _wrap(p_checkmark("#22C55E"), 428, 232, 0.95),
            _wrap(p_sparkle("#6366F1"), 160, 118, 0.9),
        ]

    # Default: Linux terminal + shield/padlock
    return "cyber_mint", [
        _wrap(p_shadow(135, 18), 320, 342),
        _wrap(p_terminal("#34D399"), 285, 215, 1.08),
        _wrap(p_padlock("#6366F1"), 452, 235, 0.85),
        _wrap(p_sparkle("#34D399"), 150, 118, 0.95),
    ]


def build_svg(palette_name: str, layers: list[str]) -> str:
    bg1, bg2, blob = PALETTES[palette_name]
    inner = "\n  ".join(layers)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 420" width="640" height="420" role="img" aria-label="Ilustração de Cibersegurança">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
  </defs>
  <rect width="640" height="420" rx="28" fill="url(#bg)"/>
  <circle cx="110" cy="86" r="68" fill="{blob}" opacity="0.55"/>
  <circle cx="540" cy="340" r="88" fill="{blob}" opacity="0.5"/>
  <ellipse cx="320" cy="356" rx="240" ry="34" fill="{blob}" opacity="0.45"/>
  {inner}
</svg>
'''


def main() -> None:
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    generated = 0
    for path in sorted(LESSONS_DIR.glob("mod*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for _sid, stage in data.get("stages", {}).items():
            for it in stage.get("items", []):
                item_id = it["id"]
                palette, layers = _pick_composition(item_id, it.get("text", ""), it.get("key", ""))
                svg = build_svg(palette, layers)
                (SCENES_DIR / f"{item_id}.svg").write_text(svg, encoding="utf-8")
                generated += 1
    print(f"[OK] {generated} ilustracoes SVG geradas em {SCENES_DIR}")


if __name__ == "__main__":
    main()
