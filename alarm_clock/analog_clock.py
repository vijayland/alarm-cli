import math

W, H = 29, 13
CX, CY = W // 2, H // 2
RX = (W - 3) / 2
RY = (H - 1) / 2


def _plot(grid: list[list[str]], x: float, y: float, ch: str) -> None:
    xi, yi = round(x), round(y)
    if 0 <= xi < W and 0 <= yi < H:
        grid[yi][xi] = ch


def render_analog(hour: int, minute: int, second: int) -> list[str]:
    grid = [[' '] * W for _ in range(H)]

    # Circle outline
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        _plot(grid, CX + RX * math.sin(rad), CY - RY * math.cos(rad), '·')

    # Hour markers: ◆ at 12/3/6/9, • elsewhere
    for h in range(12):
        rad = math.radians(h * 30)
        ch = '◆' if h % 3 == 0 else '•'
        _plot(grid, CX + RX * 0.86 * math.sin(rad), CY - RY * 0.86 * math.cos(rad), ch)

    # Second hand (thin dashes)
    s_rad = math.radians(second * 6)
    s_steps = max(1, int(RY * 0.85))
    for i in range(1, s_steps + 1):
        t = i / s_steps
        _plot(grid, CX + RX * 0.78 * t * math.sin(s_rad),
              CY - RY * 0.78 * t * math.cos(s_rad), '╌')

    # Minute hand (bold)
    m_rad = math.radians(minute * 6 + second * 0.1)
    m_steps = max(1, int(RY * 0.70))
    for i in range(1, m_steps + 1):
        t = i / m_steps
        _plot(grid, CX + RX * 0.63 * t * math.sin(m_rad),
              CY - RY * 0.63 * t * math.cos(m_rad), '▓')

    # Hour hand (thick, shorter)
    h_rad = math.radians((hour % 12) * 30 + minute * 0.5)
    h_steps = max(1, int(RY * 0.42))
    for i in range(1, h_steps + 1):
        t = i / h_steps
        _plot(grid, CX + RX * 0.38 * t * math.sin(h_rad),
              CY - RY * 0.38 * t * math.cos(h_rad), '█')

    # Center pivot
    _plot(grid, CX, CY, '●')

    return [''.join(row) for row in grid]
