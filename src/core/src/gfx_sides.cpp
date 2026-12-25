// The sides of a wide screen around a narrower picture (gfx/sides.hpp).

#include "bb/core/gfx/sides.hpp"

#include <algorithm>
#include <vector>

namespace bb::core::gfx {

namespace {

// The blur works on the averages of 8x8 cells (cheap enough for every
// frame on the Switch), each pass a cell and the 2 on each side, then the
// cells are spread back over the pixels between their centres.
constexpr int kCell = 8;
constexpr int kRadius = 2;
constexpr int kPasses = 2;
// The brightness kept, in 256ths: next to the picture, and at the
// screen's edge.
constexpr int kKeepNear = 115;
constexpr int kKeepFar = 72;

struct Colour {
    int r = 0;
    int g = 0;
    int b = 0;
};

// A box blur along n cells of the grid, `stride` apart from `first`, the
// end cells repeated beyond the ends.
void blurLine(std::vector<Colour>& grid, int first, int stride, int n, std::vector<Colour>& line) {
    line.clear();
    for (int i = 0; i < n; ++i) {
        line.push_back(grid[static_cast<std::size_t>(first + i * stride)]);
    }
    for (int i = 0; i < n; ++i) {
        Colour sum;
        for (int k = -kRadius; k <= kRadius; ++k) {
            const Colour& c = line[static_cast<std::size_t>(std::clamp(i + k, 0, n - 1))];
            sum.r += c.r;
            sum.g += c.g;
            sum.b += c.b;
        }
        constexpr int kWidth = 2 * kRadius + 1;
        grid[static_cast<std::size_t>(first + i * stride)] = {sum.r / kWidth, sum.g / kWidth, sum.b / kWidth};
    }
}

int lerp(int a, int b, int f) {
    return a + (b - a) * f / 256;
}

// One side, `size` columns wide: at distance d from the picture (0 next to
// it), the screen column edge - inward * (d + 1) gets the blurred colours
// around the picture's column edge + inward * d.
void fillSide(Pixmap& screen, int edge, int inward, int size, int stageWidth) {
    const int height = screen.height();
    if (size <= 0 || height <= 0 || stageWidth <= 0) {
        return;
    }
    const int columns = (size + kCell - 1) / kCell;
    const int rows = (height + kCell - 1) / kCell;
    const auto cell = [columns](int i, int j) { return static_cast<std::size_t>(j * columns + i); };

    // The averages of the cells.
    std::vector<Colour> grid(static_cast<std::size_t>(columns * rows));
    std::vector<int> count(grid.size());
    for (int y = 0; y < height; ++y) {
        const Pixel* row = screen.row(y);
        for (int d = 0; d < size; ++d) {
            const Pixel p = row[edge + inward * std::min(d, stageWidth - 1)];
            Colour& c = grid[cell(d / kCell, y / kCell)];
            c.r += red(p);
            c.g += green(p);
            c.b += blue(p);
            count[cell(d / kCell, y / kCell)] += 1;
        }
    }
    for (std::size_t i = 0; i < grid.size(); ++i) {
        grid[i] = {grid[i].r / count[i], grid[i].g / count[i], grid[i].b / count[i]};
    }

    std::vector<Colour> line;
    for (int pass = 0; pass < kPasses; ++pass) {
        for (int j = 0; j < rows; ++j) {
            blurLine(grid, j * columns, 1, columns, line);
        }
        for (int i = 0; i < columns; ++i) {
            blurLine(grid, i, columns, rows, line);
        }
    }

    // Each pixel between the centres of the 4 cells around it, darkened.
    const auto toCells = [](int pixel, int last) {
        return std::clamp((2 * pixel + 1 - kCell) * 128 / kCell, 0, last * 256);
    };
    for (int y = 0; y < height; ++y) {
        const int v = toCells(y, rows - 1);
        const int j0 = v / 256;
        const int j1 = std::min(j0 + 1, rows - 1);
        const int fv = v % 256;
        Pixel* row = screen.row(y);
        for (int d = 0; d < size; ++d) {
            const int u = toCells(d, columns - 1);
            const int i0 = u / 256;
            const int i1 = std::min(i0 + 1, columns - 1);
            const int fu = u % 256;
            const Colour& a = grid[cell(i0, j0)];
            const Colour& b = grid[cell(i1, j0)];
            const Colour& c = grid[cell(i0, j1)];
            const Colour& e = grid[cell(i1, j1)];
            const int keep = kKeepNear - (kKeepNear - kKeepFar) * d / std::max(size - 1, 1);
            const auto channel = [&](int Colour::*part) {
                const int top = lerp(a.*part, b.*part, fu);
                const int bottom = lerp(c.*part, e.*part, fu);
                return static_cast<std::uint8_t>(lerp(top, bottom, fv) * keep / 256);
            };
            row[edge - inward * (d + 1)] = makePixel(channel(&Colour::r), channel(&Colour::g), channel(&Colour::b));
        }
    }
}

}  // namespace

void fillSides(Pixmap& screen, int stageX, int stageWidth) {
    const int left = std::clamp(stageX, 0, screen.width());
    const int right = std::clamp(screen.width() - stageX - stageWidth, 0, screen.width());
    if (stageWidth <= 0 || stageX + stageWidth > screen.width() || stageX < 0) {
        return;
    }
    fillSide(screen, stageX, 1, left, stageWidth);
    fillSide(screen, stageX + stageWidth - 1, -1, right, stageWidth);
}

}  // namespace bb::core::gfx
