# run68／run68xでの再現（Human上自己生成・整形）

Human68k CUIエミュレータrun68x上で、生成されたEHBASIC.X自身に
整形.BASとASMX-H.BASを回させる再現手順です。
確認はすべてエミュレータ上で、実機Human68k確認ではありません。

## 環境

- run68xはkg68k氏の版、**v2.3.3**で確認しています。
  fork版とは挙動が異なる場合がある（コンソール／リダイレクト判定
  などで差が確認されています）ため、本書の手順と数値は
  kg68k版v2.3.3前提です。run68x本体は同梱していません。
- ホストになるEHBASIC.X（14,016B）は利用者が用意します。
  最初の1つは
  [ehbasic-x68k-tools](https://github.com/kyo-ta04/ehbasic-x68k-tools)
  の経路（HAS/HLK）で作るか、SIM側で生成してください
  （[README](../../README.md) のブートストラップ参照）。
  ピンは [../pins.md](../pins.md)。
- HAS/HLKは比較の物差し（oracle）として任意に使うもので、
  同梱していません。再配布・リポジトリ収録はしません。
  自己生成の再現自体には不要です。

## 投入の注意（stdin CRLF必須）

BASICプログラムをstdinからプリロードする場合、**改行はCRLF必須**です。
LFのみでは行が確定しません（実測）。ASMX-H.BASは47,702Bで、
stdinプリロードのバッファ（64KB）に収まります。

## 整形の再現

- 入力: Lee 3.52原本2ファイル（asm＋inc）。そのまま置ける形を
  優先し、連結1ファイルにはしていません。
- 実行: ホストEHBASIC.X上で `basic/SEIKEI.BAS`（397行）を回します。
  処理順は「inc→ラッパー→asm本体」で、INCLUDE復帰は不要です。
- 期待結果: 「SEIKEI DONE: 5653 LINES TO SLOT6.TXT」、
  出力86,681B／5,653行、md5 `5bd0aee9b212e755b988c4b25b693760`。
  進捗はHEADER DONE→INC DONE 96行→WRAPPER DONEの順に表示されます。
- 所要時間: run68（VM上）で約89秒（実測）。Windows上のrun68xでも
  再現済みですが、そちらの所要時間は未計測です。

## 自己生成の再現

- 入力: 整形出力86,681B（ファイルで渡します）。
- 実行: ホストEHBASIC.X上で `basic/ASMX-H.BAS`
  （47,702B／1,551行）を回します。ASMX.BAS本体は無変更で、
  入出力層（スロット入出力USRカーネル経由のファイル読み書き）だけを
  Human用に差し替えた版です。
- 期待結果: PASS 1（6歩、RELAX 1）→PASS 2→
  「ASMX DONE: 14016 BYTES TO SLOT 5」。生成物14,016Bが
  ホストEHBASIC.X自身とバイト完全一致します。
- 所要時間（実測）: run68（VM上）で9分15秒、
  Windows上のrun68xで10分13秒。機械に依存します。

## 照合手順

生成物とホスト自身をバイト比較します。

- Linux／WSL2: `cmp` で差0バイトを確認し、md5が
  `ea4f277cef69fc02569457aad6c493a0` と一致すること。
- Windows: `fc /b` で差なしを確認すること。

生成物を起動しての確認（バナー、PRINT、RAMBASE、ASCIIART）は
[tests/smoke.md](../../tests/smoke.md) を参照してください。
run68上では `PRINT HEX$(RAMBASE)` は `2BBB2` です
（ロードアドレス依存のため、環境が変われば値も変わります）。

なお、整形出力が現行入力と同一バイト列であることから、
整形→ASMX-Hの通し実行は判断により省略しています
（入力同一で生成物の一致が保証されるため）。
