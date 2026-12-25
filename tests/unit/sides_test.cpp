#include <doctest.h>

#include "bb/core/gfx/sides.hpp"

namespace gfx = bb::core::gfx;

namespace {

constexpr int kWide = 854;
constexpr int kStageX = 107;
constexpr int kStage = 640;

// An 854x480 screen with a 640-pixel picture in the middle: pixel(x, y) of
// the picture, red on the sides (which fillSides() must overwrite).
template <typename Picture>
gfx::Pixmap screenWith(Picture pixel) {
    gfx::Pixmap screen(kWide, 480, gfx::makePixel(255, 0, 0));
    for (int y = 0; y < 480; ++y) {
        for (int x = 0; x < kStage; ++x) {
            screen.at(kStageX + x, y) = pixel(x, y);
        }
    }
    return screen;
}

}  // namespace

TEST_CASE("sides: a plain picture gives its colour, darker towards the screen's edges") {
    const gfx::Pixel colour = gfx::makePixel(200, 100, 50);
    gfx::Pixmap screen = screenWith([&](int, int) { return colour; });
    gfx::fillSides(screen, kStageX, kStage);

    for (int y : {0, 240, 479}) {
        // Next to the picture 115/256 of it, at the screen's edges 72/256.
        CHECK(screen.at(kStageX - 1, y) == gfx::makePixel(89, 44, 22));
        CHECK(screen.at(kStageX + kStage, y) == gfx::makePixel(89, 44, 22));
        CHECK(screen.at(0, y) == gfx::makePixel(56, 28, 14));
        CHECK(screen.at(kWide - 1, y) == gfx::makePixel(56, 28, 14));
        // The picture is left as it was.
        CHECK(screen.at(kStageX, y) == colour);
        CHECK(screen.at(kStageX + kStage - 1, y) == colour);
    }
}

TEST_CASE("sides: a picture with black edges keeps black sides") {
    gfx::Pixmap screen = screenWith([](int x, int) {
        return x >= 200 && x < 440 ? gfx::makePixel(255, 255, 255) : gfx::kAlphaMask;
    });
    gfx::fillSides(screen, kStageX, kStage);
    for (int y = 0; y < 480; y += 7) {
        for (int x = 0; x < kStageX; ++x) {
            REQUIRE(screen.at(x, y) == gfx::kAlphaMask);
            REQUIRE(screen.at(kWide - 1 - x, y) == gfx::kAlphaMask);
        }
    }
}

TEST_CASE("sides: each side comes from its own edge, mirrored") {
    // Blue on the left half, green on the right half, a white band near the
    // top: the left side is blue, the right side green, both lit near the top.
    gfx::Pixmap screen = screenWith([](int x, int y) {
        if (y < 40) {
            return gfx::makePixel(255, 255, 255);
        }
        return x < kStage / 2 ? gfx::makePixel(0, 0, 200) : gfx::makePixel(0, 200, 0);
    });
    gfx::fillSides(screen, kStageX, kStage);

    const gfx::Pixel left = screen.at(50, 300);
    const gfx::Pixel right = screen.at(kWide - 51, 300);
    CHECK(gfx::blue(left) > 0);
    CHECK(gfx::green(left) == 0);
    CHECK(gfx::green(right) > 0);
    CHECK(gfx::blue(right) == 0);
    // The same distance from the picture on both sides: the same brightness.
    CHECK(gfx::blue(left) == gfx::green(right));
    // The white band shows, blurred, above.
    CHECK(gfx::red(screen.at(50, 10)) > gfx::red(screen.at(50, 300)));
}

TEST_CASE("sides: nothing to do without room beside the picture") {
    gfx::Pixmap screen(640, 480, gfx::makePixel(10, 20, 30));
    gfx::fillSides(screen, 0, 640);
    CHECK(screen.at(0, 0) == gfx::makePixel(10, 20, 30));
    CHECK(screen.at(639, 479) == gfx::makePixel(10, 20, 30));
}
