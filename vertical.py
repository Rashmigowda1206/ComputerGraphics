import matplotlib.pyplot as plt

ki = [-200, -100, 0, 100, 200]
r = 50

fig, ax = plt.subplots()

for k in ki:
    circle = plt.Circle((0, k), r, fill=False, label=f"k={k}")
    ax.add_patch(circle)

ax.axhline(0, color='black')
ax.axvline(0, color='black')

ax.set_xlim(-70, 70)
ax.set_ylim(-260, 260)

ax.set_aspect('equal')
ax.grid()
ax.legend()
ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_title("Circles Along Vertical Line")

plt.show()