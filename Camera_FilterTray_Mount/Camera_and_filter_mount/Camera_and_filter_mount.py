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
            # Base plate
            ("Base_Dia", 18.00, "mm", "Outer diameter of the circular mount base (18.0 cm)"),
            ("Base_T", 0.25, "mm", "Thickness of the circular mount base (2.5 mm)"),
            
            # Tube
            ("Tube_OD", 8.00, "mm", "Outer diameter of the optical tube (8.0 cm)"),
            ("Tube_ID", 5.00, "mm", "Inner optical aperture diameter (5.0 cm)"),
            ("Tube_H", 2.70, "mm", "Height of the tube above the base plate (27.0 mm)"),
            
            # Filter tray & sliding slot clearance
            ("Tray_Width", 5.80, "mm", "Width of the 49mm filter stage tray (58.0 mm)"),
            ("Tray_Thickness", 0.70, "mm", "Updated thickness of the filter stage tray (7.0 mm)"),
            ("Slot_Clear_W", 0.08, "mm", "Total width clearance for smooth sliding (0.8 mm)"),
            ("Slot_Clear_H", 0.06, "mm", "Total vertical clearance for smooth sliding (0.6 mm)"),
            ("Slot_Bottom_Gap", 0.20, "mm", "Distance from top of base plate to bottom of slot (2.0 mm)"),

            # Top annular notch
            ("Notch_OD", 6.00, "mm", "Outer diameter of the top annular notch (60.0 mm)"),
            ("Notch_ID", 5.70, "mm", "Inner diameter of the top annular notch (57.0 mm)"),
            ("Notch_Depth", 0.30, "mm", "Depth of the top annular notch (3.0 mm)")
        ]

        for name, val, unit, comment in params:
            if not userParams.itemByName(name):
                valInput = adsk.core.ValueInput.createByReal(val)
                userParams.add(name, valInput, unit, comment)

        rootComp = design.rootComponent
        xyPlane = rootComp.xYConstructionPlane
        origin = adsk.core.Point3D.create(0, 0, 0)
        pt_text = adsk.core.Point3D.create(1, 1, 0)

        sketches = rootComp.sketches
        extrudes = rootComp.features.extrudeFeatures
        planes = rootComp.constructionPlanes

        # ==========================================================
        # 2. CIRCULAR BASE PLATE (180 mm OD, 50 mm ID, 2.5 mm thick)
        # ==========================================================
        baseSketch = sketches.add(xyPlane)
        baseSketch.name = "Mount_Base_Sketch"
        bCircles = baseSketch.sketchCurves.sketchCircles
        bDims = baseSketch.sketchDimensions

        cOuter = bCircles.addByCenterRadius(origin, 9.00)
        dOuter = bDims.addDiameterDimension(cOuter, adsk.core.Point3D.create(10.0, 0, 0))
        dOuter.parameter.expression = "Base_Dia"

        cInner = bCircles.addByCenterRadius(origin, 2.50)
        dInner = bDims.addDiameterDimension(cInner, adsk.core.Point3D.create(3.2, 0, 0))
        dInner.parameter.expression = "Tube_ID"

        # Select the annular ring profile (largest area)
        baseProf = max(
            [baseSketch.profiles.item(i) for i in range(baseSketch.profiles.count)],
            key=lambda p: p.areaProperties().area
        )

        baseExtIn = extrudes.createInput(baseProf, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        baseExtIn.setDistanceExtent(False, adsk.core.ValueInput.createByString("Base_T"))
        baseExt = extrudes.add(baseExtIn)
        mountBody = baseExt.bodies.item(0)
        mountBody.name = "Filter_Tray_Mount"

        # ==========================================================
        # 3. OPTICAL TUBE (80 mm OD, 50 mm ID, 27 mm tall)
        # ==========================================================
        topBasePlaneIn = planes.createInput()
        topBasePlaneIn.setByOffset(xyPlane, adsk.core.ValueInput.createByString("Base_T"))
        topBasePlane = planes.add(topBasePlaneIn)

        tubeSketch = sketches.add(topBasePlane)
        tubeSketch.name = "Mount_Tube_Sketch"
        tCircles = tubeSketch.sketchCurves.sketchCircles
        tDims = tubeSketch.sketchDimensions

        tcOuter = tCircles.addByCenterRadius(origin, 4.00)
        tdOuter = tDims.addDiameterDimension(tcOuter, adsk.core.Point3D.create(5.0, 0, 0))
        tdOuter.parameter.expression = "Tube_OD"

        tcInner = tCircles.addByCenterRadius(origin, 2.50)
        tdInner = tDims.addDiameterDimension(tcInner, adsk.core.Point3D.create(3.2, 0, 0))
        tdInner.parameter.expression = "Tube_ID"

        tubeProf = max(
            [tubeSketch.profiles.item(i) for i in range(tubeSketch.profiles.count)],
            key=lambda p: p.areaProperties().area
        )

        tubeExtIn = extrudes.createInput(tubeProf, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        tubeExtIn.setDistanceExtent(False, adsk.core.ValueInput.createByString("Tube_H"))
        tubeExtIn.participantBodies = [mountBody]
        extrudes.add(tubeExtIn)

        # ==========================================================
        # 4. FILTER TRAY SLIDING CUTOUT (2 mm ABOVE BASE PLATE)
        # ==========================================================
        # Offset a flat XY plane to 2.0 mm above the top of the base plate
        slotPlaneIn = planes.createInput()
        slotPlaneIn.setByOffset(
            xyPlane,
            adsk.core.ValueInput.createByString("Base_T + Slot_Bottom_Gap")
        )
        slotPlane = planes.add(slotPlaneIn)

        slotSketch = sketches.add(slotPlane)
        slotSketch.name = "Tray_Slot_Cutout_Sketch"
        sLines = slotSketch.sketchCurves.sketchLines

        # Centered at (0, 0): 120 mm long along X (completely clears 80 mm OD tube),
        # 58.8 mm wide along Y (58.0 mm tray + 0.8 mm clearance)
        slotLenHalf = 6.00
        slotWidHalf = (5.80 + 0.08) / 2.0
        sRect = sLines.addCenterPointRectangle(
            origin,
            adsk.core.Point3D.create(slotLenHalf, slotWidHalf, 0)
        )
        sDims = slotSketch.sketchDimensions
        dSlotLen = sDims.addDistanceDimension(
            sRect.item(0).startSketchPoint, sRect.item(0).endSketchPoint,
            adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text
        )
        dSlotLen.parameter.expression = "Tube_OD + 4.0 cm"

        dSlotW = sDims.addDistanceDimension(
            sRect.item(1).startSketchPoint, sRect.item(1).endSketchPoint,
            adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text
        )
        dSlotW.parameter.expression = "Tray_Width + Slot_Clear_W"

        # Extrude straight up by the exact slot height (7.6 mm)
        slotCut = extrudes.createInput(slotSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        slotCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("Tray_Thickness + Slot_Clear_H"))
        slotCut.participantBodies = [mountBody]
        extrudes.add(slotCut)

        # ==========================================================
        # 5. TOP ANNULAR NOTCH (60 mm OD, 57 mm ID, 3 mm deep)
        # ==========================================================
        topTubePlaneIn = planes.createInput()
        topTubePlaneIn.setByOffset(xyPlane, adsk.core.ValueInput.createByString("Base_T + Tube_H"))
        topTubePlane = planes.add(topTubePlaneIn)

        notchSketch = sketches.add(topTubePlane)
        notchSketch.name = "Top_Annular_Notch_Sketch"
        nCircles = notchSketch.sketchCurves.sketchCircles
        nDims = notchSketch.sketchDimensions

        ncOuter = nCircles.addByCenterRadius(origin, 3.00)
        ndOuter = nDims.addDiameterDimension(ncOuter, adsk.core.Point3D.create(3.8, 0, 0))
        ndOuter.parameter.expression = "Notch_OD"

        ncInner = nCircles.addByCenterRadius(origin, 2.85)
        ndInner = nDims.addDiameterDimension(ncInner, adsk.core.Point3D.create(3.4, 0, 0))
        ndInner.parameter.expression = "Notch_ID"

        # Select the thin annular ring profile (smallest area: pi * (3.00^2 - 2.85^2) ~ 2.76 cm^2)
        notchProf = min(
            [notchSketch.profiles.item(i) for i in range(notchSketch.profiles.count)],
            key=lambda p: p.areaProperties().area
        )

        notchCut = extrudes.createInput(notchProf, adsk.fusion.FeatureOperations.CutFeatureOperation)
        notchCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("-Notch_Depth"))
        notchCut.participantBodies = [mountBody]
        extrudes.add(notchCut)

        ui.messageBox(
            'Filter Tray Mount created!\n\n'
            'Base: 180 mm OD x 2.5 mm thick\n'
            'Tube: 80 mm OD x 50 mm ID x 27 mm tall\n'
            'Tray Slot: 2 mm above base, 58.8 mm wide x 7.6 mm tall (for 7 mm tray)\n'
            'Top Notch: 60 mm OD x 57 mm ID x 3 mm deep\n\n'
            'Use "Modify > Change Parameters" to adjust clearances.'
        )

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))