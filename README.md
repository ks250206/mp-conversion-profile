# mp-conversion-profile

Materials Project の entries から、conversion electrode の電位プロファイルと固相体積変化を計算するCLIです。

`pymatgen.apps.battery.conversion_battery.ConversionElectrode` を使い、指定した開始組成と作動イオンについて以下を出力します。

- stepごとの電位
- charge/discharge側の反応式
- 各stepの固相体積とstep内体積変化率
- 平均電位、電位範囲、容量、初期体積基準の最小/最大変化率
- CSV、JSON、電位プロファイルPNG、体積膨張率PNG

## Setup

Python 3.14 以上と `uv` を使います。

```sh
uv sync
```

Materials Project API key は `MP_API_KEY` として渡します。

```sh
export MP_API_KEY="your-api-key"
```

CLI引数で直接渡すこともできます。

```sh
uv run mp-conversion-profile Li3PS4 --api-key "your-api-key"
```

## Usage

Li3PS4 の R2SCAN conversion profile を計算し、CSV、JSON、PNGを保存する例です。

```sh
uv run mp-conversion-profile Li3PS4 \
  --thermo-type R2SCAN \
  --csv out/li3ps4_r2scan_profile.csv \
  --json out/li3ps4_r2scan_profile.json \
  --plot out/li3ps4_r2scan_profile.png \
  --volume-plot out/li3ps4_r2scan_volume_expansion.png
```

モジュールとしても実行できます。

```sh
uv run python -m mp_conversion_profile Li3PS4
```

薄いスクリプト入口として `main.py` も残しています。

```sh
uv run python main.py Li3PS4
```

## Options

```sh
uv run mp-conversion-profile --help
```

主なオプション:

- `formula`: 開始組成。省略時は `BiCl3`
- `--working-ion`: 作動イオン。省略時は `Li`
- `--thermo-type`: Materials Project の thermo_type。`R2SCAN`, `GGA_GGA+U_R2SCAN`, `GGA_GGA+U` から選択
- `--strict-stable-start`: 開始組成がhull上で安定でない場合に停止する
- `--api-key`: Materials Project API key。未指定なら `MP_API_KEY` を使用
- `--csv`: stepごとの結果をCSV保存
- `--json`: summaryとstepsをJSON保存
- `--plot`: 電位プロファイルをPNG保存
- `--volume-plot`: 固相体積膨張率プロファイルをPNG保存

## Test

pytest と coverage は dev dependency に入っています。

```sh
uv run pytest
```

カバレッジは `mp_conversion_profile` を対象にし、80%以上を必須にしています。

## Output

CSVにはstepごとに以下の列を出力します。

- `step`
- `x_charge`, `x_discharge`, `delta_x_working_ion`
- `voltage_V`
- `reaction`
- `charge_entries`, `discharge_entries`
- `vol_charge_A3_per_framework`
- `vol_discharge_A3_per_framework`
- `step_volume_change_percent`

`step_volume_change_percent` は累積膨張率ではなく、そのstepの始状態から終状態への局所的な固相体積変化率です。

JSONは `summary` と `steps` の2階層です。`summary` には平均電位、電位範囲、容量、体積変化指標などが入ります。

主な体積変化指標:

- `step_volume_change_percent`: 各step内の始状態から終状態への体積変化率
- `initial_volume_change_min_percent`: 経路上の固相体積変化率の最小値。初期固相体積基準
- `initial_volume_change_max_percent`: 経路上の固相体積変化率の最大値。初期固相体積基準
- `max_delta_volume_percent`: pymatgen の `max_delta_volume` に対応する経路上の最大体積/最小体積 - 1

PNGは2種類保存できます。

- `--plot`: xに対する電位プロファイル
- `--volume-plot`: 初期固相体積からの膨張率プロファイル

## Notes

- `charge -> discharge` は作動イオン挿入方向として扱います。
- 体積は作動イオン金属を除く固相体積です。
- 電位プロットの縦軸は作動イオンの代表的な正の酸化数を使い、`Li/Li+`, `Mg/Mg2+`, `Al/Al3+` のように表示します。
- `--strict-stable-start` を指定しない場合、開始組成がhull上で安定でなくても `allow_unstable=True` として計算します。
- `out/` は計算結果の保存先として使えます。リポジトリでは一律ignoreしていません。

## License

MIT ks250206 2026
