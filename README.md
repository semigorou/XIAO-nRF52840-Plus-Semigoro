# XIAO nRF52840 Plus - Semigorou

現在のファームウェアは **Rev O PCB / 3×6 + 親指キー + 左5方向スイッチ** 用です。旧revG UF2の4×6・エンコーダー構成とは異なります。

## 基板

[Rev OのGerber・接続表・画像](hardware/revO/README.md)。PCB自体の変更はありません。左右ともXIAOはB面、電源・RESETスイッチはF面。部品面をキャリアへ向けます。通常14端子に加えて必要な拡張端子、BAT+、RESETを接続してください。センサー給電用0Ω抵抗と1µF/10V/X7Rコンデンサーも必要です。

もともとnice!nano v2を搭載するPCBをベースに設計しています。日本国内での使用を想定し、XIAO nRF52840 Plusへ変更しています。組立後の無線適合をソフトウェアだけで保証するものではありません。

## キー構成と配線

[参照設定](https://github.com/semigorou/zmk-config-nicenanov2-GERBER-adapter_Y13-3-6)のキー配置・4レイヤー・49入力を採用しています。左は18+親指5+5方向5=28入力、右は18+親指3=21入力。

- R1〜R3：文字キー3行。R4：親指キー。**R5は未使用**。
- C1〜C6：D3、D0、D9、D10、D11、D12。
- R1〜R4：D1、D2、D4、D5。ダイオード方向はrow2col。
- 左5方向：上D6、下D8、左D13、右D17、中央D18。各接点はGNDへ閉じる方式。内部プルアップを使用。左下の予備端子D13/D17/D18と従来のエンコーダー端子D6/D8/GNDを使います。
- **エンコーダーは使いません**。以前のR5親指配線や4×6構成のままでは配置が一致しません。
- [配線表](docs/wiring.csv)はPCBの全接続点です。表の予備ネット名はPCB上の名前であり、本ファームウェアでは左D13/D17/D18を5方向入力へ割り当てています。

## トラックボール

右側PMW3610。SCLK=D8/P1.13、SDIO=D19/P1.07、CS=D13/P1.01、MOTION=D6/P1.11。MOSIとMISOは同一SDIO線です。[6端子の接続表](docs/trackball.csv)。

参照版のCPI1200、divisor4、180度回転、X反転、125Hz、smart algorithm、scroll tick70、レイヤー1スクロール、およびXY交換・スクロールのXY交換/X・Y反転を継承。snipe/automouseは参照版同様無効です。

## 書き込み

Actionsの **Build XIAO Plus Rev O 3x6 firmware** の成功した実行からfirmwareを取得します。

- 左：charybdis-xiao-plus-revO-3x6-left.uf2
- 右：charybdis-xiao-plus-revO-3x6-right-central.uf2
- settings-reset.uf2：ペアリング等を消去する専用ファイル。使った後は左右それぞれの通常UF2を書き込み直してください。

RESETを素早く2回押して表示されるUSBドライブへコピーします。右が親機で、PCへのUSB・Bluetooth接続も右です。左の通常動作はBLE子機です。nice!nano用UF2は使用しません。

## 電源・検証範囲

P0.13を無プル入力として約50mA充電を選択。D13/P1.01とは別です。電池は左右独立の単セル3.7V、満充電4.2V。電源OFFは電池＋の切断で、USB接続中の全電源OFFではありません。電池接続用B+とXIAO接続用BAT+はスイッチ経由です。

1100mAh電池を空に近い状態から約50mAで充電すると、充電ICの約10時間タイマー内に満充電できない懸念があります。電池保護・極性・許容充電電流・センサー電源電圧・発熱は実物で確認が必要です。センサーの物理的電源遮断回路はなく、nice!nano用EXT_POWERは無効。RF出力+8dBmの強制設定は移植していません。

GPIOとPCB接続表・キー変換・入力競合をCIで検証し、左右とsettings resetをビルドします。キー・ボール方向・無線・充電の実機動作は未検証です。既存ファイルの著作権・ライセンス表記を維持しています。
