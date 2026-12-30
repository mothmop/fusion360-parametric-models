# Filter Tray Mount (`FilterTray_Mount_Base_Tube.py`)

A parametric Autodesk Fusion 360 Python API script that generates a circular optical tube mount designed for a modular, sliding 49mm circular filter tray.

## Overview

This mount provides a stable 180 mm circular base plate with a centered optical tube (80 mm OD / 50 mm ID / 27 mm tall), a precision sliding slot positioned 2 mm above the base plate for a 7 mm-thick filter tray, and a top annular notch for mating with upper optical components.

## Key Dimensions

| Feature | Dimension | Notes |
| :--- | :--- | :--- |
| **Base Plate Diameter** | `180.0 mm` | Compatible with Prusa MINI / Bambu A1 mini beds |
| **Base Plate Thickness** | `2.5 mm` | Flat on `Z = 0` |
| **Tube Outer Diameter (OD)** | `80.0 mm` | Centered on base plate |
| **Tube Inner Diameter (ID)** | `50.0 mm` | Clear optical aperture through tube and base |
| **Tube Height** | `27.0 mm` | Measured above the top surface of the base plate |
| **Sliding Tray Slot** | `58.8 mm × 7.6 mm` | Sized for a `58.0 mm × 7.0 mm` tray with sliding clearance |
| **Slot Bottom Offset** | `2.0 mm` | Distance from top of base plate to bottom of slot |
| **Top Annular Notch** | `60.0 mm OD × 57.0 mm ID` | `3.0 mm` deep, cut into the top face of the tube |

## Editable User Parameters

All dimensions are exposed under **Modify > Change Parameters** in Fusion 360. Note that values in the Python script are defined in centimeters (`cm`) for the Fusion 360 API, while their UI display unit is set to millimeters (`mm`).

- `Base_Dia` (`180.0 mm`) – Outer diameter of the circular mount base.
- `Base_T` (`2.5 mm`) – Thickness of the circular mount base.
- `Tube_OD` (`80.0 mm`) – Outer diameter of the optical tube.
- `Tube_ID` (`50.0 mm`) – Inner optical aperture diameter.
- `Tube_H` (`27.0 mm`) – Height of the tube above the base plate.
- `Tray_Width` (`58.0 mm`) – Width of the 49mm filter stage tray.
- `Tray_Thickness` (`7.0 mm`) – Updated thickness of the filter stage tray.
- `Slot_Clear_W` (`0.8 mm`) – Total width clearance for smooth sliding.
- `Slot_Clear_H` (`0.6 mm`) – Total vertical clearance for smooth sliding.
- `Slot_Bottom_Gap` (`2.0 mm`) – Distance from top of base plate to bottom of slot.
- `Notch_OD` (`60.0 mm`) – Outer diameter of the top annular notch.
- `Notch_ID` (`57.0 mm`) – Inner diameter of the top annular notch.
- `Notch_Depth` (`3.0 mm`) – Depth of the top annular notch.

## How to Run in Fusion 360

1. Open a **new empty design** (**File > New Design**).
2. Press **Shift + S** (or go to **Utilities > Add-Ins > Scripts and Add-Ins**).
3. Click the **+** icon next to **My Scripts** and add the folder containing `FilterTray_Mount_Base_Tube.py` (if not already added).
4. Select `FilterTray_Mount_Base_Tube` and click **Run**.

> **Tip:** To tweak clearances or heights without re-running the script, open **Modify > Change Parameters** in the generated design and edit the values directly. Always run the script in a fresh design tab when verifying code updates for version control.

## Related Scripts

- **`FilterStage_2x49mm_Extendable.py`** – Ensure `Stage_Thickness` is set to `7.0 mm` (`0.70 cm`) to match the updated `Tray_Thickness` parameter of this mount.

## 3D Printing Recommendations

- **Orientation:** Print flat on the `180 mm` base plate (`Z = 0` down).
- **Supports:** Enable **tree supports** or **snug supports** inside the `58.8 mm × 7.6 mm` sliding tray slot to prevent ceiling sag and ensure smooth tray insertion.
- **Perimeters / Walls:** 3–4 wall loops recommended for rigidity around the tube walls and annular notch.
- **Bed Compatibility:** Fits cleanly on a `180 mm × 180 mm` build plate (Prusa MINI / MINI+, Bambu Lab A1 mini).