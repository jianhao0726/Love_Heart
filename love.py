import math
import time
import tkinter
import turtle

# --- Configuration ---
PHRASE = "I love you "
HEART_SCALE = 16.0
Y_OFFSET = 38.0

STEP_X = 10          # Horizontal spacing between characters (pixels)
STEP_Y = 16          # Vertical spacing between rows (pixels)
FONT = ("Courier", 11, "bold")

# Pink contour palette (from outer edge inward)
PINK_EDGE = "#ff1493"    # Deep neon pink
PINK_MID = "#ff4da6"     # Vibrant hot pink
PINK_INNER = "#ff85c1"   # Soft rose pink
PINK_CORE = "#ffc2e0"    # Light pastel pink


def generate_heart_points(scale, y_offset=0.0, steps=180):
    """Generate (x, y) vertices along the classic parametric heart curve."""
    points = []
    for i in range(steps + 1):
        t = (2.0 * math.pi * i) / steps
        x = 16.0 * (math.sin(t) ** 3) * scale
        y = (
            13.0 * math.cos(t)
            - 5.0 * math.cos(2.0 * t)
            - 2.0 * math.cos(3.0 * t)
            - math.cos(4.0 * t)
        ) * scale + y_offset
        points.append((x, y))
    return points


def point_in_polygon(px, py, polygon):
    """Ray-casting algorithm to check if (px, py) lies inside the heart."""
    inside = False
    j = len(polygon) - 1
    for i in range(len(polygon)):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > py) != (yj > py)) and (
            px < (xj - xi) * (py - yi) / (yj - yi) + xi
        ):
            inside = not inside
        j = i
    return inside


def edge_distance(px, py, sampled_edge):
    """Approximate pixel distance from (px, py) to the heart's border."""
    return min(math.hypot(px - ex, py - ey) for ex, ey in sampled_edge)


def pick_pink_shade(dist):
    """Map distance from the border to a layered pink shade."""
    if dist < 24:
        return PINK_EDGE
    if dist < 62:
        return PINK_MID
    if dist < 105:
        return PINK_INNER
    return PINK_CORE


def draw_glowing_outline(pen, screen, points):
    """Trace a soft neon-pink glow and crisp heart outline."""
    layers = [
        (10, "#3d0020", 0.0),    # Outer ambient glow
        (5, "#99004d", 0.0),     # Mid glow
        (2, "#ff4da6", 0.006),   # Animated crisp border
    ]
    for width, color, delay in layers:
        pen.pensize(width)
        pen.pencolor(color)
        pen.penup()
        pen.goto(points[0])
        pen.pendown()
        for idx, (x, y) in enumerate(points[1:], start=1):
            pen.goto(x, y)
            if delay > 0 and idx % 2 == 0:
                screen.update()
                time.sleep(delay)
        screen.update()


def fill_heart_with_text(pen, screen, fill_polygon):
    """Fill the heart row-by-row with repeated pink 'I love you ' text."""
    xs = [p[0] for p in fill_polygon]
    ys = [p[1] for p in fill_polygon]
    min_x, max_x = int(min(xs)), int(max(xs))
    min_y, max_y = int(min(ys)), int(max(ys))

    sampled_edge = fill_polygon[::3]
    phrase_len = len(PHRASE)
    pen.penup()

    row_index = 0
    y = max_y
    while y >= min_y:
        col_index = 0
        row_had_text = False
        x = min_x

        while x <= max_x:
            if point_in_polygon(x, y, fill_polygon):
                ch = PHRASE[(col_index + row_index * 4) % phrase_len]
                if ch != " ":
                    dist = edge_distance(x, y, sampled_edge)
                    pen.pencolor(pick_pink_shade(dist))
                    pen.goto(x, y - 7)  # Vertically center the glyph
                    pen.write(ch, align="center", font=FONT)
                    row_had_text = True
            x += STEP_X
            col_index += 1

        if row_had_text:
            screen.update()
            time.sleep(0.035)  # Smooth top-to-bottom reveal

        y -= STEP_Y
        row_index += 1


def main():
    screen = turtle.Screen()
    screen.setup(width=760, height=700)
    screen.bgcolor("black")
    screen.title("Procedural Pink Heart")
    screen.tracer(0)  # Manual screen updates for smooth animation

    pen = turtle.Turtle()
    pen.hideturtle()
    pen.speed(0)

    # Slightly inset the text polygon so letters sit cleanly inside the border
    outline_points = generate_heart_points(HEART_SCALE, Y_OFFSET)
    fill_points = generate_heart_points(HEART_SCALE * 0.93, Y_OFFSET)

    try:
        draw_glowing_outline(pen, screen, outline_points)
        fill_heart_with_text(pen, screen, fill_points)
        screen.update()
        turtle.done()
    except (turtle.Terminator, tkinter.TclError):
        pass  # Exit cleanly if the window is closed mid-animation


if __name__ == "__main__":
    main()