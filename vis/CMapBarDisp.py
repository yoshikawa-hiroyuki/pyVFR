#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
"""CMapBarDisp implementation
  CMapBarDispクラス, 表示設定ダイアログのCMapBarLayoutDlgクラスを提供します.
"""
import wx
import sys
if not ".." in sys.path:
    sys.path = sys.path + [".."]

from vfr import *
import App
import FrontObj


#----------------------------------------------------------------------
# CMapBarDisp class implementation

class CMapBarDisp(FrontObj.FrontObj):
    """ CMapBarDispクラス
    ViewFrameにカラーバーをFront表示するクラスです.
    """
    (CBD_VERTICAL, CBD_HORIZONTAL) = range(2)
    CBD_TITLE_SIZE = 0.08
    CBD_LABEL_SIZE = 0.05

    
    def __init__(self, **args):
        """ 初期設定.
        """
        FrontObj.FrontObj.__init__(self, **args)
        self.setPickMode(gfxNode.PT_OBJECT)
        self.setRenderMode(gfxNode.RT_NOLIGHT)
        
        self.lut = lut.Lut()
        self.ref = None if not 'ref' in args else args['ref']
        if self.ref:
            self.lut.setTo(self.ref.lut, True)

        self.numLbls = 2
        self.precLbls = 2
        self.direction = CMapBarDisp.CBD_VERTICAL
        self.showAlpha = False

        self.pBar = mesh.Mesh2D(name='CMapBarDisp_Bar', localMaterial=False)
        self.pBar.setColorMode(gfxNode.AT_PER_FACE)
        self.pBar.setBboxShowMode(True)
        self.pBar.setBboxWidth(1.0)
        self.addChild(self.pBar)

        self.pTitleLbl = letters.Letters(name='CMapBarDisp_Title',
                                         localMaterial=False,
                                         font=letters.FONT_LINE,
                                         fontScale=CMapBarDisp.CBD_TITLE_SIZE)
        self.pTitleLbl.setTransparency(True)
        self.addChild(self.pTitleLbl)

        self.pLbls = gfxGroup.GfxGroup(name='CMapBarDisp_Lbls',
                                       localMaterial=False)
        self.addChild(self.pLbls)

        self.sz = [0.2, 1.0]
        self.setPosition(0.7, 0.0)

        self.update()
        return

    def update(self):
        # reset
        self.pBar.identity()
        self.pTitleLbl.identity()
        self.pLbls.identity()
        if not self.ref: return False

        # bar
        v = [0.0, 0.0, 0.0]
        self.pBar.setMeshSize(self.lut.numEntry +1, 3)
        self.pBar.alcData(nC=self.lut.numEntry*2)
        if self.direction == CMapBarDisp.CBD_HORIZONTAL:
            dv = self.sz[0] / self.lut.numEntry
            for i in range(self.lut.numEntry+1):
                v[0] = i * dv
                v[1] = 0.2 * self.sz[1]
                self.pBar.setVert(i, v)
                v[1] = 0.55 * self.sz[1]
                self.pBar.setVert(i +self.lut.numEntry +1, v)
                v[1] = 0.7 * self.sz[1]
                self.pBar.setVert(i +(self.lut.numEntry+1)*2, v)
                continue # end of for i
        else:
            dv = 0.7 * self.sz[1] / self.lut.numEntry
            for i in range(self.lut.numEntry+1):
                v[0] = 0.45 * self.sz[0]
                v[1] = i * dv
                self.pBar.setVert(i, v, False)
                v[0] = 0.1 * self.sz[0]
                self.pBar.setVert(i + self.lut.numEntry+1, v)
                v[0] = 0.0;
                self.pBar.setVert(i + (self.lut.numEntry+1)*2, v)
                continue # end of for i
        if self.showAlpha:
            for i in range(self.lut.numEntry):
                self.pBar.setColor(i, self.lut.entry[i][:3])
                dv = self.lut.entry[i][3]
                dv = 2*dv - dv*dv
                v[0] = v[1] = v[2] = dv
                self.pBar.setColor(i + self.lut.numEntry, v)
                continue # end of for i
        else:
            for i in range(self.lut.numEntry):
                self.pBar.setColor(i, self.lut.entry[i][:3])
                self.pBar.setColor(i + self.lut.numEntry, self.lut.entry[i][:3])
                continue # end of for i
        self.pBar.generateBbox()
        self.pBar.setBboxColor(self._colors[0])
        self.pBar.notice()

        # title
        if self.direction == CMapBarDisp.CBD_HORIZONTAL:
            self.pTitleLbl.alignType = gfxNode.AL_LEFT
            self.pTitleLbl.trans((0.0, 0.7*self.sz[1]
                                  +CMapBarDisp.CBD_LABEL_SIZE*0.5, 0.0))
        else:
            self.pTitleLbl.alignType = gfxNode.AL_CENTER
            self.pTitleLbl.trans((0.45*self.sz[0],
                                  0.7*self.sz[1]
                                  +CMapBarDisp.CBD_LABEL_SIZE*0.5, 0.0))
        self.pTitleLbl.setColor(0, self._colors[0][:3])
        self.pTitleLbl.notice()

        # labels
        n = self.pLbls.getNumChildren()
        if self.numLbls > n:
            for i in range(n, self.numLbls):
                pltxt = letters.Letters(name='CBD_label',
                                        localMaterial=False,
                                        font=letters.FONT_LINE)
                pltxt.setTransparency(True)
                self.pLbls.addChild(pltxt)
                continue # end of for i
        elif self.numLbls < n:
            for i in range(self.numLbls, n):
                pltxt = self.pLbls.getChild(i)
                try:
                    pltxt.setLetters("")
                except:
                    pass
                continue # end of for i
        dval = 0.0
        if self.numLbls > 1:
            dval = (self.lut.maxVal - self.lut.minVal) / (self.numLbls -1)
        fmt = "{:." + str(self.precLbls) + "f}"
        if self.direction == CMapBarDisp.CBD_HORIZONTAL:
            dv = (1.0 * self.sz[0] / (self.numLbls -1)) if (self.numLbls > 1) \
                else 0.0
            for i in range(self.numLbls):
                pltxt = self.pLbls.getChild(i)
                pltxt.alignType = gfxNode.AL_CENTER
                pltxt.setLetters(fmt.format(self.lut.minVal + dval*i))
                pltxt.identity()
                pltxt.trans((i * dv,
                             -CMapBarDisp.CBD_LABEL_SIZE*0.2, 0.0))
                pltxt.fontScale = CMapBarDisp.CBD_LABEL_SIZE
                pltxt.setColor(0, self._colors[0][:3])
                continue # end of for i
        else:
            dv = (0.7 * self.sz[1] / (self.numLbls -1)) if (self.numLbls > 1) \
                else 0.0
            for i in range(self.numLbls):
                pltxt = self.pLbls.getChild(i)
                pltxt.alignType = gfxNode.AL_LEFT
                pltxt.setLetters(fmt.format(self.lut.minVal + dval*i))
                pltxt.identity()
                pltxt.trans((0.5 * self.sz[0],
                             i*dv -CMapBarDisp.CBD_LABEL_SIZE*0.5, 0.0))
                pltxt.fontScale = CMapBarDisp.CBD_LABEL_SIZE
                pltxt.setColor(0, self._colors[0][:3])
                continue # end of for i

        self.notice()
        self.chkNotice()
        return True

    def getTitleLabel(self):
        if self.pTitleLbl is None:
            return None
        return self.pTitleLbl.textBuf

    def setTitleLabel(self, str):
        if self.pTitleLbl is None:
            return
        self.pTitleLbl.setLetters(str)
        return

    def setLut(self, lut):
        self.lut.setTo(lut, True)
        ret = self.update()
        return ret
    

#----------------------------------------------------------------------
# CMapBarLayoutDlg class implementation

class CMapBarLayoutDlg(wx.Dialog):
    """ Color map barレイアウトダイアログクラス
    CMapBarDisp用のレイアウトUIを提供します.
    """

    def __init__(self, parent, ref=None, ID=-1, title="CMapBar Layout"):
        wx.Dialog.__init__(self, parent, ID, title)
        self.parent = parent
        self.ref = ref

        sizerTop = wx.BoxSizer(orient=wx.VERTICAL)

        # direction
        self._directionButtons = []
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL, border=2)
        sizerH.Add(wx.StaticText(self, label='direction'))
        directionChoices = ["vertical", "horizontal"]
        for i, choice in enumerate(directionChoices):
            style = wx.RB_GROUP if i == 0 else 0
            rb = wx.RadioButton(self, label=choice, style=style)
            rb.Bind(wx.EVT_RADIOBUTTON, self.OnDirectionRadio)
            sizerH.Add(rb, flag=wx.ALL, border=3)
            self._directionButtons.append(rb)
            continue # for i,choice

        # show alpha
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL, border=2)
        self._showAlphaChk = wx.CheckBox(self, label='show alpha')
        sizerH.Add(self._showAlphaChk, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._showAlphaChk.Bind(wx.EVT_CHECKBOX, self.OnShowAlphaChk)

        # title label
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL, border=2)
        sizerH.Add(wx.StaticText(self, label='title label'), border=3)
        self._titleLabelTxt = wx.TextCtrl(self, value='',
                                          style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._titleLabelTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._titleLabelTxt.Bind(wx.EVT_TEXT_ENTER, self.OnTitleLabelTxt)

        # label params
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL, border=2)
        
        sizerH.Add(wx.StaticText(self, label='#of labels'), border=3)
        self._numLabelsTxt = wx.TextCtrl(self, value='5',
                                         style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._numLabelsTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._numLabelsTxt.Bind(wx.EVT_TEXT_ENTER, self.OnNumLabelsTxt)

        sizerH.Add(wx.StaticText(self, label=' #of decimals'),
                   border=3)
        self._numDecimalsTxt = wx.TextCtrl(self, value='2',
                                           style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._numDecimalsTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._numDecimalsTxt.Bind(wx.EVT_TEXT_ENTER, self.OnNumDecimalsTxt)

        # position
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL, border=2)
        
        sizerH.Add(wx.StaticText(self, label='position X'), border=3)
        self._xPosTxt = wx.TextCtrl(self, value='0.7',
                                    style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._xPosTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._xPosTxt.Bind(wx.EVT_TEXT_ENTER, self.OnPositionTxt)

        sizerH.Add(wx.StaticText(self, label=' Y'), border=3)
        self._yPosTxt = wx.TextCtrl(self, value='0.0',
                                    style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._yPosTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._yPosTxt.Bind(wx.EVT_TEXT_ENTER, self.OnPositionTxt)

        # size
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL, border=2)
        
        sizerH.Add(wx.StaticText(self, label='size width'), border=3)
        self._widthTxt = wx.TextCtrl(self, value='0.2',
                                     style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._widthTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._widthTxt.Bind(wx.EVT_TEXT_ENTER, self.OnSizeTxt)

        sizerH.Add(wx.StaticText(self, label=' height'), border=3)
        self._heightTxt = wx.TextCtrl(self, value='1.0',
                                      style=wx.TE_PROCESS_ENTER)
        sizerH.Add(self._heightTxt, flag=wx.EXPAND|wx.ALL, proportion=1,
                   border=3)
        self._heightTxt.Bind(wx.EVT_TEXT_ENTER, self.OnSizeTxt)

        sizerTop.Add(wx.StaticLine(self, -1), 0, wx.ALL|wx.EXPAND, 5)

        # buttons
        sizerH = wx.BoxSizer()
        sizerTop.Add(sizerH, flag=wx.EXPAND|wx.ALL,
                     proportion=1, border=5)
        try:
            sizerH.AddStretchSpacer()
        except AttributeError:
            pass
        closeBtn = wx.Button(self, label='Close')
        sizerH.Add(closeBtn, flag=wx.ALL, border=3)
        self.Bind(wx.EVT_BUTTON, self.OnCloseBtn, closeBtn)

        # sizing
        self.SetSizer(sizerTop)
        sizerTop.Fit(self)
        self.Fit()

        self.update()
        return
        
    def update(self):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return False
        except:
            return False

        # direction
        if pcb.direction == CMapBarDisp.CBD_VERTICAL:
            self._directionButtons[0].SetValue(True)
        elif pcb.direction == CMapBarDisp.CBD_HORIZONRAL:
            self._directionButtons[1].SetValue(True)

        # show alpha
        self._showAlphaChk.SetValue(self.ref.isShowColorBar())

        # title label
        self._titleLabelTxt.SetValue(pcb.getTitleLabel())

        # label params
        self._numLabelsTxt.SetValue(str(int(pcb.numLbls)))
        self._numDecimalsTxt.SetValue(str(int(pcb.precLbls)))

        # position
        pos = pcb.getPosition()
        self._xPosTxt.SetValue(str(pos[0]))
        self._yPosTxt.SetValue(str(pos[1]))

        # size
        sz = pcb.sz
        self._widthTxt.SetValue(str(sz[0]))
        self._heightTxt.SetValue(str(sz[1]))

        return True

    # Event Handlers

    def OnDirectionRadio(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return

        dir = None
        if self._directionButtons[0].GetValue() == True:
            dir = CMapBarDisp.CBD_VERTICAL
        elif self._directionButtons[1].GetValue() == True:
            dir = CMapBarDisp.CBD_HORIZONTAL
        if dir is None:
            dir = CMapBarDisp.CBD_VERTICAL
            self._directionButtons[0].SetValue(True)

        pcb.direction = dir
        pcb.update()
        return

    def OnShowAlphaChk(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return

        val = self._showAlphaChk.GetValue()
        pcb.showAlpha = val
        pcb.update()
        return

    def OnTitleLabelTxt(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return

        val = self._titleLabelTxt.GetValue()
        pcb.setTitleLabel(val)
        pcb.update()
        return

    def OnNumLabelsTxt(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return

        val = self._numLabelsTxt.GetValue()
        try:
            numLbls = int(val)
        except:
            self._numLabelsTxt.SetValue(str(int(pcb.numLbls)))
            numLbls = pcb.numLbls
            
        pcb.numLbls = numLbls
        pcb.update()
        return

    def OnNumDecimalsTxt(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return

        val = self._numDecimalsTxt.GetValue()
        try:
            precLbls = int(val)
        except:
            self._numDecimalsTxt.SetValue(str(int(pcb.precLbls)))
            precLbls = pcb.precLbls

        pcb.precLbls = precLbls
        pcb.update()
        return
    
    def OnPositionTxt(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return
        pos = pcb.getPosition()

        val = self._xPosTxt.GetValue()
        try:
            xPos = float(val)
        except:
            self._xPosTxt.SetValue(str(pos[0]))
            xPos = pos[0]

        val = self._yPosTxt.GetValue()
        try:
            yPos = float(val)
        except:
            self._yPosTxt.SetValue(str(pos[1]))
            yPos = pos[1]

        pcb.setPosition(xPos, yPos)
        pcb.update()
        return
    
    def OnSizeTxt(self, event):
        try:
            pcb = self.ref.getColorBar()
            if pcb is None: return
        except:
            return
        sz = pcb.sz

        val = self._widthTxt.GetValue()
        try:
            w = float(val)
        except:
            self._widthTxt.SetValue(str(sz[0]))
            w = sz[0]

        val = self._heightTxt.GetValue()
        try:
            h = float(val)
        except:
            self._heightTxt.SetValue(str(sz[1]))
            h = sz[1]

        pcb.sz[0] = w
        pcb.sz[1] = h
        pcb.update()
        return
    
    def OnCloseBtn(self, event):
        if self.IsModal(): self.EndModal(wx.ID_OK)
        else: self.Hide()
        return


if __name__ == '__main__':
    pass
