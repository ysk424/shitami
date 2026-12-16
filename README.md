# shitami（下見）

**[English](#english) | [日本語](#日本語)**

> **shitami** (*下見*, Japanese for "scouting / previewing in advance") is a single-HTML WebGL application using CesiumJS and Google Photorealistic 3D Tiles to preview final approach perspectives for any airport worldwide.

---

## English

### Features

- **Single self-contained HTML file (`index.html`)** — no build step required.
- **OurAirports lookup in the browser** — lazily fetches and parses the public OurAirports CSV (`airports.csv`) to resolve latitude, longitude, elevation, and airport name from an ICAO code (e.g., `RJTT`, `OMDB`).
- **3° glideslope camera calculation**
  - Positions the camera along the reciprocal bearing `(heading + 180) % 360` at the chosen distance (`1–10 NM`, default `3.0 NM = 5,556 m`) using the WGS84 Vincenty direct geodesic formula.
  - Camera altitude (m MSL) = `airport_elevation_m + distance_m × tan(3°)`.
  - Camera attitude: `heading = input_heading`, `pitch = -3.5°`, `roll = 0°`.
  - Displays a ring, vertical pin, and label marker at the airport reference point.
- **Lazy loading & low tile bandwidth**
  - Does not request 3D Tiles or OurAirports CSV until you click **Show Approach (`進入視点で表示`)**.
  - Sets `Cesium3DTileset.maximumScreenSpaceError = 24` to keep tile usage modest.
  - Supports free mouse pan / zoom / tilt after loading, plus a **Reset (`進入視点にリセット`)** button to return to the exact glideslope camera pose at any time.
- **Two 3D Tiles connection modes**
  - **Direct Google Map Tiles API Key**: `https://tile.googleapis.com/v1/3dtiles/root.json?key=API_KEY`
  - **Cesium ion Token**: Google Photorealistic 3D Tiles via Cesium ion Asset `2275207`
  - Credentials entered in the UI are saved automatically to browser `localStorage`.

### Usage

#### 1. Standalone (Open Directly)

Open `index.html` in a modern WebGL-capable browser (or serve it from any static HTTP server).
Click **API設定** (API Settings) in the top-right bar, enter either your Google Map Tiles API key or Cesium ion token, specify the ICAO code, approach heading, and distance, then click **進入視点で表示**.

#### 2. Local Launcher with Optional Local Config (PowerShell)

If you want to auto-load credentials locally without re-entering them, copy `config.example.json` to `config.local.json` (gitignored), fill in your token/key, and start the local server:

```powershell
Copy-Item config.example.json config.local.json
# Edit config.local.json and set cesium_ion_token or google_maps_api_key
./start.ps1
```

> **Note**: `config.local.json` is excluded via `.gitignore`. Never commit API keys or tokens to the repository.

### Controls

| Input | Action |
|---|---|
| Left drag | Pan |
| Mouse wheel / Right drag | Zoom |
| Middle drag / Ctrl + drag | Rotate / Tilt |
| `進入視点にリセット` button | Reset to the 3° glideslope viewpoint |

### Pre-Publish Audit

Before pushing changes publicly, verify that no secrets or local paths are tracked in the index or Git history:

```powershell
python tools/check_public_tree.py
python tools/check_public_tree.py --history
```

### License & Attribution

- Application source code is licensed under the **MIT License** ([LICENSE](LICENSE)).
- CesiumJS, Google Photorealistic 3D Tiles, Cesium ion, and OurAirports data are governed by their respective licenses and terms; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Cesium's on-screen dynamic attribution bar is preserved.

---

## 日本語

WebGL（CesiumJS）と Google Photorealistic 3D Tiles を使い、指定した空港の着陸進入（ファイナルアプローチ）視点を 3D で「下見」する単一 HTML アプリケーションです。

### 主な機能

- **単一 HTML ファイル (`index.html`)** で動作（ビルド不要）
- **OurAirports 公開 CSV** (`airports.csv`) をブラウザ側で取得・解析し、ICAO コード（例: `RJTT`, `OMDB`）から緯度・経度・標高・空港名を自動取得
- **3° グライドスロープ上の進入カメラ計算**
  - 空港中心から進入方位の反対方向 `(heading + 180) % 360` へ指定距離（1〜10 NM、デフォルト 3.0 NM = 5,556 m）手前にカメラを配置（WGS84 楕円体上の測地線計算）
  - カメラ高度（海抜 m）= `空港標高(m) + 距離(m) × tan(3°)`
  - 姿勢: `heading = 入力方位`, `pitch = -3.5°`, `roll = 0°`
  - 空港基準点にリング・ピン・ラベルのマーカーを表示
- **遅延ロードと軽量設定**
  - 「進入視点で表示」を押すまで 3D Tiles および CSV を読み込まない
  - `Cesium3DTileset` の `maximumScreenSpaceError` を `24` に設定してタイル通信量を抑制
  - 表示後はマウスで自由に回転・ズーム・パンでき、「進入視点にリセット」でいつでも元の進入視点に戻せる
- **2 通りの 3D Tiles 接続方式に対応**
  - **Google Map Tiles API キー（直接）**: `https://tile.googleapis.com/v1/3dtiles/root.json?key=API_KEY`
  - **Cesium ion トークン**: Google Photorealistic 3D Tiles（Cesium ion Asset `2275207`）
  - 入力したキー／トークンはブラウザの `localStorage` に自動保存されます

### 使い方

#### 1. 単体で開く

`index.html` をブラウザで直接開くか、任意の静的 HTTP サーバーで配信します。
画面右上の **「API設定」** から Google Map Tiles API キー または Cesium ion トークンを入力し、空港 ICAO コード・進入方位・距離を指定して **「進入視点で表示」** を押してください。

#### 2. ローカル設定ファイルを使って起動する（任意）

ローカル環境で認証情報を自動読み込みしたい場合は、`config.example.json` を `config.local.json`（Git 管理対象外）にコピーしてトークン等を記入し、ローカルサーバー経由で起動します。

```powershell
Copy-Item config.example.json config.local.json
# config.local.json に cesium_ion_token または google_maps_api_key を記入
./start.ps1
```

> **注意**: `config.local.json` は `.gitignore` で除外されています。API キーやトークンをリポジトリへコミットしないでください。

### 操作方法

| 操作 | 動作 |
|---|---|
| 左ドラッグ | パン（平行移動） |
| ホイール / 右ドラッグ | ズーム |
| 中ドラッグ / Ctrl + ドラッグ | カメラ回転・チルト |
| 「進入視点にリセット」 | 元の 3° グライドスロープ上の進入視点へ復帰 |

### 公開前チェック

リポジトリを GitHub 等へ公開する前に、秘密情報や個人パスが混入していないか確認できます。

```powershell
python tools/check_public_tree.py
python tools/check_public_tree.py --history
```

### ライセンスと権利表記

- アプリケーション本体のコードは **MIT License** です（[LICENSE](LICENSE)）。
- CesiumJS、Google Photorealistic 3D Tiles、Cesium ion、OurAirports データの利用条件と帰属表示については [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を参照してください。
- CesiumJS の画面下部クレジット表示（Google / Cesium の動的帰属表示）はそのまま維持しています。
