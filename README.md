# shitami（下見）

WebGL（CesiumJS）と Google Photorealistic 3D Tiles を使い、指定した空港の着陸進入（ファイナルアプローチ）視点を 3D で下見する単一 HTML アプリケーションです。

## 主な機能

- **単一 HTML ファイル (`index.html`)** で動作（ビルド不要）
- **OurAirports 公開 CSV** (`airports.csv`) をブラウザ側で取得・解析し、ICAO コード（例: `RJTT`, `OMDB`）から緯度・経度・標高・空港名を自動取得
- **3° グライドスロープ上の進入カメラ計算**
  - 空港中心から進入方位の反対方向 `(heading + 180) % 360` へ指定距離（1〜10 NM、デフォルト 3.0 NM = 5,556 m）手前にカメラを配置（WGS84 楕円体上の測地線計算）
  - カメラ高度（海抜 m）= `空港標高(m) + 距離(m) × tan(3°)`
  - 姿勢: `heading = 入力方位`, `pitch = -3.5°`, `roll = 0°`
  - 空港基準点にリングとピン・ラベルのマーカーを表示
- **遅延ロードと軽量設定**
  - 「進入視点で表示」を押すまで 3D Tiles および CSV を読み込まない
  - `Cesium3DTileset` の `maximumScreenSpaceError` を `24` に設定してタイル通信量を抑制
  - 表示後はマウスで自由に回転・ズーム・パンでき、「進入視点にリセット」でいつでも元の進入視点に戻せる
- **2 通りの 3D Tiles 接続方式に対応**
  - **Google Map Tiles API キー（直接）**: `https://tile.googleapis.com/v1/3dtiles/root.json?key=API_KEY`
  - **Cesium ion トークン**: Google Photorealistic 3D Tiles（Cesium ion Asset `2275207`）
  - 入力したキー／トークンはブラウザの `localStorage` に自動保存されます

## 使い方

### 1. 単体で開く

`index.html` をブラウザで直接開くか、任意の静的 HTTP サーバーで配信します。
画面右上の **「API設定」** から Google Map Tiles API キー または Cesium ion トークンを入力し、空港 ICAO コード・進入方位・距離を指定して **「進入視点で表示」** を押してください。

### 2. ローカル設定ファイルを使って起動する（任意）

ローカル環境で認証情報を自動読み込みしたい場合は、`config.example.json` を `config.local.json`（Git 管理対象外）にコピーしてトークン等を記入し、ローカルサーバー経由で起動します。

```powershell
Copy-Item config.example.json config.local.json
# config.local.json に cesium_ion_token または google_maps_api_key を記入
./start.ps1
```

> **注意**: `config.local.json` は `.gitignore` で除外されています。API キーやトークンをリポジトリへコミットしないでください。

## 操作方法

| 操作 | 動作 |
|---|---|
| 左ドラッグ | パン（平行移動） |
| ホイール / 右ドラッグ | ズーム |
| 中ドラッグ / Ctrl + ドラッグ | カメラ回転・チルト |
| 「進入視点にリセット」 | 元の 3° グライドスロープ上の進入視点へ復帰 |

## 公開前チェック

リポジトリを GitHub 等へ公開する前に、秘密情報や個人パスが混入していないか確認できます。

```powershell
python tools/check_public_tree.py
python tools/check_public_tree.py --history
```

## ライセンスと権利表記

アプリケーション本体のコードは **MIT License** です（[LICENSE](LICENSE)）。
CesiumJS、Google Photorealistic 3D Tiles、Cesium ion、OurAirports データの利用条件と帰属表示については [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を参照してください。
CesiumJS の画面下部クレジット表示（Google / Cesium の動的帰属表示）はそのまま維持しています。
