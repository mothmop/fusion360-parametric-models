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
            ("Stage_Length", 18.00, "mm", "Overall length of the filter stage (X)"),
            ("Stage_Width", 5.80, "mm", "Overall width of the filter stage (Y)"),
            ("Stage_Thickness", 0.60, "mm", "Overall thickness of the filter stage (Z)"),
            ("Corner_R", 0.30, "mm", "Outer corner fillet radius"),
            
            ("Filter_OD", 5.20, "mm", "Outer diameter of the 49mm filter barrel"),
            ("Filter_Thread", 4.90, "mm", "Nominal thread diameter (49mm)"),
            ("Pocket_Clearance", 0.04, "mm", "Total diametral clearance for drop-in fit"),
            ("Pocket_Depth", 0.40, "mm", "Depth of the 52mm OD recess from top face"),
            ("Aperture_Dia", 4.60, "mm", "Clear optical through-hole diameter"),
            ("Filter_Pitch", 5.80, "mm", "Center-to-center spacing between filters")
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
        fillets = rootComp.features.filletFeatures
        planes = rootComp.constructionPlanes

        # ==========================================================
        # 2. MAIN STAGE PLATE (180 x 58 x 6 mm)
        # ==========================================================
        baseSketch = sketches.add(xyPlane)
        baseSketch.name = "Stage_Base_Sketch"
        bLines = baseSketch.sketchCurves.sketchLines

        rect = bLines.addCenterPointRectangle(origin, adsk.core.Point3D.create(9.0, 2.90, 0))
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
        stageBody.name = "Filter_Stage_3x49mm"

        # Fillet the 4 vertical corner edges
        vertEdges = adsk.core.ObjectCollection.create()
        for edge in stageBody.edges:
            if edge.geometry.objectType == adsk.core.Line3D.classType():
                dirVec = edge.startVertex.geometry.vectorTo(edge.endVertex.geometry)
                if abs(dirVec.z) > 0.1:
                    vertEdges.add(edge)
        if vertEdges.count > 0:
            fInput = fillets.createInput()
            fInput.addConstantRadiusEdgeSet(vertEdges, adsk.core.ValueInput.createByString("Corner_R"), True)
            fillets.add(fInput)

        # ==========================================================
        # 3. THREE THROUGH-HOLE APERTURES (46 mm)
        # ==========================================================
        apSketch = sketches.add(xyPlane)
        apSketch.name = "Apertures_Sketch"
        apCircles = apSketch.sketchCurves.sketchCircles

        # X positions: -58 mm, 0 mm, +58 mm
        x_positions = [-5.80, 0.0, 5.80]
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
        # 4. THREE TOP FILTER POCKETS (52.4 mm OD x 4.0 mm DEEP)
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

        ui.messageBox('3x 49mm Filter Stage created!\n\nOuter: 180 x 58 x 6 mm\nFilter Pitch: 58 mm\nUse "Modify > Change Parameters" to adjust fit.')

    except:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))