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
            ("Tube_H", 5.00, "mm", "Height of the tube above the base plate (5.0 cm)"),
            
            # Filter tray & sliding slot clearance
            ("Tray_Width", 5.80, "mm", "Width of the 49mm filter stage tray (58.0 mm)"),
            ("Tray_Thickness", 0.70, "mm", "Updated thickness of the filter stage tray (7.0 mm)"),
            ("Slot_Clear_W", 0.08, "mm", "Total width clearance for smooth sliding (0.8 mm)"),
            ("Slot_Clear_H", 0.06, "mm", "Total vertical clearance for smooth sliding (0.6 mm)"),
            ("Slot_Z_Offset", 2.50, "mm", "Height of slot center above top of base plate")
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
        # 3. OPTICAL TUBE (80 mm OD, 50 mm ID, 50 mm tall)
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
        # 4. FILTER TRAY SLIDING CUTOUT (THROUGH TUBE ALONG X-AXIS)
        # ==========================================================
        # Cut along X-axis using a sketch on the YZ plane
        yzPlane = rootComp.yZConstructionPlane
        slotSketch = sketches.add(yzPlane)
        slotSketch.name = "Tray_Slot_Cutout_Sketch"
        sLines = slotSketch.sketchCurves.sketchLines

        # On YZ plane: X corresponds to model -Z/Z depending on orientation;
        # use the modelToSketchSpace helper so center is guaranteed at (0, 0, Base_T + Slot_Z_Offset)
        center3D = adsk.core.Point3D.create(0, 0, 0.25 + 2.50)
        center2D = slotSketch.modelToSketchSpace(center3D)
        # Corner point offset by half slot height in Z and half slot width in Y
        corner3D = adsk.core.Point3D.create(0, (5.80 + 0.08) / 2.0, 0.25 + 2.50 + (0.70 + 0.06) / 2.0)
        corner2D = slotSketch.modelToSketchSpace(corner3D)

        sRect = sLines.addCenterPointRectangle(center2D, corner2D)
        sDims = slotSketch.sketchDimensions
        dSlotW = sDims.addDistanceDimension(
            sRect.item(0).startSketchPoint, sRect.item(0).endSketchPoint,
            adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text
        )
        dSlotW.parameter.expression = "Tray_Width + Slot_Clear_W"

        dSlotH = sDims.addDistanceDimension(
            sRect.item(1).startSketchPoint, sRect.item(1).endSketchPoint,
            adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text
        )
        dSlotH.parameter.expression = "Tray_Thickness + Slot_Clear_H"

        slotCut = extrudes.createInput(slotSketch.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        slotCut.setSymmetricExtent(adsk.core.ValueInput.createByString("Tube_OD + 2.0 cm"), True)
        slotCut.participantBodies = [mountBody]
        extrudes.add(slotCut)

        ui.messageBox(
            'Filter Tray Mount created!\n\n'
            'Base: 180 mm OD x 2.5 mm thick\n'
            'Tube: 80 mm OD x 50 mm ID x 50 mm tall\n'
            'Tray Slot: 58.8 mm x 7.6 mm (for 7 mm thick tray)\n\n'
            'Use "Modify > Change Parameters" to adjust clearances.'
        )

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))