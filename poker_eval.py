"""Evaluación de manos de poker y cálculo de probabilidades.

Este módulo expone funciones para:
- parsear cartas (As, Kd, etc.)
- evaluar manos de 5 cartas (rankings, desempates)
- elegir la mejor mano de 5 cartas dentro de 7 (Texas Hold'em)
- simular probabilidades de ganar/empatar/perder contra N oponentes
- cargar ranking de manos desde poker_hand_ranks.json

Este módulo se puede usar directamente o como base para una interfaz de línea de comandos.
"""

from __future__ import annotations

import itertools
import json
import os
import random
from collections import Counter
from typing import Iterable, List, Optional, Sequence, Tuple

RANK_ORDER = "23456789TJQKA"
SUITS = "cdhs"  # c=clubs, d=diamonds, h=hearts, s=spades

Card = str  # Ej: "As" = As de picas

HAND_RANK_NAMES = {
    10: "Royal Flush",
    9: "Straight Flush",
    8: "Four of a Kind",
    7: "Full House",
    6: "Flush",
    5: "Straight",
    4: "Three of a Kind",
    3: "Two Pair",
    2: "One Pair",
    1: "High Card",
}


def parse_card(card: str) -> Card:
    card = card.strip()
    if len(card) != 2:
        raise ValueError(f"Carta inválida: {card}. Debe tener 2 caracteres, ej: As, Td, 7h")

    rank = card[0].upper()
    suit = card[1].lower()

    if rank not in RANK_ORDER or suit not in SUITS:
        raise ValueError(f"Carta inválida: {card}. Rangos: {RANK_ORDER}, palos: {SUITS}")
    return rank + suit


def parse_cards(cards: str | Iterable[str]) -> List[Card]:
    """Parsea una representación de varias cartas.

    Acepta:
    - Cadena continua ("AsKs") -> se interpreta como pares de caracteres.
    - Cadena con separadores ("As Ks" o "As, Ks").
    - Iterable de cadenas (['As', 'Ks']).
    """

    if isinstance(cards, str):
        normalized = cards.strip()
        if not normalized:
            return []
        # Permite separar por espacios o comas
        if " " in normalized or "," in normalized:
            parts = [p for p in normalized.replace(",", " ").split() if p]
        else:
            # Dividir en bloques de 2 caracteres (AsKs -> [As, Ks])
            parts = [normalized[i : i + 2] for i in range(0, len(normalized), 2)]
        return [parse_card(c) for c in parts]

    return [parse_card(c) for c in cards if c and c.strip()]


def card_rank_value(card: Card) -> int:
    return RANK_ORDER.index(card[0]) + 2


def card_suit(card: Card) -> str:
    return card[1]


def hand_rank_5(cards: Sequence[Card]) -> Tuple[int, Tuple[int, ...]]:
    """Evalúa una mano de 5 cartas y devuelve (categoria, desempate).

    La categoria es un entero donde mayor es mejor (1=HighCard, 10=RoyalFlush).
    El desempate es una tupla de valores de carta para comparar manos de la misma categoria.
    """

    if len(cards) != 5:
        raise ValueError("hand_rank_5 requiere exactamente 5 cartas")

    ranks = sorted((card_rank_value(c) for c in cards), reverse=True)
    suits = [card_suit(c) for c in cards]
    counts = Counter(ranks)
    counts_by_rank = sorted(counts.items(), key=lambda x: (-x[1], -x[0]))
    # categorize
    is_flush = len(set(suits)) == 1

    # Straight detection (incluye A-2-3-4-5)
    unique_ranks = sorted(set(ranks), reverse=True)
    is_wheel = unique_ranks == [14, 5, 4, 3, 2]
    is_straight = False
    top_of_straight = None

    if len(unique_ranks) == 5:
        if max(unique_ranks) - min(unique_ranks) == 4:
            is_straight = True
            top_of_straight = max(unique_ranks)
        elif is_wheel:
            is_straight = True
            top_of_straight = 5

    if is_straight and is_flush:
        if top_of_straight == 14:
            return 10, (14,)  # Royal Flush
        return 9, (top_of_straight,)

    # Four of a kind
    if counts_by_rank[0][1] == 4:
        quad_rank = counts_by_rank[0][0]
        kicker = next(r for r in ranks if r != quad_rank)
        return 8, (quad_rank, kicker)

    # Full house
    if counts_by_rank[0][1] == 3 and counts_by_rank[1][1] == 2:
        trip = counts_by_rank[0][0]
        pair = counts_by_rank[1][0]
        return 7, (trip, pair)

    if is_flush:
        return 6, tuple(ranks)

    if is_straight:
        return 5, (top_of_straight,)

    # Three of a kind
    if counts_by_rank[0][1] == 3:
        trip = counts_by_rank[0][0]
        kickers = tuple(r for r in ranks if r != trip)
        return 4, (trip,) + kickers

    # Two pair
    if counts_by_rank[0][1] == 2 and counts_by_rank[1][1] == 2:
        high_pair = counts_by_rank[0][0]
        low_pair = counts_by_rank[1][0]
        kicker = next(r for r in ranks if r not in (high_pair, low_pair))
        return 3, (high_pair, low_pair, kicker)

    # One pair
    if counts_by_rank[0][1] == 2:
        pair_rank = counts_by_rank[0][0]
        kickers = tuple(r for r in ranks if r != pair_rank)
        return 2, (pair_rank,) + kickers

    # High card
    return 1, tuple(ranks)


def best_5_from(cards: Sequence[Card]) -> Tuple[int, Tuple[int, ...]]:
    """Obtiene la mejor mano de 5 cartas (ranking + desempate) de un conjunto mayor (ej. 7 cartas)."""
    if len(cards) < 5:
        raise ValueError("Se requieren al menos 5 cartas para evaluar la mejor mano")

    best_rank: Optional[Tuple[int, Tuple[int, ...]]] = None
    for combo in itertools.combinations(cards, 5):
        rank = hand_rank_5(combo)
        if best_rank is None or rank > best_rank:
            best_rank = rank
    assert best_rank is not None
    return best_rank


def best_5_cards_from(cards: Sequence[Card]) -> List[Card]:
    """Devuelve la combinación de 5 cartas que produce la mejor mano posible."""
    if len(cards) < 5:
        raise ValueError("Se requieren al menos 5 cartas para evaluar la mejor mano")

    best_rank: Optional[Tuple[int, Tuple[int, ...]]] = None
    best_combo: Optional[List[Card]] = None
    for combo in itertools.combinations(cards, 5):
        rank = hand_rank_5(combo)
        if best_rank is None or rank > best_rank:
            best_rank = rank
            best_combo = list(combo)

    assert best_combo is not None
    return best_combo


def compare_hands(hand_a: Sequence[Card], hand_b: Sequence[Card]) -> int:
    """Compara dos manos completas de 5+ cartas (elige mejor 5) y retorna: 1 si A gana, -1 si B gana, 0 si empate."""
    rank_a = best_5_from(hand_a)
    rank_b = best_5_from(hand_b)
    if rank_a > rank_b:
        return 1
    if rank_a < rank_b:
        return -1
    return 0


def build_deck(exclude: Optional[Iterable[Card]] = None) -> List[Card]:
    exclude_set = set(exclude) if exclude else set()
    return [r + s for r in RANK_ORDER for s in SUITS if (r + s) not in exclude_set]


def win_probability(
    hero_hole: Sequence[Card],
    board: Sequence[Card],
    num_opponents: int = 1,
    trials: int = 20_000,
    seed: Optional[int] = None,
) -> Tuple[float, float, float]:
    """Simula un número de manos para estimar win/tie/lose rates.

    Retorna (win_pct, tie_pct, lose_pct).
    """

    hero_hole = list(hero_hole)
    board = list(board)

    if len(hero_hole) != 2:
        raise ValueError("Hero debe tener exactamente 2 cartas (hole cards)")
    if len(board) > 5:
        raise ValueError("El board no puede tener más de 5 cartas")
    if len(set(hero_hole + board)) != len(hero_hole) + len(board):
        raise ValueError("Hay cartas duplicadas entre la mano del jugador y el board")

    deck = build_deck(exclude=hero_hole + board)

    random.seed(seed)
    wins = ties = losses = 0

    for _ in range(trials):
        deck_copy = deck.copy()
        random.shuffle(deck_copy)

        # Completamos el board a 5 cartas
        missing = 5 - len(board)
        board_complete = board + deck_copy[:missing]
        pos = missing

        hero_best = best_5_from(hero_hole + board_complete)

        outcome = 1

        for _ in range(num_opponents):
            opp_hole = deck_copy[pos : pos + 2]
            pos += 2
            opp_best = best_5_from(opp_hole + board_complete)
            if opp_best > hero_best:
                outcome = -1
                break
            if opp_best == hero_best:
                outcome = 0
        if outcome == 1:
            wins += 1
        elif outcome == 0:
            ties += 1
        else:
            losses += 1

    total = wins + ties + losses
    return wins / total, ties / total, losses / total


def win_probability_exact(
    hero_hole: Sequence[Card],
    board: Sequence[Card],
    num_opponents: int = 1,
    max_states: int = 10_000_000,
) -> Tuple[float, float, float]:
    """Calcula probabilidades exactas enumerando todas las manos posibles.

    Este método es exacto pero puede ser muy lento si hay muchos estados.
    """

    hero_hole = list(hero_hole)
    board = list(board)

    if len(hero_hole) != 2:
        raise ValueError("Hero debe tener exactamente 2 cartas (hole cards)")
    if len(board) > 5:
        raise ValueError("El board no puede tener más de 5 cartas")
    if len(set(hero_hole + board)) != len(hero_hole) + len(board):
        raise ValueError("Hay cartas duplicadas entre la mano del jugador y el board")

    deck = build_deck(exclude=hero_hole + board)
    missing = 5 - len(board)

    # Estimar tamaño de espacio de estados (sin contar permutaciones de los oponentes)
    def _estimate_states(n: int, missing: int, opponents: int) -> int:
        # n = cartas en mazo
        # missing = cartas a completar en board
        # opponents = cantidad de oponentes (2 cartas cada uno)
        from math import comb

        states = comb(n, missing)
        remaining = n - missing
        for _ in range(opponents):
            states *= comb(remaining, 2)
            remaining -= 2
        return states

    total_states = _estimate_states(len(deck), missing, num_opponents)
    if total_states > max_states:
        raise ValueError(
            f"Espacio de estados demasiado grande para enumerar ({total_states:,} > {max_states:,}). "
            "Reduce el número de oponentes, aumenta el board o usa Monte Carlo."
        )

    wins = ties = losses = 0

    def _deal_opponents(remaining_cards: Tuple[Card, ...], opponents: int):
        if opponents == 0:
            yield []
            return
        for hole in itertools.combinations(remaining_cards, 2):
            next_remaining = tuple(c for c in remaining_cards if c not in hole)
            for rest in _deal_opponents(next_remaining, opponents - 1):
                yield [hole] + rest

    for board_cards in itertools.combinations(deck, missing):
        board_complete = board + list(board_cards)
        used = set(board_cards)
        hero_best = best_5_from(hero_hole + board_complete)

        remaining_cards = tuple(c for c in deck if c not in used)

        for opponents_holes in _deal_opponents(remaining_cards, num_opponents):
            outcome = 1
            for hole in opponents_holes:
                opp_best = best_5_from(list(hole) + board_complete)
                if opp_best > hero_best:
                    outcome = -1
                    break
                if opp_best == hero_best:
                    outcome = 0
            if outcome == 1:
                wins += 1
            elif outcome == 0:
                ties += 1
            else:
                losses += 1

    total = wins + ties + losses
    return wins / total, ties / total, losses / total


def load_hand_rankings() -> List[dict]:
    """Carga el JSON con la jerarquía de manos (poder valiosas)."""
    here = os.path.dirname(__file__)
    path = os.path.join(here, "poker_hand_ranks.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
