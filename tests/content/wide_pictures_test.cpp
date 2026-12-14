// The full-screen pictures of the widescreen option (wide_pictures.hpp):
// each wider version is in its bank, 854 pixels wide, the picture's height,
// its hotspot 107 pixels further right, and the picture itself in its middle
// columns; a picture said to have black sides has black edges. Read from the
// 2002 data directory and from the runtime pack.

#include <doctest.h>

#include <memory>
#include <string>

#include "bb/core/assets/asset_source.hpp"
#include "bb/core/assets/pack.hpp"
#include "bb/core/gfx/sprite.hpp"
#include "bb/core/vfs.hpp"
#include "bb/game/wide_pictures.hpp"

namespace {

namespace assets = bb::core::assets;
namespace gfx = bb::core::gfx;
using bb::game::WidePicture;

constexpr int kSide = (gfx::kWideScreenWidth - gfx::kScreenWidth) / 2;

bool black(const assets::Image16& image, int x, int y) {
    return image.pixels[static_cast<std::size_t>(y * image.width + x)] == 0;
}

void checkWidePictures(const assets::AssetSource& source) {
    for (const WidePicture& p : bb::game::widePictures()) {
        CAPTURE(std::string(p.bank));
        CAPTURE(p.image);
        std::string error;
        const auto bank = source.spriteBank(p.bank, error);
        REQUIRE_MESSAGE(bank.has_value(), error);
        const int size = static_cast<int>(bank->images.size());
        REQUIRE(p.image < size);
        const assets::SpriteImage& picture = bank->images[static_cast<std::size_t>(p.image)];
        CHECK(picture.image.width == gfx::kScreenWidth);

        if (p.wide == bb::game::kBlackSides) {
            for (int y = 0; y < picture.image.height; ++y) {
                CAPTURE(y);
                REQUIRE(black(picture.image, 0, y));
                REQUIRE(black(picture.image, picture.image.width - 1, y));
            }
            continue;
        }
        REQUIRE(p.wide < size);
        CHECK(bb::game::widePicture(p.bank, p.image, size) == p.wide);
        const assets::SpriteImage& wide = bank->images[static_cast<std::size_t>(p.wide)];
        CHECK(wide.image.width == gfx::kWideScreenWidth);
        REQUIRE(wide.image.height == picture.image.height);
        CHECK(wide.image.format == picture.image.format);
        CHECK(wide.hotspotX == picture.hotspotX + kSide);
        CHECK(wide.hotspotY == picture.hotspotY);
        bool same = true;
        for (int y = 0; y < picture.image.height; ++y) {
            for (int x = 0; x < picture.image.width; ++x) {
                same = same && wide.image.pixels[static_cast<std::size_t>(y * wide.image.width + kSide + x)] ==
                                   picture.image.pixels[static_cast<std::size_t>(y * picture.image.width + x)];
            }
        }
        CHECK(same);
    }
}

}  // namespace

TEST_CASE("the wide pictures of the 2002 data hold their picture in the middle") {
    const bb::core::Vfs files(BB_TEST_DATA_DIR);
    const assets::LegacyDataSource source(files);
    checkWidePictures(source);
}

TEST_CASE("the wide pictures of the runtime pack hold their picture in the middle") {
    std::string error;
    std::shared_ptr<const assets::PackFile> pack = assets::PackFile::open(BB_TEST_PACK, error);
    REQUIRE_MESSAGE(static_cast<bool>(pack), error);
    const assets::PackSource source(pack);
    checkWidePictures(source);
}
