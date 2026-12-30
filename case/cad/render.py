"""Off-screen renderer: list of (shape,color,opacity) -> PNG via FreeCAD's bundled VTK."""
import vtk
from vtk.util import numpy_support as ns
import numpy as np
def actor(shape,color,op=1.0,edges=True,defl=0.08):
    v,t=shape.tessellate(defl)
    pts=vtk.vtkPoints(); pts.SetData(ns.numpy_to_vtk(np.array([(p.x,p.y,p.z) for p in v],float),deep=1))
    ca=vtk.vtkCellArray()
    for a in t:
        ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in a]
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    out=[]
    nf=vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(32); nf.SplittingOn(); nf.Update(); pd=nf.GetOutput()
    m=vtk.vtkPolyDataMapper(); m.SetInputData(pd); a=vtk.vtkActor(); a.SetMapper(m)
    p=a.GetProperty(); p.SetColor(*color); p.SetOpacity(op); p.SetAmbient(.3); p.SetDiffuse(.7); p.SetSpecular(.08); out.append(a)
    if edges:
        app=vtk.vtkAppendPolyData(); n=0
        for e in shape.Edges:
            try: q=e.discretize(Deflection=0.05) if e.Curve.TypeId!='Part::GeomLine' else [e.Vertexes[0].Point,e.Vertexes[-1].Point]
            except Exception: continue
            P=vtk.vtkPoints(); [P.InsertNextPoint(*w) for w in q]
            L=vtk.vtkCellArray(); L.InsertNextCell(len(q)); [L.InsertCellPoint(i) for i in range(len(q))]
            d=vtk.vtkPolyData(); d.SetPoints(P); d.SetLines(L); app.AddInputData(d); n+=1
        if n:
            app.Update(); m=vtk.vtkPolyDataMapper(); m.SetInputData(app.GetOutput()); a=vtk.vtkActor(); a.SetMapper(m)
            a.GetProperty().SetColor(*(c*0.35 for c in color)); a.GetProperty().SetLineWidth(1.3); a.GetProperty().SetOpacity(min(1,op+.35)); out.append(a)
    return out
def render(items,path,direction,up,size=(1400,900),zoom=1.0,labels=()):
    r=vtk.vtkRenderer(); r.SetBackground(1,1,1); r.SetUseDepthPeeling(1); r.SetMaximumNumberOfPeels(12)
    for it in items:
        for a in actor(*it): r.AddActor(a)
    for txt,pos,col in labels:
        t=vtk.vtkBillboardTextActor3D(); t.SetInput(txt); t.SetPosition(*pos); tp=t.GetTextProperty(); tp.SetFontSize(22); tp.SetColor(*col); tp.SetBold(1); tp.SetJustificationToCentered(); tp.SetBackgroundColor(1,1,1); tp.SetBackgroundOpacity(.75); r.AddActor(t)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetAlphaBitPlanes(1); w.SetMultiSamples(0); w.SetSize(*size); w.AddRenderer(r)
    c=r.GetActiveCamera(); c.ParallelProjectionOn(); r.ResetCamera(); f=c.GetFocalPoint()
    d=np.array(direction,float); d/=np.linalg.norm(d)
    c.SetPosition(*(np.array(f)-d*400)); c.SetViewUp(*up); r.ResetCamera(); c.Zoom(zoom); r.ResetCameraClippingRange()
    w.Render(); g=vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update()
    o=vtk.vtkPNGWriter(); o.SetFileName(path); o.SetInputConnection(g.GetOutputPort()); o.Write()
