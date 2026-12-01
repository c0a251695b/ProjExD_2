import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内にあるか判定する
    引数：こうかとんRectまたは爆弾Rect
    戻り値：横方向・縦方向の判定結果
    画面内ならTrue、画面外ならFalse
    """

    yoko, tate = True, True

    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False

    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False

    return yoko, tate
def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    引数：スクリーンSurface
    戻り値：なし
    """
    black_img = pg.Surface((WIDTH, HEIGHT))
    black_img.fill((0, 0, 0))
    black_img.set_alpha(200)
    screen.blit(black_img, (0, 0))

    font = pg.font.Font(None, 100)
    txt = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(txt, txt_rct)

    kk_img = pg.image.load("fig/8.png")
    kk_rct = kk_img.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 + 100)
    )
    screen.blit(kk_img, kk_rct)

    pg.display.update()
    time.sleep(5)

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    10段階の爆弾Surfaceと加速度のリストを作成委する
    引数：なし
    戻り値：爆弾Surfaceのリストと加速度のリスト
    """
    bb_imgs = []

    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(
            bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r
        )
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    bb_accs = [a for a in range(1, 11)]

    return bb_imgs, bb_accs

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動方向に対応するこうかとん画像の辞書を生成する
    引数：なし
    戻り値：移動量タプルと画像Surfaceの辞書
    """
    img = pg.image.load("fig/3.png")
    left_img = pg.transform.rotozoom(img, 0, 0.9)
    right_img = pg.transform.flip(left_img, True, False)

    kk_imgs = {
        (0, 0): left_img,
        (-5, 0): left_img,
        (5, 0): right_img,
        (0, -5): pg.transform.rotozoom(left_img, -90, 1),
        (0, 5): pg.transform.rotozoom(left_img, 90, 1),
        (-5, -5): pg.transform.rotozoom(left_img, -45, 1),
        (-5, 5): pg.transform.rotozoom(left_img, 45, 1),
        (5, -5): pg.transform.rotozoom(right_img, 45, 1),
        (5, 5): pg.transform.rotozoom(right_img, -45, 1),
    }

    return kk_imgs

def calc_orientation(
    org: pg.Rect,
    dst: pg.Rect,
    current_xy: tuple[float, float]
) -> tuple[float, float]:
    """
    爆弾からこうかとんへの移動方向を計算する
    引数：爆弾Rect、こうかとんRect、現在の速度
    戻り値：横方向と縦方向の速度
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery

    distance = math.hypot(dx, dy)

    if distance < 300:
        return current_xy

    vx = dx / distance * math.sqrt(50)
    vy = dy / distance * math.sqrt(50)

    return vx, vy

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の作成
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(10, WIDTH - 10), random.randint(10, HEIGHT - 10)
    vx, vy = 5, 5
    
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 

        # こうかとんの移動
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, delta in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += delta[0]
                sum_mv[1] += delta[1]
                  
        # 移動方向に応じて画像を変更する
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct = kk_img.get_rect(center=kk_rct.center)
        kk_rct.move_ip(sum_mv)
        
        if not all(check_bound(kk_rct)):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        
        kk_rct.clamp_ip(screen.get_rect())
        screen.blit(kk_img, kk_rct)

        # 爆弾の追従
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        
        # 爆弾の拡大と加速
        idx = min(tmr // 500, 9)
        bb_img = bb_imgs[idx]
        bb_rct = bb_img.get_rect(center=bb_rct.center)
        
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        
        # 爆弾の移動と反射
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
            
        bb_rct.clamp_ip(screen.get_rect())
        screen.blit(bb_img, bb_rct)

        # 衝突判定
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
