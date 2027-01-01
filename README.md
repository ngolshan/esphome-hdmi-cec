# ESPHome HDMI-CEC controller

A small box that sits inline on a TV's HDMI cable and lets Home Assistant turn the TV on and off and switch straight to any input over HDMI-CEC. It uses a Seeed XIAO ESP32-C6, an HDMI breakout board and ESPHome's built-in `hdmi_cec` component.

<img src="images/case.png" width="420" alt="The assembled case">

In Home Assistant you get:

- **TV Power**: switch, showing the state the TV reports
- **TV HDMI 1 to 4**: one button per input
- **TV Source**: the input currently showing
- **`send`**: an action that sends any CEC message

All CEC traffic on the cable is written to the ESPHome log.

Used with a Samsung S95C, on its ARC cable. Other TVs may respond differently. The S95C can ignore **TV Power** off if its input was last changed some other way than with this board's buttons.

To make a Bazzite PC and the TV turn each other on and off, see [bazzite-hdmi-cec](https://github.com/ngolshan/bazzite-hdmi-cec).

## Parts

- Seeed XIAO ESP32-C6
- HDMI-A male to female breakout board, about 28 × 30 mm, with 20 through-holes (mine is marked `191768A_Y1072`)
- Two short wires, 30 AWG is enough
- 4 × M2.5×8 socket head screws and 4 × M2.5×4 heat-set inserts (CNC Kitchen)
- USB-C power

## Wiring

<img src="images/wiring.svg" width="420" alt="HDMI hole 13 to D10, HDMI hole 17 to GND">

Leave HDMI hole 18 (5 V) unconnected.

## Firmware

Needs ESPHome 2026.12.0 or newer.

1. Copy `secrets.yaml.example` to `secrets.yaml` and fill it in.
2. Connect the XIAO by USB and run `esphome run hdmi-cec.yaml`. Later updates go over Wi-Fi.
3. Add the device in Home Assistant with the encryption key from `secrets.yaml`.

The CEC address is `0xB`. Change `cec_address` if another device on your TV uses it.

## Case

<img src="images/exploded.png" width="360" alt="Exploded view of the case">

31 × 42 × 18 mm. Print `case/print/base.stl` and `cover.stl` as they are oriented, with 0.2 mm layers and no supports.

To assemble, press the inserts into the base. Slide the XIAO in at an angle with its components facing down, rear edge under the lip first, then lower the USB end. Lay the breakout on top and screw the cover on.

| File | What it is |
|---|---|
| `case/print/` | Printable parts, STL and STEP |
| `case/hdmi_cec_case.step`, `.FCStd` | Full assembly |
| `case/cad/build.py` | Source: a Python script for FreeCAD, dimensions at the top |

`bash case/cad/run_all.sh` rebuilds the parts, checks the fit and renders the pictures. It expects FreeCAD 26.3 in its default Windows folder; set `FREECAD_PYTHON` for another location. It also needs `XIAO-ESP32S3 v2.step` from [Seeed's 3D model download](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-3d_model.zip), saved as `case/reference/XIAO-ESP32S3_v2.step`. The S3 and C6 boards share the same outline.

## License

MIT, except the XIAO board model in the assembly files, which is Seeed's.
