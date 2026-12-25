#pragma once

#include "bb/core/gfx/pixmap.hpp"
#include "bb/core/gfx/sprite.hpp"

namespace bb::core::gfx {

// Where a 640-pixel picture of 2002 starts on a screen: 0 on the 640-pixel
// screen, in the middle of a wider one (107 on the 854-pixel screen).
inline int pictureX(const Pixmap& screen) noexcept {
    return screen.width() > kScreenWidth ? (screen.width() - kScreenWidth) / 2 : 0;
}

// The sides of a wide screen around a picture made for a narrower one (a
// 640-pixel picture of 2002 on the 854-pixel screen of the widescreen
// option), when no wider version of it exists: the picture's own edges,
// mirrored outwards, blurred and darkened (more so towards the screen's
// edges), so that its colours reach the screen's edges without a copy of
// what is drawn near them. The picture is the columns stageX to
// stageX + stageWidth - 1, every row; the columns left and right of it are
// written, the picture is not. Integer arithmetic only: the same picture
// gives the same pixels everywhere (the replays fingerprint them).
void fillSides(Pixmap& screen, int stageX, int stageWidth);

}  // namespace bb::core::gfx
