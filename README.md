# ehbasic68k-selfhost

Lee Davison氏のEhBASIC 68K Ver 3.52 generic原本から、BASICプログラム
自身の手でEhBASICを生成する自己ホストの道具一式です。
EhBASIC本体（原本・整形済み入力・生成バイナリ）はこのリポジトリに
含まれていません。原本は利用者が自分で用意し、ハッシュを照合して
から生成してください（[NOTICE.md](NOTICE.md)、[docs/pins.md](docs/pins.md)）。

## 生成できるもの

| 生成物 | サイズ | 経路 |
|---|---:|---|
| `EHBASIC.X`（Human68k版） | 14,016B | 整形.BAS → ASMX.BAS／ASMX-H.BAS |
| EMUCボード版バイナリ | 13,774B | SEIKEI-BOARD.BAS → ASM.BAS v1.1 |

どちらもLee 3.52原本（EASy68k書式のasm＋inc 2ファイル）を入力とします。
EHBASIC.Xは、同じLee 3.52本体＋X68K入口ラッパーをHAS/HLKで組んだ版と
バイト完全一致（差0バイト）であることを確認済みです。
生成されたEHBASIC.X自身が整形.BASとASMX-H.BASを回せるため、
Human68k側の輪は閉じています（自己生成の実測は
[docs/reproduction/run68.md](docs/reproduction/run68.md)）。

図は `docs/images/` にあります:
[経路図](docs/images/asmx-fig-routes-seikei-2026-12-23.png) /
[完成図](docs/images/asmx-fig-completion-seikei-2026-12-23.png) /
[完成形](docs/images/asmx-fig-ideal-seikei-2026-12-23.png)。

## 経路

### BASICによる自己ホスト経路（本命）

- X68K側: 整形.BAS（`basic/SEIKEI.BAS`）がLee原本をASM.BAS内部形式へ
  整形し、ASMX-H.BAS（`basic/ASMX-H.BAS`）が内部形式からEHBASIC.Xを
  生成します（再配置表生成込み）。SIM上では `basic/ASMX.BAS` が同じ
  役割を担います。
- ボード側: `basic/SEIKEI-BOARD.BAS` がボード用入力を整形し、
  凍結版 `basic/ASM.BAS`（v1.1）がボード版バイナリを生成します。

### PC側の近道（asm68k2.py）

`tools/asm68k2.py` は単一スクリプトのアセンブラで、
`--ehbasic352` モードに整形のPC版＋ターゲット別ラッパー定型DATA＋
ピン照合を内蔵しています。同じものが
[asm68k-pyリポジトリ](https://github.com/kyo-ta04/asm68k-py)でも
公開されています。

```
python3 tools/asm68k2.py --ehbasic352 board BASIC.asm BASIC.inc -o OUT.bin
python3 tools/asm68k2.py --ehbasic352 x68k  BASIC.asm BASIC.inc -o OUT.bin
```

- `board`: EMUCボード版バイナリ（13,774B、ASM.BAS生成のゴールデンと
  バイト単位一致）まで1コマンドで生成します。
- `x68k`: X68K版の生アセンブルまでです。.Xヘッダ＋再配置テーブルの
  生成はASMX.BASの担当で、このモードの出力そのものはEHBASIC.Xでは
  ありません。

入力・出力のピン（サイズ／md5）は実行時に照合表示されます。
EhBASIC本体のコードはこのスクリプトにも同梱されていません。

## ブートストラップ（最初の1つをどう用意するか）

道具を回すには先にEhBASICが1つ必要です。入口は3つあります。

1. **X68K側**: [ehbasic-x68k-tools](https://github.com/kyo-ta04/ehbasic-x68k-tools)
   の経路（HAS/HLK）で最初のEHBASIC.Xを作ります。以後は整形＋ASMX-Hで
   自己生成が閉じます。
2. **ボード側**: EMUCファームウェアに焼き込まれたEhBASICで
   ASM.BAS／整形を回します。
3. **SIM側**: 利用者が用意したEhBASICイメージをMusashi SIMハーネス
   （`sim/`）に渡します。イメージ自体はリポジトリに入れておらず、
   ハッシュピンのみ [docs/pins.md](docs/pins.md) に示しています。

## 現在の状態（2026-12-24時点）

- X68K版EHBASIC.X（14,016B）: HAS/HLK版とバイト完全一致。
  run68／run68xでの自己生成・整形再現、XM6 TypeGでの起動確認まで
  済んでいます。
- ボード版（13,774B）: **SIM確認までで、ファームウェアへの焼き込みは
  未実施**です。実機スモークも未実施です。
- MEZ68008／MEZ68030向けの3.52化は棚上げで、本リポジトリでは
  未対応です（気が向いたら、の枠です）。
- 実X68000／Human68kハードウェアでの確認は行っていません。
  確認環境はすべてエミュレータ（Musashi SIM／run68／run68x／
  XM6 TypeG）です。
- XM6 TypeG上での整形・自己生成の実行は未実施です（起動確認のみ）。
- EMUCボード実機上での整形＋自己生成も未実施です。

環境×項目の確認範囲は
[docs/reproduction/verification-matrix.md](docs/reproduction/verification-matrix.md)
にまとめています。

## 再現手順

- [docs/reproduction/musashi-sim.md](docs/reproduction/musashi-sim.md) —
  Musashi SIM（ボード側再現）
- [docs/reproduction/run68.md](docs/reproduction/run68.md) —
  run68／run68x（Human上自己生成・整形再現）
- [docs/reproduction/xm6-typeg.md](docs/reproduction/xm6-typeg.md) —
  XM6 TypeG（最終確認）
- [tests/smoke.md](tests/smoke.md) — 共通スモーク手順と期待値
- [docs/design.md](docs/design.md) — 設計と経緯の要約
- [docs/pins.md](docs/pins.md) — 原本・中間物・生成物のピン照合表

## ライセンス

自作部分はMITです（LICENSE）。ただしEhBASIC本体は含まれておらず、
Lee Davison氏の条件が別途適用されます。第三者物の扱いを含め、
詳細は [NOTICE.md](NOTICE.md) を参照してください。

## 関連

- note記事シリーズ（DragonballEZ）: https://note.com/quiet_duck4046
- ehbasic-x68k-tools: https://github.com/kyo-ta04/ehbasic-x68k-tools
- asm68k-py（asm68k2.pyの公開元）: https://github.com/kyo-ta04/asm68k-py
