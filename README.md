# 🐄 Feed-Cost-Optimizer

A Python desktop application that finds the cheapest cattle feed mix using **Linear Programming** and shows the **graphical solution**.

Operations Research project, October 6 University, 2026/2027.

## 📌 Problem

Prepare a batch of cattle-finishing feed from **Yellow Maize (X1)**, **Soybean Meal (X2)** and **Wheat Bran (X3)** at minimum cost, while meeting protein, energy and bran limits.

## 🧮 Mathematical Model

**Minimize:** `Z = 17.285X1 + 29.647X2 + 16.092X3`

| Constraint | Formula |
|---|---|
| Total batch | `X1 + X2 + X3 = 1000` |
| Protein min (12%) | `0.088X1 + 0.495X2 + 0.173X3 >= 120` |
| Protein max (14%) | `0.088X1 + 0.495X2 + 0.173X3 <= 140` |
| Energy | `13.5X1 + 13.2X2 + 11X3 >= 12000` |
| Wheat bran (25%) | `X3 <= 250` |
| Non-negativity | `X1, X2, X3 >= 0` |

## ✨ Features

- Edit ingredient prices and batch size
- Add or remove constraints
- Plot the feasible region and corner points
- Highlight the optimal solution
- Detect infeasible problems

## 🚀 Installation

```bash
git clone https://github.com/boeice/Feed-Cost-Optimizer.git
cd Feed-Cost-Optimizer
pip install -r requirements.txt
python main.py
```

## 🖱️ How to Use

1. Enter the price per kg (dry matter) of each ingredient.
2. Enter the total batch size.
3. Add the limits in terms of X2 and X3 (`X1 = total - X2 - X3`).
4. Click **Solve**.

### Example Inputs

Prices: `17.285`, `29.647`, `16.092` and batch: `1000`

| X2 | X3 | Sign | Value |
|---|---|---|---|
| 0.407 | 0.085 | >= | 32 |
| 0.407 | 0.085 | <= | 52 |
| 0.3 | 2.5 | <= | 1500 |
| 0 | 1 | <= | 250 |
| 1 | 1 | <= | 1000 |

## ✅ Optimal Result

| Ingredient | Quantity (kg DM) |
|---|---|
| Yellow Maize | 723.587 |
| Soybean Meal | 26.413 |
| Wheat Bran | 250.000 |
| **Minimum cost** | **17,313.265 EGP** |

## 📂 Project Structure

```
Feed-Cost-Optimizer/
├── assets/            # Images used by the interface
├── main.py            # Application entry point
├── gui.py             # User interface
├── optimizer.py       # Linear programming solver
├── graph.py           # Graphical solution
└── requirements.txt   # Dependencies
```

## 👥 Team

- Safwan Metwally
- Ebram Isaac
- Ebtesam AbdelFattah
- Alaa Fayez
- Amal Ahmed

**Supervised by:** Dr. Aya Adel
