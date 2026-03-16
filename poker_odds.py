"""CLI para simular probabilidades de poker usando poker_eval."""

from __future__ import annotations

import argparse
import json
from typing import List, Optional

from poker_eval import (
    HAND_RANK_NAMES,
    best_5_cards_from,
    best_5_from,
    load_hand_rankings,
    parse_cards,
    win_probability,
    win_probability_exact,
)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Simula probabilidades de poker y muestra ranking de manos.")
    parser.add_argument(
        "--hero",
        type=str,
        required=False,
        help="Las dos cartas del jugador (hole cards) en formato como 'AsKd' o 'Ah Kh'",
    )
    parser.add_argument(
        "--board",
        type=str,
        default="",
        help="Cartas del board (0 a 5 cartas) como '2d5h9c' o '2d 5h 9c'.",
    )
    parser.add_argument(
        "--players",
        type=int,
        default=1,
        help="Número de jugadores oponentes a simular (no incluye al hero).",
    )
    parser.add_argument(
        "--trials",
        type=int,
        default=5000,
        help="Número de simulaciones Monte Carlo a ejecutar.",
    )
    parser.add_argument(
        "--mode",
        choices=["montecarlo", "exact", "both"],
        default="montecarlo",
        help="Modo de cálculo: montecarlo=simulación, exact=enumeración, both=ambos.",
    )
    parser.add_argument(
        "--max-states",
        type=int,
        default=10_000_000,
        help="Máximo número de combinaciones para el modo exacto antes de abortar.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Imprimir resultados de probabilidad en formato JSON.",
    )
    parser.add_argument(
        "--hand-rankings",
        action="store_true",
        help="Mostrar ranking de manos desde el JSON y salir.",
    )

    args = parser.parse_args(argv)

    if args.hand_rankings:
        ranks = load_hand_rankings()
        print(json.dumps(ranks, indent=2, ensure_ascii=False))
        return 0

    if not args.hero:
        parser.error("--hero es obligatorio a menos que se use --hand-rankings")

    hero_cards = parse_cards(args.hero)
    board_cards = parse_cards(args.board)

    # Evaluar mejor mano del héroe (siempre se muestra)
    best_rank = best_5_from(hero_cards + board_cards)
    best_hand_cards = best_5_cards_from(hero_cards + board_cards)
    best_cat, _ = best_rank
    best_name = HAND_RANK_NAMES.get(best_cat, str(best_cat))

    result: dict = {
        "hero": hero_cards,
        "board": board_cards,
        "opponents": args.players,
        "trials": args.trials,
        "best_hand": {
            "name": best_name,
            "rank": best_cat,
            "cards": best_hand_cards,
        },
    }

    # Monte Carlo
    montecarlo_result = None
    if args.mode in ("montecarlo", "both"):
        win, tie, lose = win_probability(
            hero_hole=hero_cards,
            board=board_cards,
            num_opponents=args.players,
            trials=args.trials,
        )
        montecarlo_result = {"win_pct": win * 100, "tie_pct": tie * 100, "lose_pct": lose * 100}

    # Exacto (enumeración)
    exact_result = None
    if args.mode in ("exact", "both"):
        try:
            win, tie, lose = win_probability_exact(
                hero_hole=hero_cards,
                board=board_cards,
                num_opponents=args.players,
                max_states=args.max_states,
            )
            exact_result = {"win_pct": win * 100, "tie_pct": tie * 100, "lose_pct": lose * 100}
        except ValueError as e:
            exact_result = {"error": str(e)}

    if args.json:
        if montecarlo_result is not None:
            result["montecarlo"] = montecarlo_result
        if exact_result is not None:
            result["exact"] = exact_result
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    print(f"Hero: {hero_cards} - Board: {board_cards} - Oponentes: {args.players}")
    print(f"Simulaciones: {args.trials}")
    print(f"Modo: {args.mode}")
    print("---")
    print(f"Mejor mano (5 cartas): {best_name}")

    if montecarlo_result is not None:
        print("\n[Monte Carlo]")
        print(f"Prob. victoria: {montecarlo_result['win_pct']:.2f}%")
        print(f"Prob. empate: {montecarlo_result['tie_pct']:.2f}%")
        print(f"Prob. derrota: {montecarlo_result['lose_pct']:.2f}%")

    if exact_result is not None:
        print("\n[Exacto]")
        if "error" in exact_result:
            print(f"Error: {exact_result['error']}")
        else:
            print(f"Prob. victoria: {exact_result['win_pct']:.2f}%")
            print(f"Prob. empate: {exact_result['tie_pct']:.2f}%")
            print(f"Prob. derrota: {exact_result['lose_pct']:.2f}%")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
