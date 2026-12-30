# run by FreeCAD's GUI build: colours the assembly file and exports a coloured STEP
import FreeCAD as A, traceback, os
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep,'/')+'/'
C={'Base':(.70,.70,.69),'Cover':(.70,.70,.69),'Breakout':(.1,.55,.35),'HDMI':(.85,.75,.5),'Solder':(.8,.8,.8),'XIAO':(.25,.25,.28),'Screw':(.25,.25,.27),'Insert':(.8,.65,.25),'Wire_CEC':(.9,.45,.1),'Wire_GND':(.1,.1,.1)}
try:
    d=A.openDocument(O+'hdmi_cec_case.FCStd')
    for o in d.Objects:
        o.ViewObject.ShapeColor=next(v for k,v in C.items() if o.Name.startswith(k)); o.ViewObject.Visibility=True
        if o.Name=='Cover': o.ViewObject.Transparency=70
    d.save(); import ImportGui; ImportGui.export(d.Objects,O+'hdmi_cec_case.step'); open(O+'cad/_cache/color','w').write('ok')
except Exception: open(O+'cad/_cache/color','w').write(traceback.format_exc())
os._exit(0)
