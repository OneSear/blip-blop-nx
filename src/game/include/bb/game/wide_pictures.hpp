#pragma once

#include <string_view>
#include <vector>

#include "bb/core/gfx/pixmap.hpp"
#include "bb/core/gfx/sprite.hpp"

namespace bb::game {

// The full-screen pictures of 2002 on the 854-pixel screen of the
// widescreen option. A picture with a wider version in its bank shows it:
// 854 pixels wide, the picture's 640 columns in the middle and 107 added on
// each side, its hotspot 107 pixels further right, so that drawn 107
// pixels right of where the picture goes on the 640-pixel screen it covers
// the whole width (tools/art/wide_pictures.py makes them, appended to the
// banks by tools/data/fix_legacy_data.py). A picture whose edges are black
// needs none: the screen is black beside it. The others get sides made
// from their edges (core::gfx::fillSides()).

// The bank of the title, the menus and the game over picture.
constexpr std::string_view kInterfaceBank = "data/inter.gfx";

// What widePicture() gives for a picture without a wider version, and for
// one whose sides are black.
constexpr int kNoWidePicture = -1;
constexpr int kBlackSides = -2;

// The wider version of image `image` of the bank file `bank` ("data/
// intro.gfx"), if the bank has it (bankSize images): its index, or
// kNoWidePicture or kBlackSides.
int widePicture(std::string_view bank, int image, int bankSize);

// The pictures widePicture() knows (for the tests): a bank file, an image,
// its wider version or kBlackSides.
struct WidePicture {
    std::string_view bank;
    int image = 0;
    int wide = kNoWidePicture;
};
std::vector<WidePicture> widePictures();

// Draws image `image` of `images` (the bank file `bank`), a full-screen
// picture of 2002, with its hotspot at (x, y) of the 640-pixel screen: as
// it is on that screen; on a wider one, in the middle (core::gfx::
// pictureX()), its wider version, or the picture between black sides or
// sides made from its edges.
void drawPicture(core::gfx::Pixmap& screen, const core::gfx::SpriteBank& images, std::string_view bank,
                 int image, int x = 0, int y = 0);

}  // namespace bb::game
