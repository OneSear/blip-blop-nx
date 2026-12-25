// The full-screen pictures of 2002 on the wider screen (wide_pictures.hpp).

#include "bb/game/wide_pictures.hpp"

#include <iterator>

#include "bb/assets/sprites/inter.hpp"
#include "bb/core/gfx/sides.hpp"

namespace bb::game {

namespace {

namespace inter = bb::assets::sprites::inter;

// The wider versions (tools/art/wide_pictures.py), and the pictures with
// black edges. The pictures of 640 pixels not listed get sides made from
// their edges: the ones with a character cut by an edge (end.gfx 0, 8 and
// 9, brief1_1 and brief3_1; theend.gfx 0, THE END, where the blonde's arm
// leaves the picture), and end.gfx 7, which end.gfx 8 always covers part
// of. (The scrolling bands of the intro, which repeat, are drawn again
// further out by the cutscene player.)
constexpr WidePicture kWidePictures[] = {
    {"data/inter.gfx", inter::kGameOver, inter::kGameOverWide},
    {"data/inter.gfx", inter::kTitle, kBlackSides},
    {"data/intro.gfx", 4, 36},  // the starburst behind Lara
    {"data/intro.gfx", 6, kBlackSides},
    {"data/intro.gfx", 12, 37},  // the red curtains
    {"data/intro.gfx", 13, 38},
    {"data/intro.gfx", 28, kBlackSides},
    {"data/end.gfx", 5, 22},   // Blip and Blop on the moon
    {"data/end.gfx", 6, 23},   // the plumber on rings
    {"data/end.gfx", 10, 24},  // the cow on the moon
    {"data/end.gfx", 12, 25},  // the stars the cows fall through
    {"data/end.gfx", 13, 26},
    {"data/theend.gfx", 1, 2},  // the cow on the moon again
    {"data/brief6_1.gfx", 0, 1},
};

}  // namespace

std::vector<WidePicture> widePictures() {
    return {std::begin(kWidePictures), std::end(kWidePictures)};
}

int widePicture(std::string_view bank, int image, int bankSize) {
    for (const WidePicture& p : kWidePictures) {
        if (p.bank == bank && p.image == image) {
            return p.wide < bankSize ? p.wide : kNoWidePicture;
        }
    }
    return kNoWidePicture;
}

void drawPicture(core::gfx::Pixmap& screen, const core::gfx::SpriteBank& images, std::string_view bank, int image,
                 int x, int y) {
    namespace gfx = core::gfx;
    const int origin = gfx::pictureX(screen);
    if (origin == 0) {
        gfx::draw(screen, *images[image], x, y);
        return;
    }
    const int wide = widePicture(bank, image, images.size());
    if (wide >= 0) {
        gfx::draw(screen, *images[wide], origin + x, y);
        return;
    }
    if (wide == kBlackSides) {
        const gfx::Rect left{0, 0, origin, screen.height()};
        const gfx::Rect right{origin + gfx::kScreenWidth, 0, screen.width() - origin - gfx::kScreenWidth,
                              screen.height()};
        gfx::fill(screen, &left, gfx::kAlphaMask);
        gfx::fill(screen, &right, gfx::kAlphaMask);
    }
    gfx::draw(screen, *images[image], origin + x, y);
    if (wide != kBlackSides) {
        gfx::fillSides(screen, origin, gfx::kScreenWidth);
    }
}

}  // namespace bb::game
