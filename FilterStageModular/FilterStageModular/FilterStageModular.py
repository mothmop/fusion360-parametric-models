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
            ("Filter_Pitch", 5.80, "mm", "Center-to-center filter spacing (equal across joints)"),
            ("Stage_Length", 11.60, "mm", "Body length mating face to mating face (2 x Filter_Pitch)"),
            ("Stage_Width", 5.80, "mm", "Overall width of the filter stage (Y)"),
            ("Stage_Thickness", 0.60, "mm", "Overall thickness of the filter stage (Z)"),
            
            ("Filter_OD", 5.20, "mm", "Outer diameter of the 49mm filter barrel"),
            ("Pocket_Clearance", 0.04, "mm", "Total diametral clearance for drop-in fit"),
            ("Pocket_Depth", 0.40, "mm", "Depth of the 52mm OD recess from top face"),
            ("Aperture_Dia", 4.60, "mm", "Clear optical through-hole diameter"),
            
            ("Dovetail_Len", 0.60, "mm", "Protrusion length of male dovetail tab"),
            ("Dovetail_Gap", 0.015, "mm", "Clearance gap per side on female dovetail socket")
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
        # 2. MAIN MODULE BODY (116 x 58 x 6 mm)
        # ==========================================================
        baseSketch = sketches.add(xyPlane)
        baseSketch.name = "Stage_Base_Sketch"
        bLines = baseSketch.sketchCurves.sketchLines

        rect = bLines.addCenterPointRectangle(origin, adsk.core.Point3D.create(5.80, 2.90, 0))
        dims = baseSketch.sketchDimensions
        dL = dims.addDistanceDimension(
            rect.item(0).startSketchPoint, rect.item(0).endSketchPoint,
            adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation, pt_text
        )
        dL.parameter.expression = "Stage_Length"

        dW = dims.addDistanceDimension(
            rect.item(1).startSketchPoint, rect.item(1).endSketchPoint,
            adsk.fusion.DimensionOrientations.VerticalDimensionOrientation, pt_text
        )
        dW.parameter.expression = "Stage_Width"

        plateInput = extrudes.createInput(baseSketch.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        plateInput.setDistanceExtent(False, adsk.core.ValueInput.createByString("Stage_Thickness"))
        plateExt = extrudes.add(plateInput)
        stageBody = plateExt.bodies.item(0)
        stageBody.name = "Filter_Stage_2x49mm_Ext"

        # ==========================================================
        # 3. CORNER-MOUNTED DOVETAIL TABS (MALE +X) & SOCKETS (FEMALE -X)
        # ==========================================================
        # Placed at Y = +/- 21.5 mm so they sit in the solid corners outside the 52.4 mm filter pockets
        dtSketch = sketches.add(xyPlane)
        dtSketch.name = "Dovetail_Joints_Sketch"
        dtLines = dtSketch.sketchCurves.sketchLines

        x_end = 5.80   # +58.0 mm mating face
        dt_len = 0.60  # 6.0 mm protrusion
        gap = 0.015    # 0.15 mm clearance for female socket
        
        for y_center in [2.15, -2.15]:
            # Male dovetail on +X end (protrudes outward from x = +58mm to +64mm)
            m_half_base = 0.25   # 5.0 mm neck width
            m_half_tip = 0.40    # 8.0 mm tip width
            mp1 = adsk.core.Point3D.create(x_end, y_center - m_half_base, 0)
            mp2 = adsk.core.Point3D.create(x_end + dt_len, y_center - m_half_tip, 0)
            mp3 = adsk.core.Point3D.create(x_end + dt_len, y_center + m_half_tip, 0)
            mp4 = adsk.core.Point3D.create(x_end, y_center + m_half_base, 0)
            dtLines.addByTwoPoints(mp1, mp2)
            dtLines.addByTwoPoints(mp2, mp3)
            dtLines.addByTwoPoints(mp3, mp4)
            dtLines.addByTwoPoints(mp4, mp1)

            # Female dovetail socket on -X end (cut inward from x = -58mm to -51.85mm)
            f_half_base = m_half_base + gap
            f_half_tip = m_half_tip + gap
            fp1 = adsk.core.Point3D.create(-x_end, y_center - f_half_base, 0)
            fp2 = adsk.core.Point3D.create(-x_end + dt_len + gap, y_center - f_half_tip, 0)
            fp3 = adsk.core.Point3D.create(-x_end + dt_len + gap, y_center + f_half_tip, 0)
            fp4 = adsk.core.Point3D.create(-x_end, y_center + f_half_base, 0)
            dtLines.addByTwoPoints(fp1, fp2)
            dtLines.addByTwoPoints(fp2, fp3)
            dtLines.addByTwoPoints(fp3, fp4)
            dtLines.addByTwoPoints(fp4, fp1)

        maleCol = adsk.core.ObjectCollection.create()
        femaleCol = adsk.core.ObjectCollection.create()
        for i in range(dtSketch.profiles.count):
            prof = dtSketch.profiles.item(i)
            if prof.areaProperties().centroid.x > 0:
                maleCol.add(prof)
            else:
                femaleCol.add(prof)

        # Join Male Dovetails
        maleExt = extrudes.createInput(maleCol, adsk.fusion.FeatureOperations.JoinFeatureOperation)
        maleExt.setDistanceExtent(False, adsk.core.ValueInput.createByString("Stage_Thickness"))
        maleExt.participantBodies = [stageBody]
        extrudes.add(maleExt)

        # Cut Female Dovetail Sockets
        femExt = extrudes.createInput(femaleCol, adsk.fusion.FeatureOperations.CutFeatureOperation)
        femExt.setDistanceExtent(False, adsk.core.ValueInput.createByString("Stage_Thickness + 0.1"))
        femExt.participantBodies = [stageBody]
        extrudes.add(femExt)

        # ==========================================================
        # 4. TWO THROUGH-HOLE APERTURES (46 mm)
        # ==========================================================
        apSketch = sketches.add(xyPlane)
        apSketch.name = "Apertures_Sketch"
        apCircles = apSketch.sketchCurves.sketchCircles

        # X positions: -29 mm and +29 mm (pitch = 58 mm inside & across joints)
        x_positions = [-2.90, 2.90]
        apDims = apSketch.sketchDimensions
        for x in x_positions:
            c = apCircles.addByCenterRadius(adsk.core.Point3D.create(x, 0, 0), 2.30)
            d = apDims.addDiameterDimension(c, adsk.core.Point3D.create(x, 3.2, 0))
            d.parameter.expression = "Aperture_Dia"

        apCol = adsk.core.ObjectCollection.create()
        for i in range(apSketch.profiles.count):
            apCol.add(apSketch.profiles.item(i))

        apCut = extrudes.createInput(apCol, adsk.fusion.FeatureOperations.CutFeatureOperation)
        apCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("Stage_Thickness + 0.1"))
        apCut.participantBodies = [stageBody]
        extrudes.add(apCut)

        # ==========================================================
        # 5. TWO TOP FILTER POCKETS (52.4 mm OD x 4.0 mm DEEP)
        # ==========================================================
        topPlaneIn = planes.createInput()
        topPlaneIn.setByOffset(xyPlane, adsk.core.ValueInput.createByString("Stage_Thickness"))
        topPlane = planes.add(topPlaneIn)

        pktSketch = sketches.add(topPlane)
        pktSketch.name = "Filter_Pockets_Sketch"
        pktCircles = pktSketch.sketchCurves.sketchCircles
        pktDims = pktSketch.sketchDimensions

        for x in x_positions:
            c = pktCircles.addByCenterRadius(adsk.core.Point3D.create(x, 0, 0), 2.62)
            d = pktDims.addDiameterDimension(c, adsk.core.Point3D.create(x, -3.2, 0))
            d.parameter.expression = "Filter_OD + Pocket_Clearance"

        pktCol = adsk.core.ObjectCollection.create()
        for i in range(pktSketch.profiles.count):
            pktCol.add(pktSketch.profiles.item(i))

        pktCut = extrudes.createInput(pktCol, adsk.fusion.FeatureOperations.CutFeatureOperation)
        pktCut.setDistanceExtent(False, adsk.core.ValueInput.createByString("-Pocket_Depth"))
        pktCut.participantBodies = [stageBody]
        extrudes.add(pktCut)

        ui.messageBox('Extendable 2x 49mm Filter Stage created!\n\nMating Length: 116 mm (122 mm w/ dovetails)\nEqual Pitch: 58 mm (inside & across joints)\nWidth: 58 mm | Thickness: 6 mm')

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))