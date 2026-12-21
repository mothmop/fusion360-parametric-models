# 60-NeoPixel Ring Holder (Parametric Fusion 360 Model)

A parametric, two-piece 3D-printable enclosure for a **60-NeoPixel LED ring** made from four 15-LED quarter-circle PCBs (WS2812 / SK6812). Designed via a native Autodesk Fusion 360 Python API script so all dimensions remain fully editable in Fusion 360's timeline and parameter table.

## Design Features

* **Two-Piece Drop-In Assembly:**
  * **`NeoPixel60_Base_Tray`:** An open-top U-channel tray that lets you drop rigid quarter-circle PCBs straight in from above without flexing or binding.
  * **`NeoPixel60_LED_Bezel`:** A separate press-fit top cover ring with inner and outer friction skirts that grip the base walls and clamp the PCBs flat.
* **60 Individual LED Windows (No Diffuser):** The top bezel features 60 precision cutouts (15 per quarter at $6^\circ$ spacing) sized for 5050 SMD LEDs so light output remains bright and unobstructed.
* **Quarter-Joint Solder Relief Pockets:** Notches in both the base walls and underside of the bezel at $0^\circ$, $90^\circ$, $180^\circ$, and $270^\circ$ provide clearance for solder bridges and jumper wires between the four PCB segments.
* **Single Input Wire Feed-Through:** A $4.5\text{ mm}$ rear pass-through hole at $0^\circ$ routes `5V`, `GND`, and `DIN` leads cleanly out the back.
* **4 External Mounting Tabs:** Positioned at $45^\circ$, $135^\circ$, $225^\circ$, and $315^\circ$ (offset from the solder joints) with $3.4\text{ mm}$ holes sized for **M3 screws**.

---

## Default Parametric Dimensions

All values are exposed under **Modify > Change Parameters** in Fusion 360 and can be adjusted after running the script:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `Ring_OD` | `158.0 mm` | Outer diameter of the 60-NeoPixel PCB ring |
| `Ring_ID` | `144.0 mm` | Inner diameter of the 60-NeoPixel PCB ring |
| `Tolerance` | `0.30 mm` | Radial clearance per side for PCB fitment |
| `Snap_Gap` | `0.15 mm` | Press-fit clearance between base walls and bezel skirts |
| `Wall_Thickness` | `1.60 mm` | Side wall thickness of the base tray |
| `Bezel_Wall` | `1.40 mm` | Outer/inner snap-skirt wall thickness on the top bezel |
| `Base_Thickness` | `1.80 mm` | Bottom floor thickness of the base tray |
| `PCB_Thickness` | `1.70 mm` | FR4 PCB substrate thickness |
| `Bezel_Top_Thickness` | `1.40 mm` | Top face thickness of the LED bezel |
| `LED_Window` | `5.60 mm` | Square cutout width for each 5050 SMD LED |
| `Mount_Hole_Dia` | `3.40 mm` | Mounting tab screw hole diameter (M3 clearance) |

---

## How to Generate the Model in Fusion 360

1. Open Autodesk Fusion 360 and start a **New Design** (`Ctrl + N` / `Cmd + N`).
2. Open the **Scripts and Add-Ins** dialog by pressing **`Shift + S`** (or via **Utilities > Add-Ins > Scripts and Add-Ins**).
3. Click the green **`+`** icon next to **My Scripts**, select **Python**, name it `NeoPixel60_Holder`, and click **Create**.
4. Select `NeoPixel60_Holder` in the list and click **Edit** to open the script in your code editor.
5. Replace the template code with the Python script below and save the file (`Ctrl + S` / `Cmd + S`).
6. Return to Fusion 360 and click **Run**.

---

## Exporting & 3D Printing Instructions

### Exporting STLs
1. Expand the **Bodies** folder in the left-hand Fusion 360 Browser panel.
2. Right-click **`NeoPixel60_Base_Tray`** $\rightarrow$ **Save As Mesh** $\rightarrow$ select **STL (Binary)** or **3MF** (Units: `Millimeter`, Refinement: `High`).
3. Repeat for **`NeoPixel60_LED_Bezel`**.

### Slicer & Print Settings (Support-Free)
* **Material:** Opaque black or dark gray PLA/PETG (prevents light bleed between segments).
* **Layer Height:** `0.16 mm` – `0.20 mm`
* **Infill:** `20%`
* **Supports:** **None required** when oriented properly:
  * Print **`NeoPixel60_Base_Tray`** right-side-up (flat bottom on the build plate).
  * Flip **`NeoPixel60_LED_Bezel`** **upside-down** ($180^\circ$ around X or Y) so its flat top face sits directly on the build plate.

### Assembly
1. Drop the four 15-LED quarter-ring PCBs into the open channel of `NeoPixel60_Base_Tray`.
2. Route your `5V`, `GND`, and `DIN` input wires through the $0^\circ$ feed-through hole.
3. Solder the pads across the four quarter-ring seams inside the wall relief pockets.
4. Align the bezel's underside solder pockets with the four PCB joints and press `NeoPixel60_LED_Bezel` straight down onto the base tray until flush.

---

## Fusion 360 Python Script (`NeoPixel60_Holder.py`)

```python
import adsk.core, adsk.fusion, adsk.cam, traceback, math

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        
        if not design:
            ui.messageBox('Please switch to the Design workspace before running this script.')
            return

        # 1. Editable User Parameters (Values in cm for Fusion API)
        userParams = design.userParameters
        params = [
            ("Ring_OD", 15.80, "mm", "Outer diameter of the 60-NeoPixel PCB"),
            ("Ring_ID", 14.40, "mm", "Inner diameter of the 60-NeoPixel PCB"),
            ("Tolerance", 0.03, "mm", "3D printer radial clearance for PCB"),
            ("Snap_Gap", 0.015, "mm", "Press-fit clearance between base and bezel"),
            ("Wall_Thickness", 0.16, "mm", "Base side wall thickness"),
            ("Bezel_Wall", 0.14, "mm", "Outer snap-skirt wall thickness of top bezel"),
            ("Base_Thickness", 0.18, "mm", "Bottom floor thickness"),
            ("PCB_Thickness", 0.17, "mm", "Thickness of FR4 PCB alone"),
            ("Bezel_Top_Thickness", 0.14, "mm", "Thickness of top bezel face around LEDs"),
            ("LED_Window", 0.56, "mm", "Square cutout size for each 5050 SMD LED"),
            ("Mount_Hole_Dia", 0.34, "mm", "Mounting tab screw hole diameter (M3 = 3.4mm)")
        ]

        for name, val, unit, comment in params:
            if not userParams.itemByName(name):
                valInput = adsk.core.ValueInput.createByReal(val)
                userParams.add(name, valInput, unit, comment)

        rootComp = design.rootComponent
        xyPlane = rootComp.xYConstructionPlane
        origin = adsk.core.Point3D.create(0, 0, 0)
        pt_text = adsk.core.Point3D.create(5, 5, 0)

        sketches = rootComp.sketches
        extrudes = rootComp.features.extrudeFeatures
        circPatterns = rootComp.features.circularPatternFeatures
        zAxis = rootComp.zConstructionAxis

        # ==========================================================
        # PART 1: OPEN-TOP BASE TRAY (DROP-IN PCB CHANNEL)
        # ==========================================================
        baseSketch = sketches.add(xyPlane)
        baseSketch.name = "Base_Tray_Sketch"
        circles = baseSketch.sketchCurves.sketchCircles

        c_outer_wall = circles.addByCenterRadius(origin, 8.2)
        c_outer_chan = circles.addByCenterRadius(origin, 7.9)
        c_inner_chan = circles.addByCenterRadius(origin, 7.2)
        c_inner_wall = circles.addByCenterRadius(origin, 6.9)

        dims = baseSketch.sketchDimensions
        dims.addDiameterDimension(c_outer_chan, pt_text).parameter.expression = "Ring_OD + (Tolerance * 2)"
        dims.addDiameterDimension(c_outer_wall, pt_text).parameter.expression = "Ring_OD + (Tolerance * 2) + (Wall_Thickness * 2)"
        dims.addDiameterDimension(c_inner_chan, pt_text).parameter.expression = "Ring_ID - (Tolerance * 2)"
        dims.addDiameterDimension(c_inner_wall, pt_text).parameter.expression = "Ring_ID - (Tolerance * 2) - (Wall_Thickness * 2)"

        sorted_profs = sorted(
            [baseSketch.profiles.item(i) for i in range(baseSketch.profiles.count)],
            key=lambda p: p.boundingBox.maxPoint.x
        )

        # Extrude Floor (Profiles 1, 2, 3)
        floorCol = adsk.core.ObjectCollection.create()
        floorCol.add(sorted_profs[1])
        floorCol.add(sorted_profs[2])
        floorCol.add(sorted_profs[3])

        floorInput = extrudes.createInput(floorCol, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        floorInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Base_Thickness"))
        floorExt = extrudes.add(floorInput)
        baseBody = floorExt.bodies.item(0)
        baseBody.name = "NeoPixel60_Base_Tray"

        # Extrude Open Side Walls (Height = PCB + Bezel Top so top sits flush)
        wallCol = adsk.core.ObjectCollection.create()
        wallCol.add(sorted_profs[1])
        wallCol.add(sorted_profs[3])

        wallInput = extrudes.createInput(wallCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        wallInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Base_Thickness + PCB_Thickness + Bezel_Top_Thickness"))
        wallInput.participantBodies = [baseBody]
        extrudes.add(wallInput)

        # ==========================================================
        # SOLDERING CLEARANCE SLOTS IN BASE WALLS (4 QUARTER JOINTS)
        # ==========================================================
        solderSketch = sketches.add(xyPlane)
        solderSketch.name = "Base_Solder_Relief_Sketch"
        sLines = solderSketch.sketchCurves.sketchLines

        # Cuts notches across the channel walls at 0°, 90°, 180°, 270° for inter-quarter solder joints
        sLines.addTwoPointRectangle(
            adsk.core.Point3D.create(6.6, -0.35, 0),
            adsk.core.Point3D.create(8.5, 0.35, 0)
        )

        solderCutInput = extrudes.createInput(solderSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        solderCutInput.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByString("Base_Thickness * 0.5"))
        solderCutInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Base_Thickness + PCB_Thickness + Bezel_Top_Thickness + 0.1"))
        solderCutInput.participantBodies = [baseBody]
        solderCut = extrudes.add(solderCutInput)

        solderPatEntities = adsk.core.ObjectCollection.create()
        solderPatEntities.add(solderCut)
        solderPatInput = circPatterns.createInput(solderPatEntities, zAxis)
        solderPatInput.quantity = adsk.core.ValueInput.createByReal(4)
        solderPatInput.totalAngle = adsk.core.ValueInput.createByString('360 deg')
        circPatterns.add(solderPatInput)

        # ==========================================================
        # SINGLE INPUT WIRE FEED-THROUGH (0° ONLY)
        # ==========================================================
        wireSketch = sketches.add(xyPlane)
        wireSketch.name = "Input_Wire_Feedthrough_Sketch"
        wCircles = wireSketch.sketchCurves.sketchCircles
        wc = wCircles.addByCenterRadius(adsk.core.Point3D.create(7.55, 0, 0), 0.225) # 4.5mm hole

        wRadDim = wireSketch.sketchDimensions.addDistanceDimension(
            wireSketch.originPoint, wc.centerSketchPoint,
            adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation,
            adsk.core.Point3D.create(3, -1, 0)
        )
        wRadDim.parameter.expression = "(Ring_OD + Ring_ID) / 4"

        wireCutInput = extrudes.createInput(wireSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        wireCutInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Base_Thickness + 0.1"))
        wireCutInput.participantBodies = [baseBody]
        extrudes.add(wireCutInput)

        # ==========================================================
        # FOUR EXTERNAL MOUNTING TABS ON BASE (45°, 135°, 225°, 315°)
        # ==========================================================
        tabSketch = sketches.add(xyPlane)
        tabSketch.name = "Mounting_Tabs_Sketch"
        tCircles = tabSketch.sketchCurves.sketchCircles
        tLines = tabSketch.sketchCurves.sketchLines

        tab_angle = math.radians(45.0)
        r_tab_center = 8.65
        tx = r_tab_center * math.cos(tab_angle)
        ty = r_tab_center * math.sin(tab_angle)

        tCircles.addByCenterRadius(adsk.core.Point3D.create(tx, ty, 0), 0.45)
        c_screw = tCircles.addByCenterRadius(adsk.core.Point3D.create(tx, ty, 0), 0.17)

        dx = 0.45 * math.sin(tab_angle)
        dy = 0.45 * math.cos(tab_angle)
        r_inner_anchor = 7.95
        ax = r_inner_anchor * math.cos(tab_angle)
        ay = r_inner_anchor * math.sin(tab_angle)

        p1 = adsk.core.Point3D.create(ax - dx, ay + dy, 0)
        p2 = adsk.core.Point3D.create(ax + dx, ay - dy, 0)
        p3 = adsk.core.Point3D.create(tx + dx, ty - dy, 0)
        p4 = adsk.core.Point3D.create(tx - dx, ty + dy, 0)
        tLines.addByTwoPoints(p1, p2)
        tLines.addByTwoPoints(p2, p3)
        tLines.addByTwoPoints(p3, p4)
        tLines.addByTwoPoints(p4, p1)

        sd = tabSketch.sketchDimensions.addDiameterDimension(c_screw, pt_text)
        sd.parameter.expression = "Mount_Hole_Dia"

        tabCol = adsk.core.ObjectCollection.create()
        for i in range(tabSketch.profiles.count):
            prof = tabSketch.profiles.item(i)
            if prof.areaProperties().area > 0.12:
                tabCol.add(prof)

        tabExtInput = extrudes.createInput(tabCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        tabExtInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Base_Thickness + 0.12"))
        tabExtInput.participantBodies = [baseBody]
        tabExt = extrudes.add(tabExtInput)

        tabPatEntities = adsk.core.ObjectCollection.create()
        tabPatEntities.add(tabExt)
        tabPatInput = circPatterns.createInput(tabPatEntities, zAxis)
        tabPatInput.quantity = adsk.core.ValueInput.createByReal(4)
        tabPatInput.totalAngle = adsk.core.ValueInput.createByString('360 deg')
        circPatterns.add(tabPatInput)

        # ==========================================================
        # PART 2: SEPARATE PRESS-FIT LED RETENTION BEZEL (60 WINDOWS)
        # ==========================================================
        planes = rootComp.constructionPlanes
        pcbTopPlaneInput = planes.createInput()
        pcbTopPlaneInput.setByOffset(xyPlane, adsk.core.ValueInput.createByString("Base_Thickness + PCB_Thickness"))
        pcbTopPlane = planes.add(pcbTopPlaneInput)

        bezelSketch = sketches.add(pcbTopPlane)
        bezelSketch.name = "Bezel_Cover_Sketch"
        bCircles = bezelSketch.sketchCurves.sketchCircles

        # Concentric circles for Bezel Top Face + Outer/Inner Snap Skirts
        bc_skirt_outer = bCircles.addByCenterRadius(origin, 8.35)
        bc_base_outer  = bCircles.addByCenterRadius(origin, 8.20)
        bc_pcb_outer   = bCircles.addByCenterRadius(origin, 7.90)
        bc_pcb_inner   = bCircles.addByCenterRadius(origin, 7.20)
        bc_base_inner  = bCircles.addByCenterRadius(origin, 6.90)
        bc_skirt_inner = bCircles.addByCenterRadius(origin, 6.75)

        bDims = bezelSketch.sketchDimensions
        bDims.addDiameterDimension(bc_pcb_outer, pt_text).parameter.expression = "Ring_OD + (Tolerance * 2) - (Snap_Gap * 2)"
        bDims.addDiameterDimension(bc_base_outer, pt_text).parameter.expression = "Ring_OD + (Tolerance * 2) + (Wall_Thickness * 2) + (Snap_Gap * 2)"
        bDims.addDiameterDimension(bc_skirt_outer, pt_text).parameter.expression = "Ring_OD + (Tolerance * 2) + (Wall_Thickness * 2) + (Snap_Gap * 2) + (Bezel_Wall * 2)"
        
        bDims.addDiameterDimension(bc_pcb_inner, pt_text).parameter.expression = "Ring_ID - (Tolerance * 2) + (Snap_Gap * 2)"
        bDims.addDiameterDimension(bc_base_inner, pt_text).parameter.expression = "Ring_ID - (Tolerance * 2) - (Wall_Thickness * 2) - (Snap_Gap * 2)"
        bDims.addDiameterDimension(bc_skirt_inner, pt_text).parameter.expression = "Ring_ID - (Tolerance * 2) - (Wall_Thickness * 2) - (Snap_Gap * 2) - (Bezel_Wall * 2)"

        bSorted = sorted(
            [bezelSketch.profiles.item(i) for i in range(bezelSketch.profiles.count)],
            key=lambda p: p.boundingBox.maxPoint.x
        )

        # Extrude Top Bezel Plate UPWARD (Profiles 1, 2, 3, 4, 5) -> Creates Body 2
        bezelTopCol = adsk.core.ObjectCollection.create()
        for idx in [1, 2, 3, 4, 5]:
            bezelTopCol.add(bSorted[idx])

        bezelTopInput = extrudes.createInput(bezelTopCol, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        bezelTopInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Bezel_Top_Thickness"))
        bezelExt = extrudes.add(bezelTopInput)
        bezelBody = bezelExt.bodies.item(0)
        bezelBody.name = "NeoPixel60_LED_Bezel"

        # Extrude Press-Fit Inner & Outer Skirts DOWNWARD around Base Walls (Profiles 1 & 5)
        skirtCol = adsk.core.ObjectCollection.create()
        skirtCol.add(bSorted[1])
        skirtCol.add(bSorted[5])

        skirtInput = extrudes.createInput(skirtCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        skirtInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("-(PCB_Thickness + 0.04)"))
        skirtInput.participantBodies = [bezelBody]
        extrudes.add(skirtInput)

        # Extrude Inner PCB Clamp Ring DOWNWARD to press directly onto PCB edges (Profile 3)
        clampInput = extrudes.createInput(bSorted[3], adsk.fusion.FeatureOperations.JoinFeatureOperation)
        clampInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("-0.03"))
        clampInput.participantBodies = [bezelBody]
        extrudes.add(clampInput)

        # ==========================================================
        # CUT 60 LED WINDOWS THROUGH SEPARATE BEZEL COVER ONLY
        # ==========================================================
        ledSketch = sketches.add(pcbTopPlane)
        ledSketch.name = "Bezel_60_LED_Cutouts_Sketch"
        ledLines = ledSketch.sketchCurves.sketchLines

        r_mid_default = 7.55
        angle_rad = math.radians(3.0)
        cx = r_mid_default * math.cos(angle_rad)
        cy = r_mid_default * math.sin(angle_rad)

        ledPt = ledSketch.sketchPoints.add(adsk.core.Point3D.create(cx, cy, 0))
        radDim = ledSketch.sketchDimensions.addDistanceDimension(
            ledSketch.originPoint, ledPt,
            adsk.fusion.DimensionOrientations.AlignedDimensionOrientation,
            adsk.core.Point3D.create(3, 1, 0)
        )
        radDim.parameter.expression = "(Ring_OD + Ring_ID) / 4"

        half_w = 0.28
        p_tr = adsk.core.Point3D.create(cx + half_w, cy + half_w, 0)
        rectLines = ledLines.addCenterPointRectangle(ledPt.geometry, p_tr)

        wDim = ledSketch.sketchDimensions.addDistanceDimension(
            rectLines.item(0).startSketchPoint, rectLines.item(0).endSketchPoint,
            adsk.fusion.DimensionOrientations.AlignedDimensionOrientation,
            adsk.core.Point3D.create(cx, cy + 0.5, 0)
        )
        wDim.parameter.expression = "LED_Window"
        hDim = ledSketch.sketchDimensions.addDistanceDimension(
            rectLines.item(1).startSketchPoint, rectLines.item(1).endSketchPoint,
            adsk.fusion.DimensionOrientations.AlignedDimensionOrientation,
            adsk.core.Point3D.create(cx + 0.5, cy, 0)
        )
        hDim.parameter.expression = "LED_Window"

        ledCutInput = extrudes.createInput(ledSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        ledCutInput.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByString("-0.05"))
        ledCutInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Bezel_Top_Thickness + 0.1"))
        ledCutInput.participantBodies = [bezelBody]
        ledCut = extrudes.add(ledCutInput)

        ledPatEntities = adsk.core.ObjectCollection.create()
        ledPatEntities.add(ledCut)
        ledPatInput = circPatterns.createInput(ledPatEntities, zAxis)
        ledPatInput.quantity = adsk.core.ValueInput.createByReal(60)
        ledPatInput.totalAngle = adsk.core.ValueInput.createByString('360 deg')
        ledPatInput.isSymmetric = False
        circPatterns.add(ledPatInput)

        # Cut Solder Joint Relief Pockets on Underside of Bezel (0°, 90°, 180°, 270°)
        bezSolderSketch = sketches.add(pcbTopPlane)
        bezSolderSketch.name = "Bezel_Solder_Clearance_Sketch"
        bsLines = bezSolderSketch.sketchCurves.sketchLines
        bsLines.addTwoPointRectangle(
            adsk.core.Point3D.create(6.6, -0.35, 0),
            adsk.core.Point3D.create(8.5, 0.35, 0)
        )

        bsCutInput = extrudes.createInput(bezSolderSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        bsCutInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("-(PCB_Thickness + 0.1)"))
        bsCutInput.participantBodies = [bezelBody]
        bsCut = extrudes.add(bsCutInput)

        bsPatEntities = adsk.core.ObjectCollection.create()
        bsPatEntities.add(bsCut)
        bsPatInput = circPatterns.createInput(bsPatEntities, zAxis)
        bsPatInput.quantity = adsk.core.ValueInput.createByReal(4)
        bsPatInput.totalAngle = adsk.core.ValueInput.createByString('360 deg')
        circPatterns.add(bsPatInput)

        ui.messageBox('Two-Piece 60-NeoPixel Holder created!\n\n1. NeoPixel60_Base_Tray (drop-in channel + 4 tabs + wire hole)\n2. NeoPixel60_LED_Bezel (separate press-fit cover with 60 LED cutouts)')

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
```