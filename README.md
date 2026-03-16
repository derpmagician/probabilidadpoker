# 🃏 Poker Odds Calculator

Herramienta profesional para calcular probabilidades de victoria en **Texas Hold'em** utilizando algoritmos de simulación y enumeración exacta.

---

## ✨ Características

- 🚀 **Monte Carlo**: Simulación estocástica ultrarápida para escenarios complejos.
- 🎯 **Cálculo Exacto**: Enumeración completa de todas las combinaciones posibles para resultados precisos.
- 📊 **Modo Comparativo**: Ejecuta ambos métodos simultáneamente para validar la convergencia.
- 📄 **Salida JSON**: Ideal para integración con otros scripts o herramientas de análisis.
- 🃏 **Análisis de Mano**: Identifica automáticamente la mejor combinación de 5 cartas para el "Hero".

---

## 📋 Requisitos

- **Python 3.10+**
- Sin dependencias externas (usa exclusivamente la librería estándar).

---

## 🚀 Instalación y Uso

No requiere instalación. Simplemente clona el repositorio y ejecuta el script principal:

```bash
python poker_odds.py --hero [CARTAS] --board [BOARD] --players [N] [opciones]
```

### 🛠️ Parámetros de la CLI

| Parámetro | Tipo | Descripción | Ejemplo |
|:---|:---:|:---|:---|
| `--hero` | `str` | Tus 2 cartas iniciales (hole cards). | `AsKs` |
| `--board` | `str` | Cartas comunitarias (Flop, Turn, River). | `2d5h9c` |
| `--players` | `int` | Número de oponentes (sin contarte a ti). | `2` |
| `--mode` | `str` | Algoritmo: `montecarlo`, `exact` o `both`. | `both` |
| `--trials` | `int` | Número de iteraciones para Monte Carlo. | `10000` |
| `--max-states` | `int` | Límite de estados para el modo exacto. | `10000000` |
| `--json` | `flag` | Devuelve la salida en formato JSON estructurado. | `--json` |

> **Nota sobre el formato de cartas**: Se usa la nomenclatura estándar `[Rango][Palo]`. 
> - **Rangos**: `2-9`, `T` (10), `J`, `Q`, `K`, `A`.
> - **Palos**: `s` (Espadas), `h` (Corazones), `d` (Diamantes), `c` (Tréboles).
> - *Ejemplos*: `As` (As de Espadas), `Td` (10 de Diamantes).

---

## 📚 Ejemplos de Uso

### 1. Simulación Rápida (Pre-flop)
```bash
python poker_odds.py --hero AhAd --players 3
```

### 2. Análisis Preciso (Post-flop)
```bash
python poker_odds.py --hero QsJs --board Ts9s2h --players 1 --mode exact
```

### 3. Integración con otros Sistemas (JSON)
```bash
python poker_odds.py --hero AsKs --board 2d5h --players 1 --trials 10000 --json
```

### 4. Ranking de Manos
```bash
python poker_odds.py --hand-rankings
```

---

## 🧠 Algoritmos

### Monte Carlo (Simulación)
- **Velocidad**: Muy rápido.
- **Precisión**: Aproximada (error ~±1-2% con 5000+ iteraciones).
- **Uso ideal**: Muchos oponentes o cartas desconocidas.

### Exacto (Enumeración)
- **Velocidad**: Depende del número de combinaciones restantes.
- **Precisión**: 100% exacta.
- **Límite**: Controlado por `--max-states` para evitar bloqueos por exceso de cómputo.

---

## ⚠️ Notas Importantes

- **Oponentes**: El parámetro `--players` define cuántos rivales tienes. Tú ("Hero") eres el jugador adicional.
- **Empates**: Se cuentan por separado en los resultados. Ganar requiere una mano estrictamente mejor que todos los rivales.
- **Formatos**: Acepta `AsKs`, `As Ks` o `As, Ks`.

---

## 📊 Jerarquía de Manos (Rating)

1. **Royal Flush** (10)
2. **Straight Flush** (9)
3. **Four of a Kind** (8)
4. **Full House** (7)
5. **Flush** (6)
6. **Straight** (5)
7. **Three of a Kind** (4)
8. **Two Pair** (3)
9. **One Pair** (2)
10. **High Card** (1)

---

## 🛠️ Estructura del Proyecto

- `poker_odds.py`: Punto de entrada (CLI).
- `poker_eval.py`: Lógica de evaluación y probabilidades.
- `poker_hand_ranks.json`: Base de conocimiento de rankings.

---

## 📝 Licencia

Este proyecto es de código abierto. ¡Siéntete libre de contribuir!
