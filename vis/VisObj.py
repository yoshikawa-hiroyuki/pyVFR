#! /usr/bin/env python
# -*- coding: utf-8 -*-
""" VisObj
"""
import sys
import wx
if not ".." in sys.path:
    sys.path = sys.path + [".."]
from vfr import *

import xform, XFormDlg
import CMap
import CMapBarDisp
import App


#----------------------------------------------------------------------
class VisObj(gfxGroup.GfxGroup, xform.XForm):
    """ VisObjクラス
    """

    def __init__(self, **args):
        gfxGroup.GfxGroup.__init__(self, **args)
        xform.XForm.__init__(self)

        self.showType = gfxNode.RT_SHADING

        self.hilight = 0.0
        self.antiAlias = False
        self.lut = lut.Lut()

        self.xformDlg = None
        self.paramsPnl = None

        self.cmapBarDisp = None
        self.cmapBarShow = False
        
        self.focused = False
        self.setPickMode(gfxNode.PT_OBJECT|gfxNode.PT_BBOX)
        self.setAuxLineColor(False, [1.0, 0.0, 0.0, 0.5])
        self.setBboxColor([1.0, 0.0, 0.0, 0.5])
        self.setBboxWidth(2.5)

        self._needUpdate = True
        return

    def __del__(self):
        gfxGroup.GfxGroup.__del__(self)
        return

    def destroy(self):
        """ destroy -- override GfxGroup.destroy
        """
        gfxGroup.GfxGroup.destroy(self)
        if not self.xformDlg is None:
            #self.xformDlg.Destroy()
            self.xformDlg = None
        if not self.cmapBarDisp is None:
            self.cmapBarDisp.destroy()
            del self.cmapBarDisp
            self.cmapBarDisp = None
        return

    def setRenderMode(self, rm):
        """ setRenderMode -- override GfxNode.setRenderMode
        """
        gfxGroup.GfxGroup.setRenderMode(self, rm)
        for c in self._children:
            c.setRenderMode(rm)
        return

    def setBaseColor(self, color):
        self._colors[0][0:3] = color[0:3]
        for c in self._children:
            c._colors[0][0:3] = color[0:3]
            c.notice()
        return

    def setBaseOpac(self, opac):
        self._colors[0][3] = opac
        for c in self._children:
            c._colors[0][3] = opac
            c.notice()
        return

    def setHilight(self, hilight):
        self.hilight = hilight
        self._specular[0:3] = [hilight] * 3
        for c in self._children:
            c._specular[0:3] = [hilight] * 3
            c.notice()
        return

    def setMinMax(self, minmax, forceUpd=True):
        if forceUpd:
            self._needUpdate = True
        try:
            minVal = float(minmax[0])
            maxVal = float(minmax[1])
        except:
            self.updatePP()
            return False
        if self.lut.minVal == minVal and self.lut.maxVal == maxVal:
            return True
        if minVal > maxVal:
            bkup = minVal
            minVal = maxVal
            maxVal = bkup
        self.lut.minVal = minVal
        self.lut.maxVal = maxVal
        self.updatePP()
        self._needUpdate = True
        return True

    #---------- type
    def isVisObj(self):
        """ do not override
        """
        return True

    def isVolObj(self):
        """ override to returns True if Volune rendering VisObj
        """
        return False

    def getVisObjType(self):
        """ override to returns VisObj type string
        """
        return "NoneType"
    
    #---------- "show" property
    @property
    def show(self):
        return (self._renderMode != gfxNode.RT_NONE)

    @show.setter
    def show(self, value):
        if not value:
            self.setRenderMode(gfxNode.RT_NONE)
            if self.cmapBarDisp:
                self.cmapBarDisp.setRenderMode(gfxNode.RT_NONE)
        else:
            self.setRenderMode(self.showType)
            if self.cmapBarDisp:
                self.cmapBarDisp.setRenderMode(gfxNode.RT_NOLIGHT)
        return

    #---------- "lighting" property
    @property
    def lighting(self):
        if not self.canLighting():
            return False
        return not (self.showType & gfxNode.RT_NOLIGHT)

    @lighting.setter
    def lighting(self, value):
        if not self.canLighting():
            return
        if value:
            # set RT_NOLIGHT-bit to 0
            self.showType &= ~gfxNode.RT_NOLIGHT
        else:
            # set RT_NOLIGHT-bit to 1
            self.showType |=  gfxNode.RT_NOLIGHT
        if self.show:
            self.setRenderMode(self.showType)
        return
    
    def canLighting(self):
        if self.showType == gfxNode.RT_POINT or \
           self.showType == gfxNode.RT_WIRE or \
           self.showType == (gfxNode.RT_POINT|gfxNode.RT_WIRE):
            return False
        return True

    #---------- color-bar
    def getColorBar(self):
        if not self.cmapBarDisp:
            self.cmapBarDisp = CMapBarDisp.CMapBarDisp(ref=self)
        return self.cmapBarDisp

    def showColorBar(self, show):
        pcb = self.getColorBar()
        if not pcb: return
        pcbID = pcb.getID()
        
        camera = App.GetVsnApp().getCamera()
        if show:
            if camera._front.getNodeById(pcbID):
                return
            camera.addToFront(pcb)
            self.cmapBarShow = True
        else:
            self.cmapBarShow = False
            if camera._front.getNodeById(pcbID):
                camera.remFromFront(pcb)
            else:
                return
        self.chkNotice()
        return

    def isShowColorBar(self):
        return self.cmapBarShow
    
    #---------- focus
    def setFocus(self, mode):
        """ Focusの設定.
          mode - bool. True:設定, False:解除.
        """
        if self.focused == mode: return
        self.focused = mode
        self.updateRenderMode()
        return

    def updateRenderMode(self):
        self.setBboxShowMode(self.focused)
        return
            
    #---------- xform
    def updateXForm(self):
        """ XFormの更新.
         XFormのmatrixを取得して自身のmatrixに設定します.
        """
        self.setMatrix(self.getXFormMatrix())
        self.chkNotice()
        self.updateUI()
        return

    def showXformDlg(self, show):
        """ Xformダイアログの表示モードの設定.
         show - bool. True:表示, False:非表示
        """
        if self.xformDlg is None:
            if not show: return
            vf = App.GetVsnApp().getViewFrame()
            self.xformDlg = XFormDlg.XFormDlg(self, vf)
            title = 'XForm: ' + self._name
            self.xformDlg.SetTitle(title)
        self.xformDlg.Show(show)
        return

    #---------- parameter panel
    def getParamsPanel(self, parent):
        """ パラメータパネルの取得.
        """
        if self.paramsPnl is None:
            self.paramsPnl = wx.Panel(parent)
            self.initPP()
        elif self.paramsPnl.GetParent() != parent:
            self.paramsPnl.Destroy()
            self.paramsPnl = wx.Panel(parent)
            self.initPP()
        self.updatePP()
        return self.paramsPnl

    def delParamsPanel(self):
        """ パラメータパネルの破壊.
        """
        if self.paramsPnl is None:
            return
        self.paramsPnl.Destroy()
        self.paramsPnl = None
        return

    def initPP(self):
        """ パラメータパネルの初期化(派生クラスで実装).
        """
        return False

    def updatePP(self):
        """ パラメータパネルの値を更新(派生クラスで実装).
        """
        return False

    def updateUI(self):
        """ UIの表示更新.
        """
        if self.xformDlg:
            self.xformDlg.update()
        if self.paramsPnl:
            self.updatePP()
        return
    
    #---------- update
    def update(self, **args):
        """ 表示更新(派生クラスで実装).
        """
        if self._needUpdate:
            self.notice()
            self._needUpdate = False
        return True
    
    
