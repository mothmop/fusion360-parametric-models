import adsk.core, adsk.fusion, adsk.cam, traceback

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        
        if not design:
            ui.messageBox('Please switch to the Design workspace before running this script.')
            return

        # ==========================================================
        # 1. EDITABLE USER PARAMETERS (Values in cm for Fusion API)
        # ==========================================================
        userParams = design.userParameters
        params = [
            # Enclosure overall
            ("Enclosure_W", 9.0, "mm", "Outer width of enclosure"),
            ("Enclosure_H", 16.4, "mm", "Outer height/length of enclosure"),
            ("Enclosure_D", 2.2, "mm", "Depth of main front shell"),
            ("Wall_T", 0.24, "mm", "Enclosure wall thickness"),
            ("Face_T", 0.22, "mm", "Front faceplate thickness"),
            ("Back_T", 0.22, "mm", "Rear backplate thickness"),
            ("Corner_R", 0.40, "mm", "Outer corner fillet radius"),
            
            # Adafruit 3844 (4x4 Matrix Keypad) - Positioned at bottom
            ("Keypad_Body_W", 6.50, "mm", "Keypad overall body width"),
            ("Keypad_Body_H", 6.30, "mm", "Keypad overall body height"),
            ("Keypad_Overhang_B", 0.40, "mm", "PCB and electrical connector overhang off bottom"),
            ("Keypad_Cut_W", 6.00, "mm", "Keypad cutout width"),
            ("Keypad_Cut_H", 5.70, "mm", "Keypad cutout height"),
            ("Keypad_Center_Y", -3.50, "mm", "Y offset of keypad center from origin"),
            ("Keypad_Hole_DX", 6.00, "mm", "Keypad M2.5 mounting hole X spacing"),
            ("Keypad_Hole_DY", 5.85, "mm", "Keypad M2.5 mounting hole Y spacing"),
            ("Keypad_Standoff_H", 0.15, "mm", "Height of keypad mounting posts inside front face"),
            ("Keypad_Boss_OD", 0.50, "mm", "Outer diameter of keypad mounting posts"),
            ("Keypad_Hole_ID", 0.21, "mm", "Pilot hole diameter for keypad screws (M2.5)"),
            
            # Adafruit 0.96" 128x64 SSD1306 OLED Display - Positioned at top
            ("OLED_Win_W", 2.60, "mm", "OLED active viewing window width"),
            ("OLED_Win_H", 2.20, "mm", "OLED active viewing window height"),
            ("OLED_PCB_W", 2.75, "mm", "OLED PCB width"),
            ("OLED_PCB_H", 2.80, "mm", "OLED PCB height"),
            ("OLED_Center_Y", 5.45, "mm", "Y offset of OLED center from origin"),
            ("OLED_Hole_DX", 2.40, "mm", "OLED M2 mounting hole X spacing"),
            ("OLED_Hole_DY", 2.60, "mm", "OLED M2 mounting hole Y spacing"),
            ("OLED_Standoff_H", 0.15, "mm", "Height of M2 standoffs inside front face"),

            # Adafruit ESP32-S3 Feather - Mounted horizontally between OLED and Keypad
            ("Feather_PCB_W", 5.20, "mm", "Feather board length/width (horizontal)"),
            ("Feather_PCB_H", 2.40, "mm", "Feather board height (vertical)"),
            ("Feather_Center_Y", 1.55, "mm", "Y offset of Feather center from origin"),
            ("Feather_Hole_DX", 4.60, "mm", "Feather mounting hole X spacing"),
            ("Feather_Hole_DY", 1.90, "mm", "Feather mounting hole Y spacing"),
            ("Feather_Standoff_H", 0.15, "mm", "Height of Feather mounting posts inside front face"),
            ("Feather_Boss_OD", 0.45, "mm", "Outer diameter of Feather mounting posts"),
            ("Feather_Hole_ID", 0.21, "mm", "Pilot hole diameter for Feather screws (M2.5)"),
            
            # Assembly & Wiring
            ("Cable_Slot_W", 1.60, "mm", "Bottom/rear exit slot width for ribbon/STEMMA cables"),
            ("Cable_Slot_H", 0.60, "mm", "Cable exit slot height"),
            ("Snap_Gap", 0.02, "mm", "Clearance between front shell and rear backplate lip"),
            ("Screw_Hole_Dia", 0.32, "mm", "Corner enclosure screw hole diameter (M3)")
        ]

        for name, val, unit, comment in params:
            if not userParams.itemByName(name):
                valInput = adsk.core.ValueInput.createByReal(val)
                userParams.add(name, valInput, unit, comment)

        rootComp = design.rootComponent
        xyPlane = rootComp.xYConstructionPlane
        xzPlane = rootComp.xZConstructionPlane
        origin = adsk.core.Point3D.create(0, 0, 0)
        pt_text = adsk.core.Point3D.create(1, 1, 0)

        sketches = rootComp.sketches
        extrudes = rootComp.features.extrudeFeatures
        fillets = rootComp.features.filletFeatures
        planes = rootComp.constructionPlanes

        # ==========================================================
        # BODY 1: FRONT SHELL / BEZEL
        # ==========================================================
        outerSketch = sketches.add(xyPlane)
        outerSketch.name = "Enclosure_Outer_Sketch"
        oLines = outerSketch.sketchCurves.sketchLines

        # Outer rectangle centered at origin (90 x 164 mm)
        rect = oLines.addCenterPointRectangle(origin, adsk.core.Point3D.create(4.5, 8.2, 0))
        dims = outerSketch.sketchDimensions
        dW = dims.addDistanceDimension(rect.item(0).startSketchPoint, rect.item(0).endSketchPoint, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text)
        dW.parameter.expression = "Enclosure_W"
        dH = dims.addDistanceDimension(rect.item(1).startSketchPoint, rect.item(1).endSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text)
        dH.parameter.expression = "Enclosure_H"

        # Extrude solid block upward (Z+)
        shellInput = extrudes.createInput(outerSketch.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        shellInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Enclosure_D"))
        shellExt = extrudes.add(shellInput)
        frontBody = shellExt.bodies.item(0)
        frontBody.name = "Keypad_OLED_Front_Bezel"

        # Fillet the 4 vertical outer corner edges
        vertEdges = adsk.core.ObjectCollection.create()
        for edge in frontBody.edges:
            if edge.geometry.objectType == adsk.core.Line3D.classType():
                dirVec = edge.startVertex.geometry.vectorTo(edge.endVertex.geometry)
                if abs(dirVec.z) > 1.0:
                    vertEdges.add(edge)
        if vertEdges.count > 0:
            fInput = fillets.createInput()
            fInput.addConstantRadiusEdgeSet(vertEdges, adsk.core.ValueInput.createByString("Corner_R"), True)
            fillets.add(fInput)

        # Hollow out the inside from the back (leave Face_T at Z=0)
        cavityPlaneIn = planes.createInput()
        cavityPlaneIn.setByOffset(xyPlane, adsk.core.ValueInput.createByString("Face_T"))
        cavityPlane = planes.add(cavityPlaneIn)

        cavSketch = sketches.add(cavityPlane)
        cavSketch.name = "Enclosure_Cavity_Sketch"
        cLines = cavSketch.sketchCurves.sketchLines
        cRect = cLines.addCenterPointRectangle(origin, adsk.core.Point3D.create(4.2, 7.9, 0))
        cDims = cavSketch.sketchDimensions
        cDims.addDistanceDimension(cRect.item(0).startSketchPoint, cRect.item(0).endSketchPoint, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text).parameter.expression = "Enclosure_W - (Wall_T * 2)"
        cDims.addDistanceDimension(cRect.item(1).startSketchPoint, cRect.item(1).endSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text).parameter.expression = "Enclosure_H - (Wall_T * 2)"

        cavCut = extrudes.createInput(cavSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        cavCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("Enclosure_D"))
        cavCut.participantBodies = [frontBody]
        extrudes.add(cavCut)

        # ==========================================================
        # FRONT FACE CUTOUTS (KEYPAD + OLED WINDOW)
        # ==========================================================
        cutSketch = sketches.add(xyPlane)
        cutSketch.name = "Front_Cutouts_Sketch"
        fLines = cutSketch.sketchCurves.sketchLines

        # 1. Keypad 3844 cutout (60.0 mm wide x 57.0 mm tall) centered at Y = -35.0 mm
        kpCenter = adsk.core.Point3D.create(0, -3.50, 0)
        kpRect = fLines.addCenterPointRectangle(kpCenter, adsk.core.Point3D.create(3.00, -0.65, 0))
        fDims = cutSketch.sketchDimensions
        fDims.addDistanceDimension(kpRect.item(0).startSketchPoint, kpRect.item(0).endSketchPoint, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text).parameter.expression = "Keypad_Cut_W"
        fDims.addDistanceDimension(kpRect.item(1).startSketchPoint, kpRect.item(1).endSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text).parameter.expression = "Keypad_Cut_H"

        # 2. SSD1306 OLED viewing window (26.0 mm wide x 22.0 mm tall) centered at Y = +54.5 mm
        oledCenter = adsk.core.Point3D.create(0, 5.45, 0)
        olRect = fLines.addCenterPointRectangle(oledCenter, adsk.core.Point3D.create(1.30, 6.55, 0))
        fDims.addDistanceDimension(olRect.item(0).startSketchPoint, olRect.item(0).endSketchPoint, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text).parameter.expression = "OLED_Win_W"
        fDims.addDistanceDimension(olRect.item(1).startSketchPoint, olRect.item(1).endSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text).parameter.expression = "OLED_Win_H"

        cutCol = adsk.core.ObjectCollection.create()
        for i in range(cutSketch.profiles.count):
            cutCol.add(cutSketch.profiles.item(i))

        frontCut = extrudes.createInput(cutCol, adsk.fusion.FeatureOperations.CutFeatureOperation)
        frontCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("Face_T + 0.1"))
        frontCut.participantBodies = [frontBody]
        extrudes.add(frontCut)

        # ==========================================================
        # OLED M2 MOUNTING STANDOFFS (INSIDE FRONT FACE)
        # ==========================================================
        stSketch = sketches.add(cavityPlane)
        stSketch.name = "OLED_Standoffs_Sketch"
        stCircles = stSketch.sketchCurves.sketchCircles

        dx = 1.20  # 24.0 mm / 2 (OLED_Hole_DX)
        dy = 1.30  # 26.0 mm / 2 (OLED_Hole_DY)
        oy = 5.45  # Matches OLED_Center_Y
        for sx in [-dx, dx]:
            for sy in [oy - dy, oy + dy]:
                # Outer boss (4.5 mm dia) + inner M2 pilot hole (1.8 mm dia)
                stCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.225)
                stCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.09)

        bossCol = adsk.core.ObjectCollection.create()
        for i in range(stSketch.profiles.count):
            prof = stSketch.profiles.item(i)
            # Select annular rings (area > inner circle area)
            if prof.areaProperties().area > 0.05:
                bossCol.add(prof)

        stExt = extrudes.createInput(bossCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        stExt.setDistanceExtent(False, adsk.core.ValueInput.createByString("OLED_Standoff_H"))
        stExt.participantBodies = [frontBody]
        extrudes.add(stExt)

        # ==========================================================
        # KEYPAD 3844 MOUNTING POSTS (INSIDE FRONT FACE)
        # ==========================================================
        kpStSketch = sketches.add(cavityPlane)
        kpStSketch.name = "Keypad_Standoffs_Sketch"
        kpStCircles = kpStSketch.sketchCurves.sketchCircles

        kdx = 3.00   # 60.0 mm / 2 (Keypad_Hole_DX)
        kdy = 2.925  # 58.5 mm / 2 (Keypad_Hole_DY)
        kcy = -3.50  # Matches Keypad_Center_Y

        for sx in [-kdx, kdx]:
            for sy in [kcy - kdy, kcy + kdy]:
                # Outer boss (5.0 mm dia) + inner M2.5 pilot hole (2.1 mm dia)
                kpStCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.25)
                kpStCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.105)

        kpBossCol = adsk.core.ObjectCollection.create()
        for i in range(kpStSketch.profiles.count):
            prof = kpStSketch.profiles.item(i)
            # Select annular rings (area > inner circle area)
            if prof.areaProperties().area > 0.08:
                kpBossCol.add(prof)

        kpStExt = extrudes.createInput(kpBossCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        kpStExt.setDistanceExtent(False, adsk.core.ValueInput.createByString("Keypad_Standoff_H"))
        kpStExt.participantBodies = [frontBody]
        extrudes.add(kpStExt)

        # ==========================================================
        # ADAFRUIT ESP32-S3 FEATHER MOUNTING POSTS (INSIDE FRONT FACE)
        # ==========================================================
        fStSketch = sketches.add(cavityPlane)
        fStSketch.name = "Feather_Standoffs_Sketch"
        fStCircles = fStSketch.sketchCurves.sketchCircles

        fdx = 2.30  # 46.0 mm / 2 (Feather_Hole_DX)
        fdy = 0.95  # 19.0 mm / 2 (Feather_Hole_DY)
        fcy = 1.55  # Matches Feather_Center_Y

        for sx in [-fdx, fdx]:
            for sy in [fcy - fdy, fcy + fdy]:
                # Outer boss (4.5 mm dia) + inner M2.5 pilot hole (2.1 mm dia)
                fStCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.225)
                fStCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.105)

        fBossCol = adsk.core.ObjectCollection.create()
        for i in range(fStSketch.profiles.count):
            prof = fStSketch.profiles.item(i)
            # Select annular rings (area > inner circle area)
            if prof.areaProperties().area > 0.08:
                fBossCol.add(prof)

        fStExt = extrudes.createInput(fBossCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        fStExt.setDistanceExtent(False, adsk.core.ValueInput.createByString("Feather_Standoff_H"))
        fStExt.participantBodies = [frontBody]
        extrudes.add(fStExt)

        # ==========================================================
        # CORNER SCREW BOSSES (4 CORNERS INSIDE SHELL)
        # ==========================================================
        sbSketch = sketches.add(cavityPlane)
        sbSketch.name = "Corner_Screw_Bosses_Sketch"
        sbCircles = sbSketch.sketchCurves.sketchCircles
        bx = 3.85
        by = 7.55
        for sx in [-bx, bx]:
            for sy in [-by, by]:
                sbCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.35)
                sbCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.14) # M3 self-tap pilot

        sbCol = adsk.core.ObjectCollection.create()
        for i in range(sbSketch.profiles.count):
            prof = sbSketch.profiles.item(i)
            if prof.areaProperties().area > 0.10:
                sbCol.add(prof)

        sbExt = extrudes.createInput(sbCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        sbExt.setDistanceExtent(False, adsk.core.ValueInput.createByString("Enclosure_D - Face_T"))
        sbExt.participantBodies = [frontBody]
        extrudes.add(sbExt)

        # ==========================================================
        # BODY 2: REAR BACKPLATE (WITH CABLE EXIT SLOT)
        # ==========================================================
        backPlaneIn = planes.createInput()
        backPlaneIn.setByOffset(xyPlane, adsk.core.ValueInput.createByString("Enclosure_D"))
        backPlane = planes.add(backPlaneIn)

        backSketch = sketches.add(backPlane)
        backSketch.name = "Backplate_Sketch"
        bLines = backSketch.sketchCurves.sketchLines
        bCircles = backSketch.sketchCurves.sketchCircles

        bRect = bLines.addCenterPointRectangle(origin, adsk.core.Point3D.create(4.5, 8.2, 0))
        bDims = backSketch.sketchDimensions
        bDims.addDistanceDimension(bRect.item(0).startSketchPoint, bRect.item(0).endSketchPoint, adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text).parameter.expression = "Enclosure_W"
        bDims.addDistanceDimension(bRect.item(1).startSketchPoint, bRect.item(1).endSketchPoint, adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text).parameter.expression = "Enclosure_H"

        # 4 Corner M3 clearance holes
        for sx in [-bx, bx]:
            for sy in [-by, by]:
                bCircles.addByCenterRadius(adsk.core.Point3D.create(sx, sy, 0), 0.16)

        # Main rear plate profile (largest area)
        backProf = max(
            [backSketch.profiles.item(i) for i in range(backSketch.profiles.count)],
            key=lambda p: p.areaProperties().area
        )

        backExtIn = extrudes.createInput(backProf, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        backExtIn.setDistanceExtent(False, adsk.core.ValueInput.createByString("Back_T"))
        backExt = extrudes.add(backExtIn)
        backBody = backExt.bodies.item(0)
        backBody.name = "Keypad_OLED_Rear_Backplate"

        # Fillet rear plate corners to match front bezel
        bVertEdges = adsk.core.ObjectCollection.create()
        for edge in backBody.edges:
            if edge.geometry.objectType == adsk.core.Line3D.classType():
                dirVec = edge.startVertex.geometry.vectorTo(edge.endVertex.geometry)
                if abs(dirVec.z) > 0.1:
                    bVertEdges.add(edge)
        if bVertEdges.count > 0:
            bfInput = fillets.createInput()
            bfInput.addConstantRadiusEdgeSet(bVertEdges, adsk.core.ValueInput.createByString("Corner_R"), True)
            fillets.add(bfInput)

        # Cable exit slot centered near bottom of backplate
        slotSketch = sketches.add(backPlane)
        slotSketch.name = "Cable_Exit_Slot_Sketch"
        slLines = slotSketch.sketchCurves.sketchLines
        slLines.addCenterPointRectangle(adsk.core.Point3D.create(0, -6.80, 0), adsk.core.Point3D.create(0.8, -6.50, 0))
        slCut = extrudes.createInput(slotSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        slCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("Back_T + 0.1"))
        slCut.participantBodies = [backBody]
        extrudes.add(slCut)

        ui.messageBox('Enclosure created!\n\nOuter: 90 x 164 x 22 mm\nBodies:\n1. Keypad_OLED_Front_Bezel (with 1.5mm OLED, Keypad & ESP32-S3 Feather mounting posts)\n2. Keypad_OLED_Rear_Backplate\n\nUse "Modify > Change Parameters" to adjust fit.')

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))