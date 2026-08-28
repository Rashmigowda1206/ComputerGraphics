import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(10, 14))

ax.set_xlim(0, 10)
ax.set_ylim(0, 15)
ax.axis("off")

def box(x, y, w, h, text):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.03",
        fill=False
    ))
    ax.text(x + w/2, y + h/2, text,
            ha="center", va="center", fontsize=10)

def arrow(x1, y1, x2, y2):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->")
    )

# Boxes
box(3.5, 14, 3, 0.7, "START")

box(3, 12.4, 4, 0.9, "Create 2D Object\n(Square)")

box(3, 10.8, 4, 0.9, "Initialize Matrix\nTransformations")

box(3, 9.2, 4, 0.9, "Display Coordinate\nGraph")

box(3, 7.6, 4, 0.9, "User Changes Slider\nValues")

box(2.5, 5.6, 5, 1.2,
    "Apply Transformation Matrices\n"
    "Translation | Rotation\n"
    "Scaling | Shearing")

box(3, 4, 4, 0.9, "Calculate New\nCoordinates")

box(3, 2.4, 4, 0.9, "Update Graphical\nOutput")

box(3, 0.8, 4, 0.9, "Continue Interaction?")

# Arrows
arrow(5, 14, 5, 13.3)
arrow(5, 12.4, 5, 11.7)
arrow(5, 10.8, 5, 10.1)
arrow(5, 9.2, 5, 8.5)
arrow(5, 7.6, 5, 6.8)
arrow(5, 5.6, 5, 4.9)
arrow(5, 4, 5, 3.3)
arrow(5, 2.4, 5, 1.7)

# YES loop
ax.annotate(
    "YES",
    xy=(3, 1.25),
    xytext=(1.2, 1.25),
    ha="center",
    arrowprops=dict(arrowstyle="->")
)

ax.plot([1.2, 1.2, 3], [1.25, 7.9, 7.9])

# NO → END
box(8, 0.8, 1.5, 0.9, "END")

ax.annotate(
    "NO",
    xy=(8, 1.25),
    xytext=(7.2, 1.25),
    ha="center",
    arrowprops=dict(arrowstyle="->")
)

plt.title(
    "Flowchart: Interactive 2D Coordinate Transformation",
    fontsize=14,
    fontweight="bold"
)

plt.show()