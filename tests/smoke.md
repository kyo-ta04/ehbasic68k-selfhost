# スモーク確認手順と期待値

生成したEhBASIC（EHBASIC.X／EMUCボード版バイナリ）の最小確認です。
確認はエミュレータ上で、実機確認ではありません。
生成物のサイズ／ハッシュ照合は [docs/pins.md](../docs/pins.md) を
先に行ってください（EHBASIC.X 14,016B、ボード版13,774B）。

## 共通

起動直後のバナーが次であること。

```
260628 Bytes free
Enhanced 68k BASIC Version 3.52
```

バージョン表記が3.54の場合は、Lee 3.52原本からの生成物では
ありません（流通する3.54はJeff Tranter氏の改訂です）。

```
PRINT 2+3
 5
```

## RAMBASE

```
PRINT HEX$(RAMBASE)
```

- EMUCボード版（SIM確認）: `8400`
  （RAM_ADDR $8000＋RAM_BASE $400）
- X68K版: ロードアドレス依存の値になります。絶対値では
  判定しないでください。実測例はrun68で `2BBB2`、
  XM6 TypeGで `77262` です。`400` が出る場合は、
  `LEA RAM_BASE(A3),A0` の `(A3)` が欠けた旧版の欠陥版です。

## LOAD（ボード版のみ）

ボード版ではLOADはスタブです。次が期待表示です。

```
LOAD
Function call Error
```

## ASCIIART

`tests/asciiart.bas` を投入して実行し、25行の絵が出力されること。
出力は環境によらず同じ形になります（run68／XM6 TypeG／ボード版SIMで
確認済み）。run68での実測では、絵25行のCRC32は `0D6D8795` で
ゴールデンと一致しました。1周の所要時間はrun68（VM上）で
約2.27秒です（機械依存）。

投入時の注意: BASICプログラムをstdinからプリロードする場合は
改行CRLF必須です（LFのみでは行が確定しません）。

## 終了（X68K版）

XM6 TypeGではCtrl+ZでHuman68kのプロンプトへ復帰します
（入力ラッパーが$1AでDOS終了コールへ飛ぶ作りです）。
