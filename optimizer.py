from itertools import combinations
import math


def optimize(
    objective_coefficients,
    constraint_coefficients,
    constraint_operators,
    constraint_rhs,
    total_quantity
):
    """
    Solve a 2-variable Linear Programming problem
    using the Corner Point Method.

    Decision variables:
        X2, X3

    X1 is calculated using:
        X1 = total_quantity - X2 - X3
    """

    EPSILON = 1e-7

    # ---------------------------------
    # 1. Validate Inputs
    # ---------------------------------

    if len(objective_coefficients) != 3:
        raise ValueError("Exactly 3 objective coefficients are required.")

    if not (
        len(constraint_coefficients)
        == len(constraint_operators)
        == len(constraint_rhs)
    ):
        raise ValueError("Constraint inputs must have equal lengths.")

    if total_quantity <= 0:
        raise ValueError("Total quantity must be positive.")

    for row in constraint_coefficients:
        if len(row) != 2:
            raise ValueError(
                "Each constraint must have 2 coefficients: X2 and X3."
            )

    if any(op not in ("<=", ">=", "=")
           for op in constraint_operators):
        raise ValueError("Invalid constraint operator.")

    # ---------------------------------
    # 2. Build Reduced Objective Function
    # ---------------------------------

    c1, c2, c3 = objective_coefficients

    constant = c1 * total_quantity
    reduced_c2 = c2 - c1
    reduced_c3 = c3 - c1

    # ---------------------------------
    # 3. Prepare Constraint Boundaries
    # ---------------------------------

    boundaries = []

    for coefficients, operator, rhs in zip(
        constraint_coefficients,
        constraint_operators,
        constraint_rhs
    ):

        a, b = coefficients

        boundaries.append({
            "a": a,
            "b": b,
            "rhs": rhs,
            "operator": operator
        })

    # ---------------------------------
    # 4. Add Non-negativity Constraints
    # ---------------------------------

    # X2 >= 0

    boundaries.append({
        "a": -1,
        "b": 0,
        "rhs": 0,
        "operator": "<="
    })

    # X3 >= 0

    boundaries.append({
        "a": 0,
        "b": -1,
        "rhs": 0,
        "operator": "<="
    })

    # X1 >= 0
    # Since X1 = total_quantity - X2 - X3
    # Therefore: X2 + X3 <= total_quantity

    boundaries.append({
        "a": 1,
        "b": 1,
        "rhs": total_quantity,
        "operator": "<="
    })

    # ---------------------------------
    # 5. Convert Constraints to <= Form
    # ---------------------------------

    inequalities = []

    for line in boundaries:

        a = line["a"]
        b = line["b"]
        rhs = line["rhs"]
        operator = line["operator"]

        if operator == "<=":
            inequalities.append((a, b, rhs))

        elif operator == ">=":
            inequalities.append((-a, -b, -rhs))

        else:
            inequalities.append((a, b, rhs))
            inequalities.append((-a, -b, -rhs))

    # ---------------------------------
    # 6. Check Feasibility
    # ---------------------------------

    def is_feasible(x, y):

        for a, b, rhs in inequalities:

            if a * x + b * y > rhs + EPSILON:
                return False

        return True

    # ---------------------------------
    # 7. Find Intersections
    # ---------------------------------

    def intersection(line1, line2):

        a1, b1, r1 = line1
        a2, b2, r2 = line2

        determinant = a1 * b2 - a2 * b1

        if abs(determinant) < EPSILON:
            return None

        x = (r1 * b2 - r2 * b1) / determinant
        y = (a1 * r2 - a2 * r1) / determinant

        return x, y

    corner_points = []

    for line1, line2 in combinations(inequalities, 2):

        point = intersection(line1, line2)

        if point is None:
            continue

        x, y = point

        if is_feasible(x, y):

            duplicate = any(
                abs(x - px) < EPSILON
                and abs(y - py) < EPSILON
                for px, py in corner_points
            )

            if not duplicate:
                corner_points.append((x, y))

    # ---------------------------------
    # 8. Check Infeasible Problem
    # ---------------------------------

    if not corner_points:

        return {
            "status": "Infeasible",
            "message": "No feasible region exists.",
            "corner_points": [],
            "optimal_solution": None,
            "graph_data": None
        }

    # ---------------------------------
    # 9. Check Unbounded Minimization
    # ---------------------------------

    directions = [
        (-reduced_c2, -reduced_c3)
    ]

    for a, b, rhs in inequalities:

        directions.append((b, -a))
        directions.append((-b, a))

    for dx, dy in directions:

        magnitude = (dx ** 2 + dy ** 2) ** 0.5

        if magnitude < EPSILON:
            continue

        dx /= magnitude
        dy /= magnitude

        recession_feasible = all(
            a * dx + b * dy <= EPSILON
            for a, b, rhs in inequalities
        )

        improving = (
            reduced_c2 * dx + reduced_c3 * dy < -EPSILON
        )

        if recession_feasible and improving:

            return {
                "status": "Unbounded",
                "message": "The objective function has no finite minimum.",
                "corner_points": corner_points,
                "optimal_solution": None,
                "graph_data": None
            }

    # ---------------------------------
    # 10. Evaluate All Corner Points
    # ---------------------------------

    evaluated_points = []

    for x2, x3 in corner_points:

        x1 = total_quantity - x2 - x3

        z = (
            c1 * x1
            + c2 * x2
            + c3 * x3
        )

        evaluated_points.append({
            "x1": x1,
            "x2": x2,
            "x3": x3,
            "z": z
        })

    # ---------------------------------
    # 11. Find Minimum Cost
    # ---------------------------------

    optimal_solution = min(
        evaluated_points,
        key=lambda point: point["z"]
    )

    # ---------------------------------
    # 12. Prepare Graph Data
    # ---------------------------------

    sorted_points = sorted(
        corner_points,
        key=lambda p: math.atan2(
            p[1] - sum(v[1] for v in corner_points)
            / len(corner_points),
            p[0] - sum(v[0] for v in corner_points)
            / len(corner_points)
        )
    )

    graph_data = {
        "constraint_lines": boundaries,
        "feasible_region": sorted_points,
        "corner_points": corner_points,
        "optimal_point": (
            optimal_solution["x2"],
            optimal_solution["x3"]
        )
    }

    # ---------------------------------
    # 13. Return Results
    # ---------------------------------

    return {
        "status": "Optimal",
        "objective_function": {
            "constant": constant,
            "x2_coefficient": reduced_c2,
            "x3_coefficient": reduced_c3
        },
        "corner_points": evaluated_points,
        "optimal_solution": optimal_solution,
        "minimum_cost": optimal_solution["z"],
        "graph_data": graph_data
    }