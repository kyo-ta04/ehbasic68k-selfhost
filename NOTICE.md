# NOTICE

## EhBASIC本体は含まれていません

このリポジトリには、EhBASIC本体（Lee Davison氏の原本ソース、
整形済み入力、生成バイナリ）は含まれていません。
利用者がLee Davison氏のEhBASIC 68K Ver 3.52 generic原本
（EASy68k書式、asm＋incの2ファイル）を自分で用意し、
[docs/pins.md](docs/pins.md) のサイズ／ハッシュと照合したうえで
生成してください。

EhBASIC 68KはLee Davison氏本人の68K姉妹版であり、6502版の移植では
ありません。生成の土台はLee原本から直接取る形にしています。
経由するリポジトリが消失した場合に土台まで失われるリスクを避け、
出所を確かにするためです。

### 出自について（実測に基づく整理）

- 現存確認できるLee genuineの最新は、Ver 3.52 generic
  （EASy68k editor/simulator向け）です。現存するコピーは
  Jeff Tranter氏が保存していたもので、incとreadmeはEASy68K公式zip内の
  コピーとバイト完全一致することを確認しています。
- Lee本人のページには2013年に「Download version 3.53 source」の
  配布表記がありましたが、そのzip本体は現存未確認です。
  したがって「Lee genuine最終版＝3.52」と断定はしません。
- 流通している3.53／3.54はJeff Tranter氏の改訂です
  （2020年。3.53は数学エラー修正等、3.54はflash対応）。
  Lee本人の3.53との関係は未確認です。「genuine 3.54」は存在しません。
- Lee 3.52本体とJeff 3.54本体の差は6ハンクのみで、実質は3件
  （RAM不足時の処理、「Not implemented」エラー追加、バナー表記）です。

### EhBASICのライセンス表記

- 原本ヘッダ: "This program may be freely distributed for personal use
  only. All commercial rights are reserved."
  （個人利用の配布のみ可、商用権は留保。改変版の再配布については
  明示がありません。）
- Lee本人のページでは "free for personal or educational use" と
  表記が揺れています。
- このリポジトリでは、厳しい側（ヘッダの表記）で扱います。
  そのためEhBASIC本体・改変版・生成バイナリは同梱せず、
  変換・生成の道具のみを公開する形にしています。
  EhBASICの利用条件はLee Davison氏の条件に従ってください。

## 第三者物

以下はいずれも同梱していません。入手先・版・条件は各配布元に
従ってください。ここに書く版情報は、確認に使った実測記録に
基づくものだけです。

| 対象 | 役割 | 版・入手の注記 |
|---|---|---|
| Musashi | 68000 CPUコア（SIMハーネスの土台） | 利用者が `sim/musashi/` に配置します。確認時の版ピンは記録に残っていないため、ここでは示しません |
| run68x（kg68k氏） | Human68k CUIエミュレータ | v2.3.3で確認。fork版とは挙動が異なる場合があるため、本書の数値はkg68k版v2.3.3前提です |
| XM6 TypeG | X68000エミュレータ | version 3.38（2026/02/23、x64版）で確認。公式ページ http://retropc.net/pi/xm6/ から入手。ユーティリティはversion 2.06.02 |
| HAS／HLK | アセンブラ／リンカ。比較の物差し（oracle）としてのみ使用 | 同梱しません。再配布・リポジトリ収録はしません。生成の主経路ではありません |
| Human68k／IPL-ROM | XM6・run68xの実行環境 | Human68k version 3.02、IPL-ROMバージョン1.0で確認。シャープ無償公開分で、許諾条件は各ファイル同梱の文書に従います。ROM／ディスクイメージは同梱せず、利用者が用意してください |
| WindrvXM | XM6とホストフォルダの共有ドライバ | 同梱しません。入手先は本書では示さないため、利用者が用意してください |

CG-ROM／SCSI-ROMの代替ファイルは、実機から取り出すのが正式な方法です。
実機が無い環境ではXM6ユーティリティで合成できますが、精度は少し
落ちる旨の警告が出る仕様です
（[docs/reproduction/xm6-typeg.md](docs/reproduction/xm6-typeg.md)）。

## 自作部分のライセンスとLICENSEの範囲

- 自作部分（BASICプログラム、生成器、SIMハーネス、ドキュメント等）は
  MITライセンスです。LICENSEファイルは純粋なMIT文面のみで、
  範囲の注記はこのNOTICE.mdに置いています。
- MITの対象は自作部分だけです。EhBASIC本体（利用者が用意する原本と
  その生成物）および上記の第三者物には、それぞれの条件が適用され、
  MITの対象には含まれません。
- 整形.BAS等には、ラッパー定型DATAとトークン差9件の定数表が
  含まれます。これは自作＋借り物として明記している範囲で、
  Lee本体コードは含まれていません（詳細は
  [docs/design.md](docs/design.md)）。
