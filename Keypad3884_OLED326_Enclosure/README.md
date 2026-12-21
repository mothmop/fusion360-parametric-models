# Keypad3844_OLED326_Enclosure

A parametric, two-piece 3D-printable enclosure generated via the Autodesk Fusion 360 Python API. Designed to house:

* **Adafruit 3844:** 4x4 Matrix Keypad
* **Adafruit 326:** Monochrome 0.96" 128x64 OLED Graphic Display (STEMMA QT / Qwiic)

Because the script builds both parts as separate bodies directly inside `rootComponent`, it works in both standard Assembly and single-part **Part Design** Fusion 360 documents.

---

## Included Bodies

1. **`Keypad_OLED_Front_Bezel`** — The main outer shell with a cutout for the 4x4 matrix keypad, a viewing window for the 0.96" OLED, internal M2 standoffs for the display PCB, and 4 corner screw bosses.
2. **`Keypad_OLED_Rear_Backplate`** — A matching flat rear cover with 4 M3 clearance holes and a bottom-rear slot for routing the keypad ribbon and STEMMA QT cables.

---

## How to Generate the Model in Fusion 360

1. Open Autodesk Fusion 360 and start a **new empty design** (`File > New Design`).
2. Press **Shift + S** (or go to **Utilities > Add-Ins > Scripts and Add-Ins**).
3. Click the green **+** icon next to *My Scripts*, choose **Python**, name it `Keypad3844_OLED326_Enclosure`, and click **Create**.
4. Select the script in the list, click **Edit**, replace the template code with `Keypad3844_OLED326_Enclosure.py` from this folder, and save.
5. Return to Fusion 360 and click **Run**.

---

## Editable User Parameters

After running the script, open **Modify > Change Parameters** to adjust clearances or dimensions without rebuilding the model:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `Enclosure_W` | `90 mm` | Outer width of enclosure |
| `Enclosure_H` | `138 mm` | Outer height/length of enclosure |
| `Enclosure_D` | `22 mm` | Depth of main front shell |
| `Wall_T` | `2.4 mm` | Enclosure wall thickness |
| `Face_T` | `2.2 mm` | Front faceplate thickness |
| `Back_T` | `2.2 mm` | Rear backplate thickness |
| `Corner_R` | `4.0 mm` | Outer corner fillet radius |
| `Keypad_Cut_W` | `69.5 mm` | Adafruit 3844 keypad cutout width |
| `Keypad_Cut_H` | `77.5 mm` | Adafruit 3844 keypad cutout height |
| `OLED_Win_W` | `24.5 mm` | OLED active viewing window width |
| `OLED_Win_H` | `13.5 mm` | OLED active viewing window height |
| `OLED_Standoff_H` | `4.5 mm` | Height of internal M2 standoffs for the OLED |
| `Cable_Slot_W` | `16.0 mm` | Rear cable exit slot width |
| `Cable_Slot_H` | `6.0 mm` | Rear cable exit slot height |
| `Screw_Hole_Dia` | `3.2 mm` | Corner backplate screw hole diameter (M3) |

*Tip: Measure your exact components with calipers before printing, especially the keypad cutout clearance.*

---

## Exporting & 3D Printing

### Export to STL / 3MF
1. Expand the **Bodies** folder in the left-hand Fusion 360 Browser tree.
2. Right-click **`Keypad_OLED_Front_Bezel`** → **Save As Mesh** (Binary STL or 3MF, Millimeters, High refinement).
3. Repeat for **`Keypad_OLED_Rear_Backplate`**.

### Recommended Print Settings
* **Orientation (No Supports Needed):**
  * **`Keypad_OLED_Front_Bezel`:** Print **face-down** (`Z=0` flat on the build plate) for a smooth front finish and clean internal standoffs/bosses.
  * **`Keypad_OLED_Rear_Backplate`:** Print flat on the build plate.
* **Layer Height:** `0.2 mm`
* **Infill:** `15–20%`
* **Material:** PLA or PETG

---

## Hardware & Assembly
* **4× M2 × 6 mm screws** — Mount the Adafruit 326 OLED to the 4 internal M2 standoffs.
* **4× M3 × 10 mm screws** — Secure the rear backplate into the 4 corner bosses.
* Route the Adafruit 3844 keypad ribbon cable and STEMMA QT cable out through the rear slot near the bottom edge of the backplate.