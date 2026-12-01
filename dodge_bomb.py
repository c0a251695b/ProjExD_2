import math
import os
import random
import sys
import time

import pygame as pg


WIDTH, HEIGHT = 1100, 650

# 矢印キーと移動量（横方向、縦方向）の対応辞書
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}

# 画像を相対パスで読み込めるようにする
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内にあるか判定する
    引数：こうかとんRectまたは爆弾Rect
    戻り値：横方向・縦方向の判定結果
    画面内ならTrue、画面外ならFalse
    """

    yoko, tate = True, True

    # 横方向に画面からはみ出しているか判定する
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False

    # 縦方向に画面からはみ出しているか判定する
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False

    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    引数：スクリーンSurface
    戻り値：なし
    """

    # 半透明の黒いSurfaceを重ねて画面を暗くする
    black_img = pg.Surface((WIDTH, HEIGHT))
    black_img.fill((0, 0, 0))
    black_img.set_alpha(200)
    screen.blit(black_img, (0, 0))

    # 白色のGame Overの文字を画面中央に表示する
    font = pg.font.Font(None, 100)
    txt = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(txt, txt_rct)

    # ゲームオーバー用のこうかとん画像を文字の下に表示する
    kk_img = pg.image.load("fig/8.png")
    kk_rct = kk_img.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 + 100)
    )
    screen.blit(kk_img, kk_rct)

    # ゲームオーバー画面を5秒間維持する
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    10段階の爆弾Surfaceと加速度のリストを作成する
    引数：なし
    戻り値：爆弾Surfaceのリストと加速度のリスト
    """
    bb_imgs = []

    # 半径10から100までの10種類の爆弾画像を作成する
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(
            bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r
        )

        # 背景の黒色を透明にして赤い円だけを表示する
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    # 爆弾の速度に掛ける1～10倍の倍率を作成する
    bb_accs = [a for a in range(1, 11)]

    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動方向に対応するこうかとん画像の辞書を生成する
    引数：なし
    戻り値：移動量タプルと画像Surfaceの辞書
    """
    # 元画像を0.9倍に縮小し、左右の画像を用意する
    img = pg.image.load("fig/3.png")
    left_img = pg.transform.rotozoom(img, 0, 0.9)
    right_img = pg.transform.flip(left_img, True, False)

    # 移動方向に対応する画像をあらかじめ作成しておく
    kk_imgs = {
        (0, 0): left_img,  # 停止
        (-5, 0): left_img,  # 左
        (5, 0): right_img,  # 右
        (0, -5): pg.transform.rotozoom(left_img, -90, 1),  # 上
        (0, 5): pg.transform.rotozoom(left_img, 90, 1), #  下
        (-5, -5): pg.transform.rotozoom(left_img, -45, 1),  # 左上
        (-5, 5): pg.transform.rotozoom(left_img, 45, 1),  # 左下
        (5, -5): pg.transform.rotozoom(right_img, 45, 1),  # 右上
        (5, 5): pg.transform.rotozoom(right_img, -45, 1),  # 右下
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
    # 爆弾からこうかとんへの差ベクトルを求める
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery

    # 2つのオブジェクトの中心間の距離を求める
    distance = math.hypot(dx, dy)

    # 距離が300未満の場合は追従せず、現在の方向を維持する
    if distance < 300:
        return current_xy

    # 速度ベクトルの大きさが√50になるように正規化する
    vx = dx / distance * math.sqrt(50)
    vy = dy / distance * math.sqrt(50)

    return vx, vy


def main():
    # ウィンドウのタイトル、画面サイズ、背景画像を設定する
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    
    # こうかとんの初期画像と初期座標を設定する
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の画像と加速倍率のリストを作成する
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()

    # 爆弾全体が画面内に収まるようにランダムに配置する
    bb_rct.center = random.randint(10, WIDTH - 10), random.randint(10, HEIGHT - 10)
    
    # 爆弾の横方向・縦方向の初期速度
    vx, vy = 5, 5
    
    clock = pg.time.Clock()
    tmr = 0  #ゲーム開始からのフレーム数


    # ゲームのメインループ
    while True:
         # ウィンドウが閉じられた場合はゲームを終了する
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        
         # 前のフレームの描画を消すために背景を貼り付ける
        screen.blit(bg_img, [0, 0]) 

         # 押されている矢印キーに対応する移動量を合計する
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        for key, delta in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += delta[0]
                sum_mv[1] += delta[1]
                  
        # 移動方向に応じてこうかとんの画像を変更する
        kk_img = kk_imgs[tuple(sum_mv)]

        # 画像の回転後も中心座標を維持する
        kk_rct = kk_img.get_rect(center=kk_rct.center)
        kk_rct.move_ip(sum_mv)

        # 画面外に移動した場合は移動前の位置に戻す
        if not all(check_bound(kk_rct)):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])

        # 画像の回転によるはみ出しを補正して描画する
        kk_rct.clamp_ip(screen.get_rect())
        screen.blit(kk_img, kk_rct)

        # こうかとんに近づくように爆弾の移動方向を計算する
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        
        # 500フレームごとに爆弾を拡大・加速する
        # インデックスを最大9に制限し、10段階までとする
        idx = min(tmr // 500, 9)
        bb_img = bb_imgs[idx]

        # 爆弾の中心座標を維持したままRectの大きさを更新する
        bb_rct = bb_img.get_rect(center=bb_rct.center)

        # 現在の速度に加速倍率を掛ける
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        
        # 爆弾を移動させ、画面外に出たか判定する
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        
        if not yoko:  # 横方向にはみ出ていたら
            vx *= -1  # vxの符号を反転させる
        if not tate:  # 縦方向にはみ出ていたら
            vy *= -1  # vyの符号を反転させる
            
        # 爆弾が画面外にはみ出さないように補正して描画する
        bb_rct.clamp_ip(screen.get_rect())
        screen.blit(bb_img, bb_rct)

        # こうかとんと爆弾のRectが重なった場合はゲーム終了
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        # 画面を更新し、フレーム数を加算する
        pg.display.update()
        tmr += 1
        # フレームレートを最大50FPSに制限する
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
