# 検証の到達範囲（環境×項目）

確認済みと未確認・未実施の一覧です。確認環境はすべて
エミュレータ（Musashi SIM／run68／run68x／XM6 TypeG）であり、
実機Human68k確認ではありません。

## 確認済み

| 項目 | 環境 | 結果 |
|---|---|---|
| ASMX.BAS生成物＝HAS/HLK版 | Musashi SIM＋cmp/md5/sha256 | 差0バイト、14,016B |
| 段階2（`.S`明示なし入力）でゴールデン一致 | Musashi SIM | 差0バイト、6歩収束 |
| 生成物の起動・PRINT・ASCIIART・RAMBASE | run68 | PASS（RAMBASE `2BBB2`） |
| Human上自己生成（生成物＝ホスト自身） | run68 | 9分15秒、差0 |
| Human上自己生成の再現 | run68x（Windows） | 10分13秒、fc /b差なし |
| 生成物の起動・PRINT・RAMBASE・ASCIIART・Ctrl+Z | XM6 TypeG（Windows） | PASS（RAMBASE `77262`、ロードアドレス依存） |
| 整形.BAS出力＝整形出力ゴールデン | run68 | 約89秒、差0バイト（86,681B／5,653行） |
| 整形.BAS SIM版出力＝整形出力ゴールデン | Musashi SIM | 38.30Gサイクル／79秒、差0 |
| 整形.BAS再現 | run68x（Windows） | 5,653行、完了表示を確認 |
| ボード版整形（SEIKEI-BOARD.BAS）出力 | Musashi SIM | 35.65Gサイクル／68秒、84,802B／5,522行、PC側試作とcmp完全一致 |
| ASM.BASボード生成 | Musashi SIM | 156.33Gサイクル／約35分、13,774B |
| ボード版生成物の起動・PRINT・RAMBASE・ASCIIART・LOAD表示 | Musashi SIM | PASS（RAMBASE `8400`、LOADはFunction call Error） |
| 現存確認できるLee genuine最新＝3.52、流通する3.54はJeff改訂（Lee 3.53配布表記は2013年に実在、zip現存未確認） | リポジトリ履歴＋公式zip照合＋Wayback | 実測（3.53 zipは未確認） |
| run68実効速度 | run68 | 約287M 68Kサイクル/秒（ASCIIART 1周2.27秒から換算） |

## 未確認・未実施

| 項目 | 状態 |
|---|---|
| 実機Human68kでの動作 | 未確認（実機なし。run68/run68x/XM6はエミュレータ） |
| ボード版のファームウェア焼き込みと実機スモーク | 未実施（SIM確認まで） |
| EMUCボード実機での整形＋自己生成 | 未実施 |
| XM6上での整形・自己生成実行 | 未実施（起動確認のみ） |
| 整形→ASMX通し実行 | 未実施（入力が同一バイト列のため、判断により省略） |
| SIM通し実行 | 未実施（部品ごとのバイト一致で足りるため、判断により省略） |
| EASy68k自体でのLee原本アセンブル | 未実施 |
| ASCIIART 1周651.8Mサイクルの3.52版での厳密値 | 未検証（3.54版実測からの流用） |
| Windows環境での整形所要時間 | 未計測 |
| カーネル内蔵版のゴールデン | 未着手（ゴールデンが変わる別段） |
| MEZ68008／MEZ68030向け3.52化 | 棚上げ・未対応 |
