import matplotlib.pyplot as plt

# ------------------------------------------------
# Find intersection of polygon edge with boundary
# ------------------------------------------------
def intersection(P, Q, edge, value):
    x1, y1 = P
    x2, y2 = Q

    if edge == "left" or edge == "right":
        x = value
        t = (x - x1) / (x2 - x1)
        y = y1 + t * (y2 - y1)

    else:
        y = value
        t = (y - y1) / (y2 - y1)
        x = x1 + t * (x2 - x1)

    return (x, y)


# ------------------------------------------------
# Sutherland-Hodgman clipping
# ------------------------------------------------
def clip_polygon(polygon, edge, value):

    output = []

    for i in range(len(polygon)):

        P = polygon[i - 1]
        Q = polygon[i]

        # Check whether points are inside
        if edge == "left":
            P_inside = P[0] >= value
            Q_inside = Q[0] >= value

        elif edge == "right":
            P_inside = P[0] <= value
            Q_inside = Q[0] <= value

        elif edge == "bottom":
            P_inside = P[1] >= value
            Q_inside = Q[1] >= value

        elif edge == "top":
            P_inside = P[1] <= value
            Q_inside = Q[1] <= value

        # Case 1: Inside -> Inside
        if P_inside and Q_inside:
            output.append(Q)

        # Case 2: Inside -> Outside
        elif P_inside and not Q_inside:
            output.append(
                intersection(P, Q, edge, value)
            )

        # Case 3: Outside -> Inside
        elif not P_inside and Q_inside:
            output.append(
                intersection(P, Q, edge, value)
            )
            output.append(Q)

        # Case 4: Outside -> Outside
        else:
            pass

    return output


# ------------------------------------------------
# Apply clipping against all four boundaries
# ------------------------------------------------
def sutherland_hodgman(polygon, window):

    xmin, ymin, xmax, ymax = window

    polygon = clip_polygon(polygon, "left", xmin)
    polygon = clip_polygon(polygon, "right", xmax)
    polygon = clip_polygon(polygon, "bottom", ymin)
    polygon = clip_polygon(polygon, "top", ymax)

    return polygon


# ------------------------------------------------
# HEXAGON FROM YOUR FIRST DIAGRAM
# ------------------------------------------------

# A -> B -> C -> D -> E -> F
hexagon = [
    (3, 9),      # A - outside top
    (6, 7.5),    # B - inside
    (6, 4.5),    # C - inside
    (4, 3),      # D - inside
    (1, 4.5),    # E - outside left
    (1, 7)       # F - outside left
]

# Rectangular clipping window
window = (2, 1, 10, 7)

# Perform clipping
clipped = sutherland_hodgman(hexagon, window)


# ------------------------------------------------
# Draw polygon
# ------------------------------------------------
def draw_polygon(points, style, label):

    if len(points) == 0:
        return

    points = points + [points[0]]

    x = [p[0] for p in points]
    y = [p[1] for p in points]

    plt.plot(x, y, style, linewidth=2, label=label)


# Original hexagon
draw_polygon(
    hexagon,
    "k--",
    "Original Hexagon"
)

# Clipped hexagon
draw_polygon(
    clipped,
    "b-",
    "Clipped Polygon"
)


# ------------------------------------------------
# Draw clipping window
# ------------------------------------------------
xmin, ymin, xmax, ymax = window

plt.plot(
    [xmin, xmax, xmax, xmin, xmin],
    [ymin, ymin, ymax, ymax, ymin],
    "r-",
    linewidth=3,
    label="Clipping Window"
)


# ------------------------------------------------
# Label vertices of original hexagon
# ------------------------------------------------
labels = ["A", "B", "C", "D", "E", "F"]

for point, label in zip(hexagon, labels):
    plt.scatter(point[0], point[1])
    plt.text(
        point[0] + 0.15,
        point[1] + 0.15,
        label,
        fontsize=12
    )


# ------------------------------------------------
# Display
# ------------------------------------------------
plt.xlabel("X")
plt.ylabel("Y")
plt.title("Sutherland-Hodgman Polygon Clipping")

plt.grid(True)
plt.axis("equal")
plt.legend()

plt.show()


# ------------------------------------------------
# Print result
# ------------------------------------------------
print("Original Hexagon:")
print(hexagon)

print("\nClipped Polygon:")
for point in clipped:
    print(point)